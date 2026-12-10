#!/usr/bin/env node
'use strict';
/*
 * typeset-math: render TeX math to self-contained inline SVG with a pinned MathJax 4.
 *
 *   node typeset-math.js check [--from FMT] PATH...            validate every formula (no output files)
 *   node typeset-math.js html (--in-place | -o OUT) [--lenient] FILE
 *                                                               pre-render \(..\) \[..\] $$..$$ in an HTML file
 *   node typeset-math.js doctor                                 check the runtime, render a test formula
 *
 * pandoc-filter.js reuses this module for Pandoc HTML and EPUB builds.
 * Exit codes: 0 ok, 1 setup or usage error, 2 at least one formula failed to parse.
 *
 * Output has no scripts, fonts or network references: each formula is one <svg> whose glyphs are
 * paths, labelled with its TeX source for screen readers.
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const SCRIPT_DIR = __dirname;
const MATHJAX_VERSION = JSON.parse(
  fs.readFileSync(path.join(SCRIPT_DIR, 'package.json'), 'utf8'),
).dependencies.mathjax;
const HOME_DIR = process.env.TYPESET_MATH_HOME || path.join(os.homedir(), '.local', 'share', 'typeset-math');
const RUNTIME_DIR = path.join(HOME_DIR, `mathjax-${MATHJAX_VERSION}`);

class SetupError extends Error {}

// ---------------------------------------------------------------------------------------------
// MathJax runtime
// ---------------------------------------------------------------------------------------------

let mathjax = null;

async function initMathJax() {
  if (mathjax) return mathjax;
  const entry = path.join(RUNTIME_DIR, 'node_modules', 'mathjax');
  let version;
  try {
    version = JSON.parse(fs.readFileSync(path.join(entry, 'package.json'), 'utf8')).version;
  } catch {
    throw new SetupError(
      `MathJax ${MATHJAX_VERSION} is not installed at ${RUNTIME_DIR}.\n` +
        `Run once per machine: bash ${path.join(SCRIPT_DIR, 'install.sh')}`,
    );
  }
  if (version !== MATHJAX_VERSION) {
    throw new SetupError(
      `Expected MathJax ${MATHJAX_VERSION} at ${RUNTIME_DIR}, found ${version}. ` +
        `Run: bash ${path.join(SCRIPT_DIR, 'install.sh')} --force`,
    );
  }
  await require(entry).init({
    loader: { load: ['input/tex', 'output/svg'] },
    tex: {
      // Without noundefined, an unknown macro such as \foo throws instead of rendering in red.
      packages: { '[-]': ['noundefined'] },
      // Turn every TeX error into an exception so a bad formula fails the build.
      formatError: (_jax, err) => {
        throw err;
      },
    },
    // fontCache 'none': each <svg> carries its own glyph paths, so it stands alone in any file.
    // linebreaks.inline false: MathJax 4 otherwise splits long inline math into several <svg>
    // pieces, and keeping only one of them silently truncates the formula.
    svg: { fontCache: 'none', linebreaks: { inline: false } },
  });
  mathjax = global.MathJax;
  return mathjax;
}

function escapeAttr(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** Render one TeX formula to an <svg> string. Throws on any TeX error. */
async function renderSvg(tex, display) {
  const mj = await initMathJax();
  const adaptor = mj.startup.adaptor;
  const container = await mj.tex2svgPromise(tex, { display });
  const svgs = adaptor.childNodes(container).filter((n) => adaptor.kind(n) === 'svg');
  if (svgs.length !== 1) throw new Error(`MathJax returned ${svgs.length} <svg> elements, expected 1`);
  let svg = adaptor.outerHTML(svgs[0]);
  // Invisible operators (U+2061 and similar) become <path d="" />. Pandoc's EPUB writer rewrites an
  // empty d="" as a bare "d", which is invalid XML, so drop those paths.
  svg = svg.replace(/<path\b[^>]*?\sd(="")?(?=\s|\/>|>)[^>]*>(<\/path>)?/g, '');
  // data-latex, data-mml-node, data-c and friends are debugging metadata; dropping them shrinks output.
  // It also drops data-mjx-viewBox (from \tag), whose uppercase name EPUB rejects.
  svg = svg.replace(/ data-[A-Za-z0-9_.-]+="[^"]*"/g, '');
  // MathJax already sets role="img"; label the image with its TeX source.
  svg = svg.replace(/ aria-label="[^"]*"/, '').replace('<svg ', `<svg aria-label="${escapeAttr(tex.trim())}" `);
  return svg;
}

