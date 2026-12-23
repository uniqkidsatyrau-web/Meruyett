#!/usr/bin/env python3
"""Нарезка речи без пауз по решению монтажёра (keep.json) — склейки только в тишине, слова не обрезаются.
keep.json в папке задания (пишет Claude после чтения transcript.txt):
  {"keep": [[0, 14], [31, 52], [60, 88, {"pre": 0.06, "post": 0.12}]]}
  — диапазоны номеров слов (включительно) в порядке ролика; из дублей — последний; без «эээ», оговорок и повторов.
  — третий элемент необязателен: добавить запас тишины до/после куска, с (если проверка нашла обрезанное слово);
    {"a": 158.40} / {"b": 157.90} — жёсткое начало/конец куска в секундах исходника (если «эээ» вплотную к слову).
python3 cut.py --job имя [--gap 0.30] [--breath 0.10]
→ pieces.json (куски исходника), voice.wav (голос без пауз), words_cut.json (слова на новой шкале времени)"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()
import numpy as np

SR = 48000
HOP = 0.01


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--gap', type=float, default=0.30, help='паузы внутри куска длиннее этого режем, с')
    ap.add_argument('--qthr', type=float, default=None, help='порог тишины для пауз внутри куска, дБ (для шумных записей)')
    ap.add_argument('--breath', type=float, default=0.10, help='сколько тишины оставить на склейке, с')
    a = ap.parse_args()
    J = mz.job(a.job)
    W = mz.load(os.path.join(J, 'words.json'))
    K = mz.load(os.path.join(J, 'keep.json'))
    src = mz.load(os.path.join(J, 'source.json'))
    if not W or not K:
        sys.exit('⚠ Нет words.json или keep.json в ' + J)
    fps = mz.nice_fps(src['fps'])
    x = mz.read_audio(os.path.join(J, 'audio48.wav'), SR)
    db = mz.energy_db(x, SR, HOP)
    floor, loud = np.percentile(db, 10), np.percentile(db, 95)
    thr = floor + max(6.0, 0.22 * (loud - floor))          # ниже — тишина
    qthr = max(thr, loud - 24.0)                            # для пауз внутри куска: тише этого — пауза или вдох
    if a.qthr is not None:                                  # шумная запись (ветер, улица): порог пауз вручную, дБ
        qthr = a.qthr

    def fr(t):
        return int(max(0, min(len(db) - 1, round(t / HOP))))

    def quiet_point(lo, hi, prefer):
        """Самое тихое место в [lo, hi], при равенстве — ближе к prefer"""
        if hi <= lo:
            return prefer
        i0, i1 = fr(lo), fr(hi)
        seg = db[i0:i1 + 1]
        m = seg.min()
        cand = [i0 + k for k, v in enumerate(seg) if v <= m + 1.5]
        return min(cand, key=lambda k: abs(k * HOP - prefer)) * HOP

    def start_of(i, pre):
        s = W[i]['s']
        lo = max(W[i - 1]['e'] if i > 0 else 0.0, s - 0.35)
        k = fr(s)
        if db[k] < thr:                                        # Whisper начал слово в тишине — идём вперёд до первого звука
            k1 = fr(min(W[i]['e'], s + 2.0))
            while k < k1 and db[k] < thr:
                k += 1
            lo = max(lo, (k - 25) * HOP)
        # начало звука слова: идём назад, пока громко, потом ещё — пока звук выше шума (тихие «н», «м», «с» в начале слова)
        while k > fr(lo) and db[k - 1] > thr:
            k -= 1
        k2 = k
        while k2 > max(fr(lo), k - 15) and db[k2 - 1] > floor + 4:
            k2 -= 1
        k = k2
        t = k * HOP - 0.03 - pre                               # 30 мс запаса до первого звука
        return max(lo if i > 0 else 0.0, t)

    def end_of(i, post):
        e = W[i]['e']
        hi = min(W[i + 1]['s'] if i + 1 < len(W) else len(x) / SR, e + 0.45)
        k = fr(e)
        if db[k] < thr:                                        # Whisper растянул слово в тишину — назад до последнего звука
            k0 = fr(max(W[i]['s'], e - 2.0))
            while k > k0 and db[k] < thr:
                k -= 1
            hi = min(hi, (k + 45) * HOP)
        quiet = 0
        while k < fr(hi):                                      # хвост слова: ждём 60 мс тишины подряд
            quiet = quiet + 1 if db[k] < thr else 0
            if quiet >= 6:
                k -= 5
                break
            k += 1
        k2 = k                                                 # тихий хвост слова («т», «сь») — пока звук выше шума, до 0,15 с
        while k2 < min(fr(hi), k + 15) and db[k2] > floor + 4:
            k2 += 1
        k = max(k, k2 - 3)
        t = k * HOP + 0.05 + post                              # 50 мс запаса после последнего звука
        return min(hi, t) if i + 1 < len(W) else min(len(x) / SR, t)

    pieces = []
    for r in K['keep']:
        i0, i1 = int(r[0]), int(r[1])
        opt = r[2] if len(r) > 2 and isinstance(r[2], dict) else {}
        pre, post = float(opt.get('pre', 0)), float(opt.get('post', 0))
        # внутренние паузы длиннее gap — тоже вырезаем
        runs, cur = [], [i0]
        for i in range(i0 + 1, i1 + 1):
            if W[i]['s'] - W[i - 1]['e'] > a.gap:
                runs.append((cur[0], i - 1))
                cur = [i]
            else:
                cur.append(i)
        runs.append((cur[0], i1))
        for j, (u0, u1) in enumerate(runs):
            s = start_of(u0, pre if j == 0 else 0)
            e = end_of(u1, post if j == len(runs) - 1 else 0)
            if j == 0 and 'a' in opt:                       # жёсткое начало куска, с (когда «эээ» вплотную к слову)
                s = float(opt['a'])
            if j == len(runs) - 1 and 'b' in opt:           # жёсткий конец куска, с
                e = float(opt['b'])
            # тишина внутри куска, которую Whisper «спрятал» в растянутое слово, — тоже вырезаем (по громкости)
            sub, k0, run_q = [], fr(s), 0
            k = fr(s + 0.15)
            while k < fr(e - 0.15):
                run_q = run_q + 1 if db[k] < qthr else 0
                if run_q == int(a.gap / HOP) + 3:
                    q0 = k - run_q + 1
                    while k < fr(e - 0.15) and db[k] < qthr:
                        k += 1
                    sub.append((k0 * HOP, q0 * HOP + 0.06, k * HOP - 0.04))
                    k0 = k
                    run_q = 0
                k += 1
            if not sub:
                pieces.append(dict(a=round(s, 3), b=round(e, 3), w0=u0, w1=u1))
                continue
            iv, a0 = [], s
            for (_, cut_b, next_a) in sub:
                iv.append([a0, cut_b])
                a0 = next_a
            iv.append([a0, e])
            own = [[] for _ in iv]
            for wi in range(u0, u1 + 1):                    # слово — в тот кусок, где оно начинается
                ws_ = W[wi]['s']
                m = next((n for n, (x0, x1) in enumerate(iv) if ws_ < x1), len(iv) - 1)
                own[m].append(wi)
            last = u0 - 1
            for (x0, x1), ow in zip(iv, own):
                if ow:
                    pieces.append(dict(a=round(x0, 3), b=round(x1, 3), w0=ow[0], w1=ow[-1]))
                    last = ow[-1]
                elif x1 - x0 > 0.08:                        # хвост слова после «тихой» точки внутри него — не теряем
                    pieces.append(dict(a=round(x0, 3), b=round(x1, 3), w0=last + 1, w1=last))
    # стыки: оставить на склейке ~breath тишины суммарно (половина в конце куска, половина в начале следующего)
    for p in pieces:
        p['a'] = max(0.0, p['a'] - a.breath / 2 + 0.03)
        p['b'] = p['b'] + a.breath / 2 - 0.05
    # соседние куски, идущие подряд в исходнике почти без зазора, — один кусок (нет лишних склеек)
    merged = []
    for p in pieces:
        if merged and p['a'] - merged[-1]['b'] < 0.12 and p['a'] > merged[-1]['a'] and p['w0'] == merged[-1]['w1'] + 1:
            merged[-1]['b'] = p['b']
            merged[-1]['w1'] = p['w1']
        else:
            merged.append(p)
    # длина каждого куска — целое число кадров, звук режем ровно под видео (без рассинхрона)
    out, words_cut, t = [], [], 0.0
    fade = int(0.006 * SR)
    chunks = []
    for k, p in enumerate(merged):
        n = max(1, round((p['b'] - p['a']) * fps))
        d = n / fps
        p['b'] = round(p['a'] + d, 4)
        seg = x[int(p['a'] * SR):int(p['a'] * SR) + int(round(d * SR))].copy()
        if len(seg) < int(round(d * SR)):
            seg = np.pad(seg, (0, int(round(d * SR)) - len(seg)))
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        chunks.append(seg)
        for i in range(p['w0'], p['w1'] + 1):
            ws = W[i]
            words_cut.append(dict(i=len(words_cut), src=i, w=ws['w'], s=round(max(0, ws['s'] - p['a']) + t, 3),
                                  e=round(min(d, ws['e'] - p['a']) + t, 3), piece=k))
        out.append(dict(k=k, a=p['a'], b=p['b'], frames=n, t0=round(t, 4), t1=round(t + d, 4), w0=p['w0'], w1=p['w1']))
        t += d
    voice = np.concatenate(chunks) if chunks else np.zeros(1, np.float32)
    import wave
    pcm = (np.clip(voice, -1, 1) * 32767).astype('<i2')
    with wave.open(os.path.join(J, 'voice.wav'), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    mz.save(os.path.join(J, 'pieces.json'), dict(fps=fps, total=round(t, 4), pieces=out))
    mz.save(os.path.join(J, 'words_cut.json'), words_cut)
    orig = (W[-1]['e'] - W[0]['s']) if W else 0
    mz.say('✓ Кусков: %d, ролик %.1f с (речь в исходнике %.1f с, вырезано %.1f с пауз и дублей)' % (len(out), t, orig, max(0, orig - t)))
    mz.say('  Проверка, что слова целые: python3 verify.py --job ' + a.job)


if __name__ == '__main__':
    main()
