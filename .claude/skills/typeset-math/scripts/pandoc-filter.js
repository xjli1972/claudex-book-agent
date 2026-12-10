#!/usr/bin/env node
'use strict';
/*
 * Pandoc JSON filter: replace TeX math with self-contained inline SVG for HTML and EPUB 3 output.
 *
 *   pandoc book.md --to=html5 --filter /path/to/typeset-math/scripts/pandoc-filter.js -o book.html
 *
 * Pandoc runs .js filters with node and passes the output format as the first argument.
 * Other formats pass through untouched: DOCX keeps Pandoc's native Word equations, and LaTeX/PDF
 * engines typeset TeX themselves.
 *
 * Strict by default: if any formula fails to parse, the filter lists them and exits 2, so Pandoc
 * fails the build. TYPESET_MATH_LENIENT=1 leaves failed formulas as TeX source and exits 0.
 */
const { typesetPandocAst, shortTex, SetupError } = require('./typeset-math.js');

const RENDER_FORMATS = new Set([
  'html', 'html4', 'html5', 'epub', 'epub3', 'chunkedhtml', 'revealjs', 'slidy', 'slideous', 's5', 'dzslides',
]);

async function main() {
  const format = (process.argv[2] || '').toLowerCase();
  const chunks = [];
  for await (const c of process.stdin) chunks.push(c);
  const raw = Buffer.concat(chunks).toString('utf8');

  if (!RENDER_FORMATS.has(format)) {
    if (format === 'epub2') {
      process.stderr.write('typeset-math: EPUB 2 cannot hold inline SVG; math left as TeX. Use --to=epub3.\n');
    }
    process.stdout.write(raw);
    return 0;
  }

  const ast = JSON.parse(raw);
  const r = await typesetPandocAst(ast, { replace: true });
  process.stdout.write(JSON.stringify(ast));

  const lenient = process.env.TYPESET_MATH_LENIENT === '1';
  if (r.errors.length) {
    const lines = r.errors.map((e) => `  ${e.display ? 'display' : 'inline'}: ${e.message}\n      ${shortTex(e.tex)}`);
    process.stderr.write(
      `typeset-math: ${r.errors.length} formula(s) failed to parse` +
        `${lenient ? ' (left as TeX, TYPESET_MATH_LENIENT=1)' : ''}:\n${lines.join('\n')}\n`,
    );
    if (!lenient) return 2;
  }
  process.stderr.write(`typeset-math: ${r.inline + r.display} formula(s) rendered as SVG for ${format}\n`);
  return 0;
}

main().then(
  (code) => {
    process.exitCode = code;
  },
  (e) => {
    process.stderr.write(`typeset-math: ${e instanceof SetupError ? e.message : e.stack || e}\n`);
    process.exitCode = 1;
  },
);
