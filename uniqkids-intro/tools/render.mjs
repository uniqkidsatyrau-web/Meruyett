// Рендер: node tools/render.mjs <url> <mode> [...]
//   stills <outDir> t1 t2 ...   — отдельные кадры PNG (с motion blur)
//   video  <out.mp4> [sub]      — все кадры 0..599 → ffmpeg (H.264, yuv420p, 60 fps)
import { createRequire } from 'module';
import { spawn } from 'child_process';
import fs from 'fs';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const [url, mode, ...rest] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(url + '?render');
await page.evaluate(() => window.READY);
console.log(JSON.stringify(await page.evaluate(() => window.debugInfo())));
const grab = async (t, sub) => {
  const b64 = await page.evaluate(([t, sub]) => { window.renderFrame(t, sub); return document.getElementById('out').toDataURL('image/png').split(',')[1]; }, [t, sub]);
  return Buffer.from(b64, 'base64');
};
if (mode === 'stills') {
  const [dir, ...ts] = rest; fs.mkdirSync(dir, { recursive: true });
  for (const t of ts) fs.writeFileSync(`${dir}/t${(+t).toFixed(3)}.png`, await grab(+t, 5));
} else if (mode === 'video') {
  const [outFile, sub = '5'] = rest;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '60', '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '60', '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < 600; i++) {
    const buf = await grab(i / 60, +sub);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log('frame', i, ((Date.now() - t0) / 1000).toFixed(1) + 's');
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('done', ((Date.now() - t0) / 1000).toFixed(1) + 's');
}
await browser.close();