/** Wrap an <svg>. Display math sits inside a paragraph in Pandoc's AST, so use a block span, not a div. */
function wrapSvg(svg, display) {
  return display
    ? `<span class="math display" style="display:block;margin:1em 0;text-align:center;overflow-x:auto;overflow-y:hidden">${svg}</span>`
    : `<span class="math inline">${svg}</span>`;
}

function shortTex(tex) {
  const one = tex.trim().replace(/\s+/g, ' ');
  return one.length > 90 ? `${one.slice(0, 87)}...` : one;
}

// ---------------------------------------------------------------------------------------------
// Pandoc AST
// ---------------------------------------------------------------------------------------------

/**
 * Render every Math node in a Pandoc AST. With replace=true, each node becomes RawInline HTML.
 * A formula that fails stays a Math node, so Pandoc shows its source. Returns counts and errors.
 */
async function typesetPandocAst(ast, { replace }) {
  const result = { inline: 0, display: 0, errors: [] };
  async function walk(x) {
    if (Array.isArray(x)) {
      for (let i = 0; i < x.length; i++) {
        const el = x[i];
        if (el && el.t === 'Math') {
          const display = el.c[0].t === 'DisplayMath';
          const tex = el.c[1];
          try {
            const svg = await renderSvg(tex, display);
            if (replace) x[i] = { t: 'RawInline', c: ['html', wrapSvg(svg, display)] };
            result[display ? 'display' : 'inline'] += 1;
          } catch (e) {
            if (e instanceof SetupError) throw e;
            result.errors.push({ tex, display, message: e.message });
          }
        } else {
          await walk(el);
        }
      }
    } else if (x && typeof x === 'object') {
      for (const k of Object.keys(x)) await walk(x[k]);
    }
  }
  await walk(ast.blocks);
  return result;
}

// ---------------------------------------------------------------------------------------------
// HTML files
// ---------------------------------------------------------------------------------------------

// Elements whose content is never treated as math. RAW ones hold raw text that may contain '<'.
const SKIP = new Set(['pre', 'code', 'kbd', 'samp', 'svg', 'math', 'script', 'style', 'textarea', 'title', 'noscript']);
const RAW = new Set(['script', 'style', 'textarea', 'title']);
const DELIMS = [
  { open: '\\(', close: '\\)', display: false },
  { open: '\\[', close: '\\]', display: true },
  { open: '$$', close: '$$', display: true },
];
const NAMED_ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', thinsp: ' ' };

function decodeEntities(s) {
  return s.replace(/&(#[xX][0-9a-fA-F]+|#[0-9]+|[A-Za-z]+);/g, (m, e) => {
    if (e[0] === '#') {
      const cp = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      return Number.isFinite(cp) ? String.fromCodePoint(cp) : m;
    }
    return Object.prototype.hasOwnProperty.call(NAMED_ENTITIES, e) ? NAMED_ENTITIES[e] : m;
  });
}

/** Split HTML into markup and text segments, marking text inside SKIP elements as skipped. */
function segmentHtml(html) {
  const segs = [];
  let i = 0;
  let depth = 0;
  const pushText = (s, e) => {
    if (e > s) segs.push({ type: 'text', start: s, end: e, skip: depth > 0 });
  };
  while (i < html.length) {
    const lt = html.indexOf('<', i);
    if (lt < 0) {
      pushText(i, html.length);
      break;
    }
    const next = html[lt + 1] || '';
    if (!/[A-Za-z\/!?]/.test(next)) {
      // A bare '<' in text; keep scanning past it.
      const after = html.indexOf('<', lt + 1);
      const stop = after < 0 ? html.length : after;
      pushText(i, stop);
      i = stop;
      continue;
    }
    pushText(i, lt);
    let end;
    if (html.startsWith('<!--', lt)) {
      const c = html.indexOf('-->', lt + 4);
      end = c < 0 ? html.length : c + 3;
      segs.push({ type: 'markup', start: lt, end });
      i = end;
      continue;
    }
    // Find the tag's closing '>' outside quoted attribute values.
    let j = lt + 1;
    let quote = null;
    for (; j < html.length; j++) {
      const ch = html[j];
      if (quote) {
        if (ch === quote) quote = null;
      } else if (ch === '"' || ch === "'") {
        quote = ch;
      } else if (ch === '>') {
        break;
      }
    }
    end = Math.min(j + 1, html.length);
    const tag = html.slice(lt, end);
    const m = /^<\s*(\/?)\s*([A-Za-z][A-Za-z0-9-]*)/.exec(tag);
    if (m) {
      const closing = m[1] === '/';
      const name = m[2].toLowerCase();
      const selfClosing = /\/\s*>$/.test(tag);
      if (!closing && RAW.has(name) && !selfClosing) {
        const closeRe = new RegExp(`<\\s*/\\s*${name}\\s*>`, 'ig');
        closeRe.lastIndex = end;
        const cm = closeRe.exec(html);
        end = cm ? cm.index + cm[0].length : html.length;
      } else if (SKIP.has(name) && !selfClosing) {
        if (closing) depth = Math.max(0, depth - 1);
        else depth += 1;
      }
    }
    segs.push({ type: 'markup', start: lt, end });
    i = end;
  }
  return segs;
}

