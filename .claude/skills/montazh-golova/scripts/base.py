#!/usr/bin/env python3
"""Картинка ролика «говорящая голова» (без титров): куски головы + перебивки сверху.
- вертикаль 9:16 1080×1920, кадрирование по лицу;
- крупность меняется на каждой склейке головы: 100% ↔ 120% (--zoom 1.2), приближение — вокруг лица;
- кадр не опускаем и фон не размываем: титры сами встают сверху или снизу, где нет лица (titles.py);
- перебивки по плану broll.json (пишет Claude по смыслу речи и листам кадров):
  [{"from": 12, "to": 18, "clip": "K07", "start": 3.5, "fit": "auto", "note": "живот — до"}, …]
  from/to — номера слов в words_cut.json (перебивка с начала слова from до начала слова после to);
  можно вместо них "t0"/"t1" в секундах ролика. Перебивка всегда на весь кадр 9:16, кадрирование — по человеку в кадре.
  "cx": 0.3 — сдвинуть кадрирование по ширине вручную (0 — левый край исходника, 1 — правый), если скрипт обрезал не то.
python3 base.py --job имя [--zoom 1.2]
→ base.mp4 (картинка + голос), shots.json (планы и головы на них — для титров), check_base.jpg (лист проверки)"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()
import faces as FC

W, H = mz.W, mz.H


def scene_cuts(path):
    """Склейки внутри клипа (ffmpeg scene) — перебивку ставим в кусок без склеек. Кэш в .montazh/cuts.json"""
    cache_p = os.path.join(mz.home(), 'cuts.json')
    cache = mz.load(cache_p, {}) or {}
    key = '%s|%d' % (path, int(os.path.getmtime(path)) if os.path.exists(path) else 0)
    if key in cache:
        return cache[key]
    import re, subprocess
    r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-i', path, '-an', '-vf', "scale=160:-2,select='gt(scene,0.32)',showinfo", '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    cuts = [round(float(m), 3) for m in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    cache[key] = cuts
    mz.save(cache_p, cache)
    return cuts


def clean_start(path, s0, need, dur):
    cs = [0.0] + [c for c in scene_cuts(path) if 0 < c < dur] + [dur]
    best = None
    for a, b in zip(cs, cs[1:]):
        lo, hi = a + (0.08 if a else 0), b - 0.08 - need
        if hi < lo:
            continue
        st = min(max(s0, lo), hi)
        if best is None or abs(st - s0) < abs(best - s0):
            best = st
    if best is None:                                   # нет куска нужной длины без склейки — берём как есть
        best = max(0.0, min(s0, dur - need - 0.05))
    return round(best, 3)


def crop_for(info, cx, cy, z):
    """Кадрирование источника в 9:16 вокруг точки (cx, cy) (доли кадра), с приближением z. → (x, y, w, h) в пикселях источника"""
    sw, sh = info['w'], info['h']
    if sw / sh > W / H:
        ch, cw = sh, sh * W / H
    else:
        cw, ch = sw, sw * H / W
    cw, ch = cw / z, ch / z
    x = min(max(cx * sw - cw / 2, 0), sw - cw)
    y = min(max(cy * sh - ch / 2, 0), sh - ch)
    return int(x) // 2 * 2, int(y) // 2 * 2, int(cw) // 2 * 2, int(ch) // 2 * 2


def heads_in(video, times, crop, info, vf_pre=''):
    """Головы в кадре после кадрирования crop, в координатах 1080×1920"""
    ims = FC.frames(video, times, 540, vf_pre)
    out = []
    sx = 540 / info['w']
    for im in ims:
        for f in FC.detect(im):
            x0, y0, x1, y1 = FC.head(f, 1 / sx)                 # пиксели источника
            cx, cy, cw, ch = crop
            k = W / cw
            out.append(((x0 - cx) * k, (y0 - cy) * k, (x1 - cx) * k, (y1 - cy) * k))
    return [h for h in out if h[2] > 0 and h[0] < W and h[3] > 0 and h[1] < H]


def face_center(video, times, info):
    ims = FC.frames(video, times, 540)
    best = []
    for im in ims:
        fs = FC.detect(im)
        if fs:
            f = max(fs, key=lambda q: q[2] * q[3])
            best.append(((f[0] + f[2] / 2) / im.shape[1], (f[1] + f[3] / 2) / im.shape[0], f[3] / im.shape[0]))
    if not best:
        return None
    n = len(best)
    return sum(b[0] for b in best) / n, sum(b[1] for b in best) / n, sum(b[2] for b in best) / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--zoom', type=float, default=1.2)
    a = ap.parse_args()
    J = mz.job(a.job)
    src = mz.load(os.path.join(J, 'source.json'))
    P = mz.load(os.path.join(J, 'pieces.json'))
    WC = mz.load(os.path.join(J, 'words_cut.json'))
    BR = mz.load(os.path.join(J, 'broll.json'), []) or []
    clips = mz.load(os.path.join(J, 'clips.json'), {}) or {}
    fps, total = P['fps'], P['total']
    video = src['path']
    hd = os.path.join(J, 'h')
    os.makedirs(hd, exist_ok=True)
    shots, lst = [], []
    mz.say('• Голова: %d кусков (крупность 100%% ↔ %d%%, кадр по лицу) …' % (len(P['pieces']), round(a.zoom * 100)))
    for p in P['pieces']:
        k = p['k']
        d = p['b'] - p['a']
        ts = [p['a'] + 0.1, p['a'] + d / 2, p['b'] - 0.1]
        fc = face_center(video, ts, src) or (0.5, 0.42, 0.2)
        z = a.zoom if (k % 2 == 1 and a.zoom > 1) else 1.0
        cx, cy = fc[0], fc[1] + (0.10 if z > 1 else 0.06)          # чуть ниже лица: в кадре и лицо, и плечи
        crop = crop_for(src, cx, cy, z)
        vf_pre = 'crop=%d:%d:%d:%d' % (crop[2], crop[3], crop[0], crop[1])
        heads = []
        for im in FC.frames(video, ts, 540, vf_pre):
            for f in FC.detect(im):
                heads.append(FC.head(f, W / 540))
        out = os.path.join(hd, 'h%03d.mp4' % k)
        key = '%s|%.3f|%s|%s|%s' % (video, p['a'], p['frames'], vf_pre, fps)   # кусок уже готов с теми же параметрами — не пересчитываем
        kf = out + '.key'
        if not (os.path.exists(out) and os.path.getsize(out) > 0 and os.path.exists(kf) and open(kf, encoding='utf-8').read() == key):
            mz.run(['-ss', '%.3f' % p['a'], '-i', video, '-an', '-frames:v', p['frames'], '-filter_complex',
                    '[0:v]%s,scale=%d:%d:flags=lanczos,setsar=1,fps=%s,format=yuv420p[v]' % (vf_pre, W, H, fps),
                    '-map', '[v]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-r', fps, out])
            open(kf, 'w', encoding='utf-8').write(key)
        lst.append("file '%s'" % out.replace('\\', '/').replace("'", "'\\''"))
        shots.append(dict(kind='head', k=k, t0=p['t0'], t1=p['t1'], zoom=z, heads=heads))
    open(os.path.join(hd, 'list.txt'), 'w', encoding='utf-8').write('\n'.join(lst) + '\n')
    mz.run(['-f', 'concat', '-safe', '0', '-i', os.path.join(hd, 'list.txt'), '-c', 'copy', os.path.join(J, 'head.mp4')])

    # ---- перебивки ----
    import numpy as np
    x = mz.read_audio(os.path.join(J, 'voice.wav'), 16000)
    db = mz.energy_db(x, 16000, 0.01)
    cuts_t = [p['t0'] for p in P['pieces']]

    def snap(t):
        if t <= 0.02:
            return 0.0
        if t >= total - 0.02:
            return total
        near = [c for c in cuts_t if abs(c - t) < 0.09]
        if near:
            return near[0]
        i0, i1 = int(max(0, t - 0.22) / 0.01), int((t + 0.04) / 0.01)
        return (i0 + int(np.argmin(db[i0:i1 + 1]))) * 0.01 if i1 > i0 else t

    plan = []
    for r in BR:
        if 't0' in r:
            t0, t1 = float(r['t0']), float(r['t1'])
        else:
            i, j = int(r['from']), int(r['to'])
            t0 = WC[i]['s']
            t1 = WC[j + 1]['s'] if j + 1 < len(WC) else total
        plan.append(dict(r, t0=snap(t0), t1=snap(t1)))
    plan.sort(key=lambda q: q['t0'])
    for i, q in enumerate(plan):                         # без «вспышек» головы короче 0,4 с между перебивками
        if i + 1 < len(plan) and 0 < plan[i + 1]['t0'] - q['t1'] < 0.4:
            q['t1'] = plan[i + 1]['t0']
        if i + 1 < len(plan) and q['t1'] > plan[i + 1]['t0']:
            q['t1'] = plan[i + 1]['t0']
        nxt = [c for c in cuts_t + [total] if c > q['t1']]
        if nxt and nxt[0] - q['t1'] < 0.35:
            q['t1'] = nxt[0]
        prv = [c for c in cuts_t if c < q['t0']]
        if prv and 0 < q['t0'] - prv[-1] < 0.3:
            q['t0'] = prv[-1]
    bd = os.path.join(J, 'b')
    os.makedirs(bd, exist_ok=True)
    ins, fcs, last = [], [], '0:v'
    if plan:
        mz.say('• Перебивки: %d …' % len(plan))
    for n, q in enumerate(plan):
        c = clips.get(q['clip'], {})
        path = c.get('path') or q.get('path') or q['clip']
        if not os.path.exists(path):
            mz.say('  ⚠ нет клипа %s — пропускаю' % q['clip'])
            continue
        F0, F1 = int(round(q['t0'] * fps)), int(round(q['t1'] * fps))
        if F1 - F0 < 3:
            continue
        need = (F1 - F0) / fps
        info = mz.probe(path)
        img = c.get('image') or not info['duration']
        st = 0 if img else clean_start(path, float(q.get('start', 0)), need, info['duration'])
        ts = [st + 0.1, st + need / 2, st + need - 0.1]
        # всегда на весь кадр 9:16 (без размытого фона и сдвигов): кадрируем по человеку — лицу, если видно
        fcn = face_center(path, ts, info) if not img else None
        cx = float(q['cx']) if 'cx' in q else (fcn[0] if fcn else 0.5)
        crop = crop_for(info, cx, 0.5 if not fcn else min(0.62, max(0.38, fcn[1] + 0.12)), 1.0)
        pre = 'crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos' % (crop[2], crop[3], crop[0], crop[1], W, H)
        heads = []
        if not img:
            for im in FC.frames(path, ts, 540, pre, height=960):
                for f in FC.detect(im):
                    heads.append(FC.head(f, W / 540))
        out = os.path.join(bd, 'b%03d.mp4' % n)
        inp = ['-loop', '1', '-i', path] if img else ['-ss', '%.3f' % st, '-i', path]
        if img:
            pre = 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (W, H, W, H)
        mz.run(inp + ['-an', '-frames:v', F1 - F0, '-filter_complex', '[0:v]%s,setsar=1,fps=%s,format=yuv420p[v]' % (pre, fps),
                      '-map', '[v]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-r', fps, out])
        T0, T1 = F0 / fps, F1 / fps
        ins += ['-i', out]
        idx = len(ins) // 2 + 1                          # 0 — голова, 1 — голос, дальше перебивки
        fcs.append("[%d:v]setpts=PTS-STARTPTS+%.4f/TB[b%d];[%s][b%d]overlay=eof_action=pass:enable='between(t,%.4f,%.4f)'[o%d]" % (
            idx, T0, n, last, n, T0, T1 - 0.5 / fps, n))
        last = 'o%d' % n
        shots.append(dict(kind='broll', clip=q['clip'], note=q.get('note', ''), t0=T0, t1=T1, start=st, heads=heads))
        mz.say('  %5.2f–%5.2f  %s с %.1f с  %s' % (T0, T1, q['clip'], st, q.get('note', '')))
    fc = (';'.join(fcs) + ';[%s]format=yuv420p[v]' % last) if fcs else '[0:v]format=yuv420p[v]'
    out = os.path.join(J, 'base.mp4')
    mz.run(['-i', os.path.join(J, 'head.mp4'), '-i', os.path.join(J, 'voice.wav')] + ins + ['-filter_complex', fc, '-map', '[v]', '-map', '1:a',
           '-t', '%.4f' % total, '-r', fps, '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out])
    # голова под перебивкой не видна — оставляем только видимые куски планов (для титров и проверки)
    br = [(s['t0'], s['t1']) for s in shots if s['kind'] == 'broll']
    vis = []
    for s in shots:
        if s['kind'] != 'head':
            vis.append(s)
            continue
        segs = [(s['t0'], s['t1'])]
        for x0, x1 in br:
            nxt = []
            for u0, u1 in segs:
                if x1 <= u0 or x0 >= u1:
                    nxt.append((u0, u1))
                    continue
                if x0 > u0:
                    nxt.append((u0, x0))
                if x1 < u1:
                    nxt.append((x1, u1))
            segs = nxt
        vis += [dict(s, t0=round(u0, 4), t1=round(u1, 4)) for u0, u1 in segs if u1 - u0 > 0.04]
    shots = sorted(vis, key=lambda s: s['t0'])
    mz.save(os.path.join(J, 'shots.json'), dict(fps=fps, total=total, shots=shots))
    check_sheet(J, out, shots)
    mz.say('✓ Картинка ролика: %.1f с, планов %d → %s' % (total, len(shots), out))
    mz.say('  Лист: ' + os.path.join(J, 'check_base.jpg') + ' — зелёные рамки = головы (титры их обойдут), красные линии = слепые зоны')


def label_font(sz=16):
    from PIL import ImageFont
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', 'C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def check_sheet(J, video, shots):
    """Кадр из середины каждого плана: найденные головы и слепые зоны"""
    TW, TH = (270, 480) if mz.H > mz.W else (480, 270)
    from PIL import Image, ImageDraw
    import subprocess
    vis = [s for s in shots if s['t1'] - s['t0'] > 0.2]
    times = []
    for s in vis:
        times.append((s['t0'] + s['t1']) / 2)
    tiles = []
    for t, s in zip(times, vis):
        r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % t, '-i', video, '-frames:v', '1', '-vf', 'scale=%d:%d' % (TW, TH),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        if len(r.stdout) < TW * TH * 3:
            continue
        im = Image.frombytes('RGB', (TW, TH), r.stdout[:TW * TH * 3]).convert('RGBA')
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        k = TW / W
        d.rectangle([0, 0, TW, mz.SAFE['top'] * k], fill=(0, 0, 0, 110))
        d.rectangle([0, mz.SAFE['bottom'] * k, TW, TH], fill=(0, 0, 0, 110))
        d.line([0, mz.SAFE['top'] * k, TW, mz.SAFE['top'] * k], fill=(255, 40, 40, 255), width=2)
        d.line([0, mz.SAFE['bottom'] * k, TW, mz.SAFE['bottom'] * k], fill=(255, 40, 40, 255), width=2)
        for h in s['heads']:
            d.rectangle([h[0] * k, h[1] * k, h[2] * k, h[3] * k], outline=(40, 255, 80, 255), width=1)
        d.text((4, TH - 22), '%.1fс %s' % (t, s.get('clip', 'голова')), fill=(255, 255, 0, 255), font=label_font())
        tiles.append(Image.alpha_composite(im, ov).convert('RGB'))
    if not tiles:
        return
    cols = min(8, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * TW, rows * TH), 'black')
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * TW, (i // cols) * TH))
    sheet.save(os.path.join(J, 'check_base.jpg'), quality=80)


if __name__ == '__main__':
    main()
