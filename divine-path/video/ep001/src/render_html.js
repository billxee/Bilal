// Render HTML files to transparent PNGs with the pre-installed Playwright Chromium.
// node render_html.js IN_DIR OUT_DIR [W H SCALE]  (default 1920x1080 CSS px at scale 2 = 3840x2160)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [inDir, outDir, W = 1920, H = 1080, S = 2] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: +S });
  const report = {};
  for (const f of fs.readdirSync(inDir).filter(f => f.endsWith('.html')).sort()) {
    await page.goto('file://' + path.resolve(inDir, f));
    await page.waitForFunction(() => document.body.dataset.ready === '1', null, { timeout: 20000 });
    await page.waitForTimeout(100);
    report[f] = await page.evaluate(() => ({ zoom: document.body.dataset.zoom || '1',
      h: document.body.dataset.h, bottom: (() => { const c = document.getElementById('c'); return c ? Math.round(c.getBoundingClientRect().bottom) : 0; })() }));
    await page.screenshot({ path: path.join(outDir, f.replace('.html', '.png')), omitBackground: true });
  }
  await browser.close();
  fs.writeFileSync(path.join(outDir, 'render-report.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify(report));
})();