/** Find math in one text segment. Returns pieces (strings and formula objects) plus errors. */
function findMathInText(text) {
  const pieces = [];
  const errors = [];
  let i = 0;
  while (i < text.length) {
    let best = null;
    for (const d of DELIMS) {
      let j = text.indexOf(d.open, i);
      // \\( and \\[ are escaped delimiters (or a TeX line break), not math openers.
      while (j > 0 && d.open[0] === '\\' && text[j - 1] === '\\') j = text.indexOf(d.open, j + 1);
      if (j >= 0 && (!best || j < best.j)) best = { j, ...d };
    }
    if (!best) {
      pieces.push(text.slice(i));
      break;
    }
    const k = text.indexOf(best.close, best.j + best.open.length);
    if (k < 0) {
      errors.push({ tex: text.slice(best.j, best.j + 60), display: best.display, message: `no closing ${best.close}` });
      pieces.push(text.slice(i));
      break;
    }
    pieces.push(text.slice(i, best.j));
    pieces.push({
      source: text.slice(best.j, k + best.close.length),
      tex: decodeEntities(text.slice(best.j + best.open.length, k)),
      display: best.display,
    });
    i = k + best.close.length;
  }
  return { pieces, errors };
}

/** Render math in an HTML string. Failed formulas stay as their original source text. */
async function typesetHtml(html, { replace }) {
  const result = { inline: 0, display: 0, errors: [], html: '' };
  const out = [];
  for (const seg of segmentHtml(html)) {
    const raw = html.slice(seg.start, seg.end);
    if (seg.type !== 'text' || seg.skip) {
      out.push(raw);
      continue;
    }
    const { pieces, errors } = findMathInText(raw);
    result.errors.push(...errors);
    for (const p of pieces) {
      if (typeof p === 'string') {
        out.push(p);
        continue;
      }
      try {
        const svg = await renderSvg(p.tex, p.display);
        out.push(replace ? wrapSvg(svg, p.display) : p.source);
        result[p.display ? 'display' : 'inline'] += 1;
      } catch (e) {
        if (e instanceof SetupError) throw e;
        result.errors.push({ tex: p.tex, display: p.display, message: e.message });
        out.push(p.source);
      }
    }
  }
  result.html = out.join('');
  return result;
}

// ---------------------------------------------------------------------------------------------
// CLI
// ---------------------------------------------------------------------------------------------

function lineOf(src, tex) {
  const first = tex.trim().split('\n')[0];
  const idx = first ? src.indexOf(first) : -1;
  return idx < 0 ? '?' : src.slice(0, idx).split('\n').length;
}

function reportErrors(file, src, errors) {
  for (const e of errors) {
    const kind = e.display ? 'display' : 'inline';
    process.stderr.write(`${file}:${lineOf(src, e.tex)}: ${kind} math: ${e.message}\n    ${shortTex(e.tex)}\n`);
  }
}

const MD_EXT = new Set(['.md', '.markdown', '.mdown', '.mkd']);
const HTML_EXT = new Set(['.html', '.htm', '.xhtml']);

function expandPaths(paths) {
  const files = [];
  const visit = (p) => {
    const st = fs.statSync(p);
    if (st.isDirectory()) {
      for (const name of fs.readdirSync(p).sort()) {
        if (name.startsWith('.') || name === 'node_modules') continue;
        visit(path.join(p, name));
      }
    } else {
      const ext = path.extname(p).toLowerCase();
      if (MD_EXT.has(ext) || HTML_EXT.has(ext)) files.push(p);
    }
  };
  for (const p of paths) visit(p);
  return files;
}

