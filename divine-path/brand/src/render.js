// Render every SVG in ../svg to PNG in ../png at its native size.
// Run: node render.js   (uses the pre-installed Playwright Chromium)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const svgDir = path.join(__dirname, '..', 'svg'), pngDir = path.join(__dirname, '..', 'png');
  fs.mkdirSync(pngDir, { recursive: true });
  const browser = await chromium.launch();
  for (const f of fs.readdirSync(svgDir).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(svgDir, f), 'utf8');
    const [, w, h] = svg.match(/width="(\d+)" height="(\d+)"/);
    const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
    await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(pngDir, f.replace('.svg', '.png')), omitBackground: true,
                            clip: { x: 0, y: 0, width: +w, height: +h } });
    await page.close();
  }
  await browser.close();
  console.log('rendered');
})();
