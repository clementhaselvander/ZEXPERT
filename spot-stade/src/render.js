// Rend le calque animé (overlay.html, fond transparent) image par image
// et le superpose à fond.mp4 avec la musique.
// Usage : node render.js [sortie.mp4] [musique.wav]
//         node render.js --stills t1,t2,... dossier
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path');
const FPS = 30;

(async () => {
  const args = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, process.env.OVERLAY || 'overlay.html') + '?render=1');
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  const fond = path.join(__dirname, process.env.FOND || 'fond.mp4');

  if (args[0] === '--stills') {
    const dir = args[2] || '.';
    for (const t of args[1].split(',').map(Number)) {
      await page.evaluate(t => render(t), t);
      const ov = path.join(dir, `ov_${t}.png`);
      await page.screenshot({ path: ov, omitBackground: true });
      execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-ss', String(t), '-i', fond, '-i', ov,
        '-filter_complex', 'overlay', '-frames:v', '1', path.join(dir, `spot_${t}.jpg`)]);
    }
    await browser.close();
    return;
  }

  const out = args[0] || 'spot.mp4';
  const music = args[1];
  const dur = await page.evaluate(() => DUR);
  const frames = Math.round(dur * FPS);
  const ffArgs = ['-y', '-loglevel', 'error', '-i', fond, '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-'];
  if (music) ffArgs.push('-i', music);
  ffArgs.push('-filter_complex', '[0:v][1:v]overlay=format=auto,format=yuv420p[v]', '-map', '[v]');
  if (music) ffArgs.push('-map', '2:a', '-c:a', 'aac', '-b:a', '256k');
  ffArgs.push('-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-movflags', '+faststart', '-t', String(dur), out);
  const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'ignore', 'inherit'] });
  for (let i = 0; i < frames; i++) {
    await page.evaluate(t => render(t), i / FPS);
    const buf = await page.screenshot({ omitBackground: true });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`frame ${i}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done', out);
})();
