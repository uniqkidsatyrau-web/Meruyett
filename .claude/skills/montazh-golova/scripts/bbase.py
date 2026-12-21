#!/usr/bin/env python3
"""Картинка для видео без съёмки: кадры по смыслу под озвучку (без говорящей головы) + мокапы телефона с экранами продукта.
plan.json в папке задания (пишет Claude по смыслу текста, номера слов — из words_cut.json), планы подряд, без дыр:
  [{"from": 0,  "clip": "K03", "start": 2.0, "note": "хук — до"},
   {"from": 9,  "clip": "K11", "start": 0.0},
   {"from": 17, "phone": ["Исходники/Экраны/01.png", "Исходники/Экраны/02.png"], "plaques": ["32 тренировки"]},
   {"from": 30, "clip": "K07", "start": 5.5}]
  план идёт с начала слова from до начала следующего плана (последний — до конца). Кадр всегда на весь экран 9:16, без размытого фона и сдвигов;
  кадрирование — по человеку; "cx": 0.3 — сдвинуть кадрирование по ширине вручную. Титры потом сами встанут сверху или снизу, где нет лица.
  "phone" — телефон с твоими экранами (по одному на кусок) и плашками, вылетающими из экрана; фон — фирменный.
python3 bbase.py --job имя → base.mp4 (картинка + голос), shots.json, check_base.jpg"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mz
mz.boot()
import base as BS
import faces as FC
import fonts as FT
from render_html import render

W, H = mz.W, mz.H


def phone_clip(J, n, q, dur, fps, B):
    col = B['colors']
    screens = []
    for s in q.get('phone', []):
        p = s if os.path.isabs(s) else os.path.join(mz.project(), s)
        if os.path.exists(p):
            screens.append('file:///' + os.path.abspath(p).replace('\\', '/').lstrip('/'))
    data = dict(screens=screens, plaques=q.get('plaques', []), dur=dur, bg=col.get('bg', '#ffffff'), bg2=q.get('bg2', '#f3f3f5'),
                accent=col['accent'], accent_text=col.get('accent_text', '#fff'), wm=B['font_main'].get('weight', 600),
                upper=B['font_main'].get('upper', True), tracking=B['font_main'].get('tracking', 0), top=q.get('top', 640))
    html = open(os.path.join(mz.ASSETS, 'phone.html'), encoding='utf-8').read().replace('/*FONTS*/', FT.css(B)).replace('__DATA__', json.dumps(data, ensure_ascii=False))
    hp = os.path.join(J, 'b', 'phone_%03d.html' % n)
    open(hp, 'w', encoding='utf-8').write(html)
    out = os.path.join(J, 'b', 'b%03d.mp4' % n)
    render(hp, out, dur, fps, label='телефон')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--fps', type=int, default=30)
    a = ap.parse_args()
    J = mz.job(a.job)
    B = mz.brand()
    WC = mz.load(os.path.join(J, 'words_cut.json'))
    PL = mz.load(os.path.join(J, 'plan.json'))
    clips = mz.load(os.path.join(J, 'clips.json'), {}) or {}
    if not PL:
        sys.exit('⚠ Нет plan.json')
    voice = os.path.join(J, 'voice.wav')
    total = mz.probe(voice)['duration']
    fps = a.fps
    import numpy as np
    x = mz.read_audio(voice, 16000)
    db = mz.energy_db(x, 16000, 0.01)

    def snap(t):
        if t <= 0.05:
            return 0.0
        i0, i1 = int(max(0, t - 0.22) / 0.01), int((t + 0.03) / 0.01)
        return (i0 + int(np.argmin(db[i0:i1 + 1]))) * 0.01 if i1 > i0 else t
    PL = sorted(PL, key=lambda q: int(q.get('from', 0)))
    starts = [0.0] + [snap(WC[int(q['from'])]['s']) for q in PL[1:]]
    ends = starts[1:] + [total]
    os.makedirs(os.path.join(J, 'b'), exist_ok=True)
    lst, shots = [], []
    for n, (q, t0, t1) in enumerate(zip(PL, starts, ends)):
        F0, F1 = int(round(t0 * fps)), int(round(t1 * fps))
        if F1 - F0 < 2:
            continue
        need = (F1 - F0) / fps
        heads = []
        if 'phone' in q:
            out = phone_clip(J, n, q, need, fps, B)
            mz.say('  %5.2f–%5.2f  телефон: %d экр. %s' % (F0 / fps, F1 / fps, len(q['phone']), ' · '.join(q.get('plaques', []))))
        else:
            c = clips.get(q['clip'], {})
            path = c.get('path') or q['clip']
            if not os.path.isabs(path):
                path = os.path.join(mz.project(), path)
            if not os.path.exists(path):
                sys.exit('⚠ Нет клипа ' + q['clip'])
            info = mz.probe(path)
            img = c.get('image') or not info['duration']
            st = 0 if img else BS.clean_start(path, float(q.get('start', 0)), need, info['duration'])
            ts = [st + 0.1, st + need / 2, st + need - 0.1]
            fc = BS.face_center(path, ts, info) if not img else None
            cx = float(q['cx']) if 'cx' in q else (fc[0] if fc else 0.5)
            crop = BS.crop_for(info, cx, min(0.62, max(0.38, fc[1] + 0.12)) if fc else 0.5, 1.0) if not img else None
            pre = ('crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos' % (crop[2], crop[3], crop[0], crop[1], W, H)) if not img else \
                'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (W, H, W, H)
            if img:                                            # картинка — медленный наезд, чтобы кадр жил
                nfr = F1 - F0
                pre += ",zoompan=z='1+0.08*on/%d':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d" % (max(1, nfr), W, H, fps)
            else:
                for im in FC.frames(path, ts, 540, pre, height=960):
                    for f in FC.detect(im):
                        heads.append(FC.head(f, W / 540))
            out = os.path.join(J, 'b', 'b%03d.mp4' % n)
            inp = ['-loop', '1', '-i', path] if img else ['-ss', '%.3f' % st, '-i', path]
            mz.run(inp + ['-an', '-frames:v', F1 - F0, '-filter_complex', '[0:v]%s,setsar=1,fps=%d,format=yuv420p[v]' % (pre, fps),
                          '-map', '[v]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-r', fps, out])
            mz.say('  %5.2f–%5.2f  %s с %.1f с  %s' % (F0 / fps, F1 / fps, q['clip'], st, q.get('note', '')))
        lst.append("file '%s'" % out.replace('\\', '/').replace("'", "'\\''"))
        shots.append(dict(kind='phone' if 'phone' in q else 'broll', clip=q.get('clip', 'телефон'), t0=F0 / fps, t1=F1 / fps,
                          heads=heads, note=q.get('note', ''), phone_box=[230, q.get('top', 640) - 20, 850, q.get('top', 640) + 990] if 'phone' in q else None))
    open(os.path.join(J, 'b', 'list.txt'), 'w', encoding='utf-8').write('\n'.join(lst) + '\n')
    out = os.path.join(J, 'base.mp4')
    mz.run(['-f', 'concat', '-safe', '0', '-i', os.path.join(J, 'b', 'list.txt'), '-i', voice, '-map', '0:v', '-map', '1:a', '-t', '%.3f' % total,
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', fps, '-c:a', 'aac', '-b:a', '192k', out])
    mz.save(os.path.join(J, 'shots.json'), dict(fps=fps, total=total, shots=shots))
    BS.check_sheet(J, out, shots)
    mz.say('✓ Картинка: %.1f с, планов %d → %s' % (total, len(shots), out))
    mz.say('  Проверь лист: ' + os.path.join(J, 'check_base.jpg'))


if __name__ == '__main__':
    main()
