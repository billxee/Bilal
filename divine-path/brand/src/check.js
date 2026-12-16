// Report the bounding box of all drawn content vs. each platform's safe area.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const zones = { 'youtube-banner-2560x1440.svg': [507, 508, 2053, 931], 'facebook-cover-1640x624.svg': [265, 40, 1375, 400] };
(async () => { const b = await chromium.launch();
  for (const [f, [x1, y1, x2, y2]] of Object.entries(zones)) {
    const p = await b.newPage(); await p.setContent(fs.readFileSync(path.join(__dirname, '..', 'svg', f), 'utf8'));
    await p.evaluate(() => document.fonts.ready);
    const boxes = await p.evaluate(() => [...document.querySelectorAll('svg > g, svg > text, svg > line')].map(e => { const r = e.getBoundingClientRect(); return [e.tagName, r.left|0, r.top|0, r.right|0, r.bottom|0]; }));
    for (const [t, l, tp, r, bt] of boxes) console.log(f, t, l, tp, r, bt, (l >= x1 && tp >= y1 && r <= x2 && bt <= y2) ? 'OK' : 'OUTSIDE');
  } await b.close(); })();