async function cmdCheck(args) {
  let from = 'markdown';
  const paths = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--from') from = args[++i];
    else paths.push(args[i]);
  }
  if (!paths.length) throw new UsageError('check needs at least one file or directory');
  const files = expandPaths(paths);
  let formulas = 0;
  let failed = 0;
  for (const file of files) {
    const src = fs.readFileSync(file, 'utf8');
    let r;
    if (HTML_EXT.has(path.extname(file).toLowerCase())) {
      r = await typesetHtml(src, { replace: false });
    } else {
      const json = execFileSync('pandoc', ['-f', from, '-t', 'json', file], {
        maxBuffer: 1 << 30,
        stdio: ['ignore', 'pipe', 'pipe'],
      });
      r = await typesetPandocAst(JSON.parse(json), { replace: false });
    }
    formulas += r.inline + r.display + r.errors.length;
    failed += r.errors.length;
    reportErrors(file, src, r.errors);
  }
  const summary = `typeset-math check: ${files.length} file(s), ${formulas} formula(s), ${failed} failed`;
  process.stderr.write(`${summary}\n`);
  return failed ? 2 : 0;
}

async function cmdHtml(args) {
  let out = null;
  let inPlace = false;
  let lenient = process.env.TYPESET_MATH_LENIENT === '1';
  let file = null;
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '-o' || args[i] === '--output') out = args[++i];
    else if (args[i] === '--in-place') inPlace = true;
    else if (args[i] === '--lenient') lenient = true;
    else if (!file) file = args[i];
    else throw new UsageError(`unexpected argument ${args[i]}`);
  }
  if (!file || (!out && !inPlace) || (out && inPlace)) {
    throw new UsageError('html needs FILE and exactly one of --in-place or -o OUT');
  }
  const src = fs.readFileSync(file, 'utf8');
  const r = await typesetHtml(src, { replace: true });
  reportErrors(file, src, r.errors);
  const n = r.inline + r.display;
  if (r.errors.length && !lenient) {
    process.stderr.write(`typeset-math html: ${r.errors.length} formula(s) failed; ${file} left unchanged\n`);
    return 2;
  }
  const target = inPlace ? file : out;
  const tmp = `${target}.typeset-math.tmp`;
  fs.writeFileSync(tmp, r.html);
  fs.renameSync(tmp, target);
  process.stderr.write(
    `typeset-math html: ${n} formula(s) rendered (${r.inline} inline, ${r.display} display)` +
      `${r.errors.length ? `, ${r.errors.length} left as source (--lenient)` : ''} -> ${target}\n`,
  );
  return 0;
}

async function cmdDoctor() {
  const lines = [`node ${process.version}`, `runtime ${RUNTIME_DIR}`];
  try {
    lines.push(execFileSync('pandoc', ['--version'], { encoding: 'utf8' }).split('\n')[0]);
  } catch {
    lines.push('pandoc: not found (needed for Markdown checks and the Pandoc filter)');
  }
  const svg = await renderSvg('\\frac{-b \\pm \\sqrt{b^2-4ac}}{2a}', true);
  lines.push(`MathJax ${MATHJAX_VERSION}: test formula rendered (${svg.length} bytes of SVG)`);
  process.stdout.write(`${lines.join('\n')}\n`);
  return 0;
}

class UsageError extends Error {}

const USAGE = `usage:
  typeset-math.js check [--from FMT] PATH...        validate every formula in Markdown or HTML (dirs recurse)
  typeset-math.js html (--in-place | -o OUT) [--lenient] FILE
                                                    pre-render \\(..\\) \\[..\\] $$..$$ in HTML to inline SVG
  typeset-math.js doctor                            check the runtime and render a test formula
Pandoc builds: pandoc ... --filter ${path.join(SCRIPT_DIR, 'pandoc-filter.js')}`;

async function main(argv) {
  const [cmd, ...args] = argv;
  try {
    if (cmd === 'check') return await cmdCheck(args);
    if (cmd === 'html') return await cmdHtml(args);
    if (cmd === 'doctor') return await cmdDoctor();
    process.stderr.write(`${USAGE}\n`);
    return cmd === '-h' || cmd === '--help' ? 0 : 1;
  } catch (e) {
    if (e instanceof SetupError || e instanceof UsageError) {
      process.stderr.write(`typeset-math: ${e.message}\n`);
      if (e instanceof UsageError) process.stderr.write(`${USAGE}\n`);
      return 1;
    }
    throw e;
  }
}

module.exports = { renderSvg, wrapSvg, typesetPandocAst, typesetHtml, shortTex, SetupError, MATHJAX_VERSION };

if (require.main === module) {
  main(process.argv.slice(2)).then(
    (code) => {
      process.exitCode = code;
    },
    (e) => {
      process.stderr.write(`typeset-math: ${e.stack || e}\n`);
      process.exitCode = 1;
    },
  );
}
