// Renders the welcome film to MP4 (H.264) + poster images.
// Usage: node render.js            -> all four versions
//        node render.js --still 4.5 -> PNG stills at t=4.5 for checking
// Needs: Playwright (Chromium) and ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const FPS = 30;
const OUT = path.join(__dirname, '..', 'assets', 'video');
const versions = [
  { lang: 'en', w: 1920, h: 1080, name: 'welcome-en' },
  { lang: 'fr', w: 1920, h: 1080, name: 'welcome-fr' },
  { lang: 'en', w: 720, h: 1280, name: 'welcome-en-portrait' },
  { lang: 'fr', w: 720, h: 1280, name: 'welcome-fr-portrait' },
];

(async () => {
  const stillIdx = process.argv.indexOf('--still');
  const only = process.argv.includes('--only') ? process.argv[process.argv.indexOf('--only') + 1] : null;
  const browser = await chromium.launch();
  for (const v of versions) {
    if (only && v.name !== only) continue;
    const page = await browser.newPage({ viewport: { width: v.w, height: v.h } });
    await page.goto('file://' + path.join(__dirname, 'intro.html') + `?render=1&lang=${v.lang}&w=${v.w}&h=${v.h}`);
    await page.evaluate(() => window.ready);
    const canvas = await page.$('canvas');
    if (stillIdx > 0) {
      for (const t of process.argv.slice(stillIdx + 1).filter(a => !isNaN(+a)).map(Number)) {
        await page.evaluate(t => window.renderFrame(t), t);
        await canvas.screenshot({ path: path.join(process.env.STILL_DIR || '/tmp', `${v.name}-${t}.png`) });
      }
      await page.close(); continue;
    }
    const dur = await page.evaluate(() => window.DURATION);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '26', '-movflags', '+faststart', '-an',
      path.join(OUT, v.name + '.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
    const frames = Math.round(dur * FPS) + FPS; // hold the last second
    for (let f = 0; f < frames; f++) {
      const t = Math.min(f / FPS, dur);
      const data = await page.evaluate(t => { window.renderFrame(t); return document.querySelector('canvas').toDataURL('image/jpeg', 0.95); }, t);
      if (!ff.stdin.write(Buffer.from(data.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    // start image = first frame (shown while the film loads)
    await page.evaluate(() => window.renderFrame(0));
    await canvas.screenshot({ path: path.join(OUT, v.name + '-start.jpg'), type: 'jpeg', quality: 80 });
    // poster = final frame (used when motion is reduced)
    await page.evaluate(t => window.renderFrame(t), dur);
    await canvas.screenshot({ path: path.join(OUT, v.name + '-poster.jpg'), type: 'jpeg', quality: 85 });
    console.log('rendered', v.name);
    await page.close();
  }
  await browser.close();
})();
