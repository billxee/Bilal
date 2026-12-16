// Capture render/motion/index.html frame by frame (window.seek(t)) and encode H.264 1080p30.
// node motion_capture.js PAGE OUT.mp4 FROM_FRAME TO_FRAME   (TO exclusive)
// node motion_capture.js PAGE --stills OUT_DIR t1 t2 ...      (PNG stills for checking)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');

(async () => {
  const [page_, a1, ...rest] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--disable-gpu-vsync', '--force-color-profile=srgb'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(page_));
  await page.waitForFunction(() => document.body.dataset.ready === '1', null, { timeout: 60000 });
  if (a1 === '--stills') {
    const [dir, ...ts] = rest; fs.mkdirSync(dir, { recursive: true });
    for (const t of ts) {
      await page.evaluate(x => window.seek(x), +t);
      await page.screenshot({ path: path.join(dir, `t${(+t).toFixed(2).padStart(7, '0')}.png`) });
    }
    await browser.close(); return;
  }
  const out = a1, from = +rest[0], to = +rest[1], fps = 30;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-tune', 'film',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = from; f < to; f++) {
    await page.evaluate(x => window.seek(x), f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - from) % 300 === 0) console.log(`${path.basename(out)} frame ${f} (${((Date.now() - t0) / Math.max(1, f - from)).toFixed(0)} ms/f)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log(`${path.basename(out)} done ${to - from} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})();
