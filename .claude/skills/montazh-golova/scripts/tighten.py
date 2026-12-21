#!/usr/bin/env python3
"""Сжать паузы в озвучке (ИИ-голос любит долгие паузы) и выровнять темп.
python3 tighten.py --job имя [--name voice] [--pause 0.12] [--tempo 1.0] [--pitch 0]
  --pause  сколько тишины оставить между словами, с (между предложениями — в 1,6 раза больше)
  --tempo  ускорить речь без изменения тона (1.05–1.12 — живее), --pitch  сдвиг тона в полутонах (−0.5 — чуть ниже)
→ voice.wav (48 кГц) и words_cut.json (слова на новой шкале времени) — дальше как у «говорящей головы»."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--name', default='voice')
    ap.add_argument('--pause', type=float, default=0.12)
    ap.add_argument('--tempo', type=float, default=1.0)
    ap.add_argument('--pitch', type=float, default=0.0)
    a = ap.parse_args()
    J = mz.job(a.job)
    src = os.path.join(J, a.name + '_raw.mp3')
    if not os.path.exists(src):
        src = os.path.join(J, a.name + '_raw.wav')
    words = mz.load(os.path.join(J, a.name + '_words.json'))
    SR = 48000
    x = mz.read_audio(src, SR)
    db = mz.energy_db(x, SR, 0.01)
    floor, loud = np.percentile(db, 5), np.percentile(db, 95)
    thr = max(floor + 8, loud - 32)
    quiet = db < thr
    # тихие участки длиннее 0,2 с между словами — сжимаем
    keep = np.ones(len(x), bool)
    ends = {round(w['e'], 2): w['w'][-1:] in '.!?…' for w in words}
    i, n = 0, len(quiet)
    cuts = []
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            dur = (j - i) * 0.01
            t0 = i * 0.01
            sent = any(abs(t0 - e) < 0.25 and v for e, v in ends.items())
            want = a.pause * (1.6 if sent else 1.0)
            if i == 0:
                want = 0.05
            if j >= n:
                want = 0.25
            if dur > max(want + 0.06, 0.22):                  # короткие тишины внутри слов не трогаем
                c0 = t0 + want / 2
                c1 = j * 0.01 - want / 2
                cuts.append((c0, c1))
                keep[int(c0 * SR):int(c1 * SR)] = False
            i = j
        else:
            i += 1
    y = x[keep]
    # новые времена слов

    def remap(t):
        sh = sum(min(c1, t) - c0 for c0, c1 in cuts if c0 < t)
        return max(0.0, t - sh)
    W = [dict(i=k, w=w['w'], s=round(remap(w['s']) / a.tempo, 3), e=round(remap(w['e']) / a.tempo, 3)) for k, w in enumerate(words)]
    import wave
    tmp = os.path.join(J, a.name + '_tight.wav')
    with wave.open(tmp, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    f = 2 ** (a.pitch / 12)
    af = 'aresample=48000'
    if a.pitch:
        af += ',asetrate=48000*%.6f,aresample=48000,atempo=%.6f' % (f, 1 / f)
    if abs(a.tempo - 1) > 1e-3:
        af += ',atempo=%.4f' % a.tempo
    mz.run(['-i', tmp, '-af', af, '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', os.path.join(J, 'voice.wav')])
    mz.save(os.path.join(J, 'words_cut.json'), W)
    total = len(y) / SR / a.tempo
    mz.save(os.path.join(J, 'pieces.json'), dict(fps=30, total=round(total, 3), pieces=[]))
    mz.say('✓ Голос: %.1f с → %.1f с (паузы сжаты: %d), слов %d → voice.wav, words_cut.json' % (len(x) / SR, total, len(cuts), len(W)))


if __name__ == '__main__':
    main()
