#!/usr/bin/env python3
"""Рендер HTML-анимации покадрово в браузере (Playwright): титры, плашки, моушн, мультики.
Страница должна объявить window.frameAt(t) → строка-ключ состояния (может быть async). Одинаковые ключи подряд не
перерисовываются: статичные куски рендерятся мгновенно.
python3 render_html.py page.html out.mp4 --dur 12.5 [--fps 30] [--alpha] [--size 1080x1920] [--audio voice.wav]
  --alpha → вместо видео папка PNG с прозрачностью + list.ffconcat (накладывается поверх ролика)
Как модуль: render(html, out, dur, fps=30, alpha=False, size=(1080, 1920)) → путь."""
import argparse, hashlib, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz


def render(html, out, dur, fps=30, alpha=False, size=(1080, 1920), audio=None, start=0.0, every=None, label=''):
    from playwright.sync_api import sync_playwright
    browser = mz.env().get('browser', 'chromium')
    nf = int(round(dur * fps))
    fdir = out if alpha else out + '_frames'
    if os.path.isdir(fdir):
        shutil.rmtree(fdir)
    os.makedirs(fdir)
    t0 = time.time()
    segs = []                                   # (png, кадров)
    with sync_playwright() as p:
        b = p.chromium.launch(channel=None if browser == 'chromium' else browser, args=['--allow-file-access-from-files', '--disable-web-security'])
        pg = b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=1)
        pg.goto('file:///' + os.path.abspath(html).replace('\\', '/').lstrip('/'))
        pg.wait_for_function('typeof window.frameAt === "function"', timeout=60000)
        pg.evaluate('document.fonts ? document.fonts.ready.then(()=>1) : 1')
        if pg.evaluate('typeof window.ready === "function"'):
            pg.evaluate('window.ready()')
        prev, n_shot = None, 0
        rng = range(nf) if not every else range(0, nf, max(1, int(every * fps)))
        for i in rng:
            t = start + i / fps
            key = pg.evaluate('(async (t) => { const k = await window.frameAt(t); return k == null ? null : String(k); })(%r)' % t)
            if key is not None and key == prev and segs and not every:
                segs[-1][1] += 1
                continue
            f = os.path.join(fdir, '%05d.png' % i)
            pg.screenshot(path=f, omit_background=alpha, type='png')
            segs.append([f, 1])
            prev = key
            n_shot += 1
            if n_shot % 150 == 0:
                mz.say('  … %s кадр %d/%d (%.0f с)' % (label, i, nf, time.time() - t0))
        b.close()
    lst = os.path.join(fdir, 'list.ffconcat')
    with open(lst, 'w', encoding='utf-8') as fh:
        fh.write('ffconcat version 1.0\n')
        for f, k in segs:
            fh.write("file '%s'\nduration %.6f\n" % (os.path.basename(f), k / fps))
        fh.write("file '%s'\n" % os.path.basename(segs[-1][0]))
    if alpha or every:
        return lst
    args = ['-f', 'concat', '-safe', '0', '-i', lst]
    if audio:
        args += ['-i', audio]
    args += ['-vf', 'fps=%s,format=yuv420p' % fps, '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-t', '%.3f' % dur]
    if audio:
        args += ['-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    mz.run(args + ['-movflags', '+faststart', out])
    shutil.rmtree(fdir, ignore_errors=True)
    mz.say('✓ Рендер %s: %d кадров (%d уникальных) за %.0f с → %s' % (label, nf, len(segs), time.time() - t0, out))
    return out


def stills(html, out_jpg, times, size=(1080, 1920), cols=6):
    """Стоп-кадры в моменты times одним листом (для согласования раскадровки до полного рендера)."""
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageDraw
    browser = mz.env().get('browser', 'chromium')
    tiles = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel=None if browser == 'chromium' else browser, args=['--allow-file-access-from-files', '--disable-web-security'])
        pg = b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=1)
        pg.goto('file:///' + os.path.abspath(html).replace('\\', '/').lstrip('/'))
        pg.wait_for_function('typeof window.frameAt === "function"', timeout=60000)
        pg.evaluate('document.fonts ? document.fonts.ready.then(()=>1) : 1')
        if pg.evaluate('typeof window.ready === "function"'):
            pg.evaluate('window.ready()')
        for t in times:
            pg.evaluate('(async (t) => { await window.frameAt(t); })(%r)' % t)
            tmp = out_jpg + '.tmp.png'
            pg.screenshot(path=tmp, type='png')
            im = Image.open(tmp).convert('RGB').resize((size[0] // 4, size[1] // 4))
            ImageDraw.Draw(im).text((6, 6), '%.1f с' % t, fill=(255, 0, 0))
            tiles.append(im)
        b.close()
    os.remove(out_jpg + '.tmp.png')
    w, h = tiles[0].size
    cols = min(cols, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w, rows * h), 'black')
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out_jpg, quality=85)
    return out_jpg


if __name__ == '__main__':
    mz.boot()
    ap = argparse.ArgumentParser()
    ap.add_argument('html')
    ap.add_argument('out')
    ap.add_argument('--dur', type=float, required=True)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--alpha', action='store_true')
    ap.add_argument('--size', default='1080x1920')
    ap.add_argument('--audio')
    ap.add_argument('--stills', help='через запятую секунды: вместо рендера — лист стоп-кадров (out = .jpg)')
    a = ap.parse_args()
    sz = tuple(int(v) for v in a.size.lower().split('x'))
    if a.stills:
        print(stills(a.html, a.out, [float(v) for v in a.stills.split(',')], sz))
    else:
        render(a.html, a.out, a.dur, a.fps, a.alpha, sz, a.audio)
