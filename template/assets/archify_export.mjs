// Export archify HTML diagrams to static PNG through the viewer's own canonical
// PNG export (light theme, viewer state removed). Usage:
//   node archify_export.mjs <out_dir> <a.html> [b.html ...]
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire(import.meta.url);
// Puppeteer comes from the book's node_modules (npm install), or from PUPPETEER_MODULE.
const puppeteer = require(process.env.PUPPETEER_MODULE || 'puppeteer');
const [outDir, ...files] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const browser = await puppeteer.launch({
  headless: true,
  executablePath: process.env.PUPPETEER_EXECUTABLE_PATH || undefined,
  args: ['--allow-file-access-from-files'],
});
let failed = 0;
for (const f of files) {
  const abs = path.resolve(f);
  const stem = path.basename(abs, '.html');
  const dl = fs.mkdtempSync(path.join(outDir, '_dl-'));
  const page = await browser.newPage();
  try {
    await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: 'light' },
                                     { name: 'prefers-reduced-motion', value: 'reduce' }]);
    await page.setViewport({ width: 1600, height: 1100, deviceScaleFactor: 1 });
    const cdp = await page.createCDPSession();
    await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: path.resolve(dl) });
    await page.goto('file://' + abs, { waitUntil: 'load', timeout: 60000 });
    await page.waitForSelector('.diagram-container svg', { timeout: 30000 });
    await new Promise(r => setTimeout(r, 800));
    // Force the light theme regardless of any stored preference.
    await page.evaluate(() => { document.documentElement.setAttribute('data-theme', 'light'); });
    await page.evaluate(() => {
      const b = document.querySelector('.export-menu button[data-format="png"]');
      if (!b) throw new Error('no png export button');
      b.click();
    });
    let png = null;
    for (let i = 0; i < 120 && !png; i++) {
      await new Promise(r => setTimeout(r, 250));
      const got = fs.readdirSync(dl).filter(n => n.endsWith('.png'));
      if (got.length) png = path.join(dl, got[0]);
      const err = await page.evaluate(() => document.documentElement.getAttribute('data-last-export-error'));
      if (err) throw new Error('export error: ' + err);
    }
    if (!png) throw new Error('timed out waiting for PNG');
    fs.renameSync(png, path.join(outDir, stem + '.png'));
    console.log('exported', stem + '.png');
  } catch (e) {
    failed++;
    console.error('FAILED', stem, e.message);
  } finally {
    await page.close();
    fs.rmSync(dl, { recursive: true, force: true });
  }
}
await browser.close();
process.exit(failed ? 1 : 0);
