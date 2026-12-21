#!/usr/bin/env python3
"""Тихий саунд-дизайн: синтез звуков (поп, дзынь, шорох, щелчок, мягкий удар) по списку событий.
python3 sfx.py events.json out.wav DURATION
events.json: [{"t": 0.65, "k": "pop", "f": 900}, {"t": 2.6, "k": "ding"}, {"t": 12.05, "k": "whoosh", "d": 0.5}, ...]
Громкость намеренно низкая: звук должен еле слышаться под музыкой."""
import json, math, struct, sys, wave, random

SR = 48000
events, out, dur = json.load(open(sys.argv[1])), sys.argv[2], float(sys.argv[3])
N = int(dur * SR)
L = [0.0] * N; R = [0.0] * N
rnd = random.Random(7)

def add(i0, samples, pan=0.0):
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    for k, v in enumerate(samples):
        i = i0 + k
        if 0 <= i < N: L[i] += v * gl; R[i] += v * gr

def pop(f=900, amp=0.22, d=0.09):
    n = int(d * SR); ph = 0; s = []
    for k in range(n):
        x = k / n; fr = f * (1.0 - 0.45 * x)            # высота съезжает вниз — «пузырёк»
        ph += 2 * math.pi * fr / SR
        env = min(1, k / (0.004 * SR)) * math.exp(-x * 6)
        s.append(amp * env * (math.sin(ph) + 0.25 * math.sin(2 * ph)))
    return s

def ding(amp=0.10, d=0.9):
    n = int(d * SR); s = []
    parts = [(1318.5, 1.0), (1975.5, 0.5), (2637.0, 0.22)]
    for k in range(n):
        x = k / SR; env = min(1, k / (0.003 * SR)) * math.exp(-x * 5.5)
        s.append(amp * env * sum(a * math.sin(2 * math.pi * f * x) for f, a in parts))
    return s

def whoosh(amp=0.16, d=0.5):
    n = int(d * SR); s = []; y = 0; y2 = 0
    for k in range(n):
        x = k / n
        env = math.sin(math.pi * min(1, x / 0.75) / 2) ** 2 * (1 if x < 0.75 else math.exp(-(x - 0.75) * 14))
        cut = 0.02 + 0.10 * math.sin(math.pi * x)       # фильтр «раскрывается» к середине
        w = rnd.uniform(-1, 1); y += cut * (w - y); y2 += cut * (y - y2)
        s.append(amp * 3.0 * env * y2)
    return s

def click(amp=0.10):
    n = int(0.025 * SR); s = []
    for k in range(n):
        x = k / SR; env = math.exp(-x * 260)
        s.append(amp * env * (0.6 * math.sin(2 * math.pi * 3200 * x) + 0.4 * rnd.uniform(-1, 1)))
    return s

def thud(amp=0.18, d=0.22):
    n = int(d * SR); s = []
    for k in range(n):
        x = k / SR; f = 140 - 60 * min(1, x / d)
        s.append(amp * math.exp(-x * 18) * min(1, k / (0.003 * SR)) * math.sin(2 * math.pi * f * x))
    return s

def tick(amp=0.05):
    return pop(f=2200, amp=amp, d=0.03)

for e in events:
    k = e['k']; t = e['t']; a = e.get('a', 1.0); pan = e.get('pan', 0.0)
    if k == 'pop': snd = pop(e.get('f', 900), 0.22 * a)
    elif k == 'ding': snd = ding(0.10 * a)
    elif k == 'whoosh':
        d = e.get('d', 0.5); snd = whoosh(0.16 * a, d); t = t - d * 0.75   # t — пик шороха
    elif k == 'click': snd = click(0.10 * a)
    elif k == 'thud': snd = thud(0.18 * a)
    elif k == 'tick': snd = tick(0.05 * a)
    else: continue
    add(int(t * SR), snd, pan)

peak = max(max(abs(v) for v in L), max(abs(v) for v in R), 1e-9)
g = min(1.0, 0.5 / peak)                                  # страховка от перегруза
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<hh', int(max(-1, min(1, l * g)) * 32767), int(max(-1, min(1, r * g)) * 32767)) for l, r in zip(L, R)))
print(f'{out}: {len(events)} событий, пик {20*math.log10(peak*g):.1f} dBFS')
