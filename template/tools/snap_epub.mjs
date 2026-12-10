// Screenshot EPUB chapter pages for visual review.
// Usage: node tools/snap_epub.mjs <epub-unzipped-dir> <out-dir> <xhtml-name> [more]
// Renders each XHTML file at an iPad-like width with the book CSS and writes <name>.png.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire(import.meta.url);
// Puppeteer comes from the book's node_modules (npm install), or from PUPPETEER_MODULE.
const puppeteer = require(process.env.PUPPETEER_MODULE || 'puppeteer');
const [root, outDir, ...names] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const browser = await puppeteer.launch({
  headless: true,
  executablePath: process.env.PUPPETEER_EXECUTABLE_PATH || undefined,
  args: ['--allow-file-access-from-files'],
});
const page = await browser.newPage();
await page.setViewport({ width: 820, height: 1180, deviceScaleFactor: 1 });
for (const n of names) {
  const f = path.join(root, 'EPUB', 'text', n);
  await page.goto('file://' + path.resolve(f), { waitUntil: 'load', timeout: 60000 });
  await new Promise(r => setTimeout(r, 400));
  const out = path.join(outDir, n.replace(/\.xhtml$/, '.png'));
  await page.screenshot({ path: out, fullPage: true });
  console.log('wrote', out);
}
await browser.close();
