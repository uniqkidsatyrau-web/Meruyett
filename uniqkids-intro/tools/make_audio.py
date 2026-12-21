"""Музыка и звуковой дизайн для заставки Uniqkids (10 с, 120 BPM, до мажор).
Всё синтезируется кодом (numpy), без внешних сэмплов.
Запуск: python3 tools/make_audio.py  -> audio/music.wav (48 кГц, стерео, 24 бит)
Карта акцентов совпадает с таймлайном в index.html.
"""
import numpy as np, wave, os, sys

SR = 48000
DUR = 10.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
mixL = np.zeros(N); mixR = np.zeros(N)
revL = np.zeros(N); revR = np.zeros(N)   # посыл в реверб

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def nm(s):  # 'C5' -> midi
    return NOTE[s[:-1]] + 12 * (int(s[-1]) + 1)

def add(sig, t0, gain=1.0, pan=0.0, rev=0.0):
    i0 = int(round(t0 * SR))
    if i0 >= N: return
    if i0 < 0: sig = sig[-i0:]; i0 = 0
    sig = sig[:N - i0]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    mixL[i0:i0 + len(sig)] += sig * gain * l * 1.414
    mixR[i0:i0 + len(sig)] += sig * gain * r * 1.414
    if rev:
        revL[i0:i0 + len(sig)] += sig * gain * rev * l
        revR[i0:i0 + len(sig)] += sig * gain * rev * r

def tt(d): return np.arange(int(d * SR)) / SR
def env_ad(t, a, d):  # атака + экспоненциальный спад
    e = np.exp(-t / d)
    if a > 0: e *= np.clip(t / a, 0, 1)
    return e
def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_fft(x, fc, q=1.0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** (4 * q)); return np.fft.irfft(X, len(x))
def hp_fft(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))
def bp_fft(x, lo, hi): return hp_fft(lp_fft(x, hi), lo)
def sweep_filter(x, f0, f1, bw=0.6):
    """Полосовой фильтр с перестраиваемой частотой: STFT-обработка блоками."""
    out = np.zeros(len(x) + 2048); win = np.hanning(2048); hop = 512
    nblk = max(1, (len(x) - 2048) // hop + 1)
    for b in range(nblk):
        seg = x[b * hop:b * hop + 2048]
        if len(seg) < 2048: seg = np.pad(seg, (0, 2048 - len(seg)))
        u = b / max(1, nblk - 1); fc = f0 * (f1 / f0) ** u
        X = np.fft.rfft(seg * win); f = np.fft.rfftfreq(2048, 1 / SR)
        g = np.exp(-(np.log2(np.maximum(f, 1) / fc) / bw) ** 2)
        out[b * hop:b * hop + 2048] += np.fft.irfft(X * g) * win
    return out[:len(x)] / 1.5

# ---------------- инструменты ----------------
def kick(gain=1.0, big=False):
    t = tt(0.55 if big else 0.35)
    f = 48 + 110 * np.exp(-t / 0.035) + (25 * np.exp(-t / 0.12) if big else 0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * env_ad(t, 0.001, 0.32 if big else 0.18)
    click = rng.standard_normal(len(t)) * env_ad(t, 0, 0.003) * 0.3
    return np.tanh((s + click) * 1.6) * gain

def clap(gain=1.0):
    t = tt(0.3); n = rng.standard_normal(len(t))
    e = np.zeros(len(t))
    for k, d in enumerate([0, 0.011, 0.022]): e += np.where(t >= d, np.exp(-(t - d) / 0.008), 0) * (0.6 if k < 2 else 1)
    e += np.exp(-t / 0.09) * 0.45
    return bp_fft(n * e, 900, 5500) * gain * 1.6

def hat(gain=1.0, open_=False):
    t = tt(0.25 if open_ else 0.08); n = rng.standard_normal(len(t))
    return hp_fft(n, 7000) * env_ad(t, 0, 0.09 if open_ else 0.018) * gain

def crash(gain=1.0):
    t = tt(1.6); n = rng.standard_normal(len(t))
    s = hp_fft(n, 4500) * env_ad(t, 0.002, 0.55) + bp_fft(n, 2500, 9000) * env_ad(t, 0.002, 0.2) * 0.5
    return s * gain

def bass_note(m, dur, gain=1.0):
    t = tt(dur + 0.05); f = midi(m)
    saw = 2 * ((f * t) % 1) - 1
    s = lp_fft(saw * 0.6 + np.sin(2 * np.pi * f * t) * 0.8, 900)
    e = np.clip(t / 0.004, 0, 1) * np.exp(-t / 0.22) * 0.7 + 0.3 * np.clip(t / 0.004, 0, 1)
    e *= np.clip((dur + 0.05 - t) / 0.03, 0, 1)
    return np.tanh(s * e * 1.4) * gain

def marimba(m, gain=1.0, dur=0.6):
    t = tt(dur); f = midi(m)
    s = np.sin(2 * np.pi * f * t) * env_ad(t, 0.001, 0.22) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * env_ad(t, 0, 0.03) \
        + 0.15 * np.sin(2 * np.pi * f * 10 * t) * env_ad(t, 0, 0.008)
    return s * gain

def glock(m, gain=1.0, dur=1.2):
    t = tt(dur); f = midi(m)
    s = np.sin(2 * np.pi * f * t) * env_ad(t, 0.0005, 0.45) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * env_ad(t, 0, 0.12) \
        + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * env_ad(t, 0, 0.05)
    return s * gain

def pluck_chord(ms, gain=1.0, dur=0.35):
    out = None
    for m in ms:
        t = tt(dur); f = midi(m)
        saw = 2 * ((f * t + rng.random()) % 1) - 1
        s = lp_fft(saw, 2600) * env_ad(t, 0.002, 0.11)
        out = s if out is None else out + s
    return out * gain / len(ms)

def pad(ms, dur, gain=1.0):
    t = tt(dur); out = np.zeros(len(t))
    for m in ms:
        for det in (-0.08, 0.08):
            f = midi(m + det); out += 2 * ((f * t + rng.random()) % 1) - 1
    out = lp_fft(out, 1800) / (2 * len(ms))
    e = np.clip(t / 0.25, 0, 1) * np.clip((dur - t) / 0.6, 0, 1)
    return out * e * gain

def pop(m, gain=1.0):  # «буль»-поп буквы: тон с подъёмом высоты
    t = tt(0.16); f0 = midi(m)
    f = f0 * (0.55 + 0.45 * (1 - np.exp(-t / 0.012)))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.001, 0.05)
    return s * gain

def wood(m, gain=1.0):  # деревянный кубик
    t = tt(0.18); f = midi(m)
    s = np.sin(2 * np.pi * f * t) * env_ad(t, 0, 0.035) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * env_ad(t, 0, 0.015)
    n = bp_fft(rng.standard_normal(len(t)), 1500, 6000) * env_ad(t, 0, 0.006) * 0.6
    return (s + n) * gain

def thump(gain=1.0):
    t = tt(0.3); f = 55 + 70 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.001, 0.12) * gain

def boing(gain=1.0):  # мягкое «надувание»
    t = tt(0.55); f = 220 + 260 * (1 - np.exp(-t / 0.12)) + 25 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    s = s + 0.3 * np.sin(2 * 2 * np.pi * np.cumsum(f) / SR)
    return s * env_ad(t, 0.03, 0.22) * gain

def whoosh(dur, f0, f1, gain=1.0, shape='swell'):
    t = tt(dur); n = rng.standard_normal(len(t))
    s = sweep_filter(n, f0, f1, bw=0.9)
    u = t / dur
    e = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.5 if shape == 'swell' else (u ** 2.2) * np.clip((1 - u) / 0.04, 0, 1)
    return s * e * gain

def riser(dur, gain=1.0):
    t = tt(dur); u = t / dur
    n = sweep_filter(rng.standard_normal(len(t)), 600, 9000, bw=1.1) * u ** 2
    f = midi(nm('C4')) * 2 ** (2 * u); tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * u ** 2
    return (n + tone) * gain

# ---------------- аранжировка ----------------
BEAT = 0.5; T0 = 0.5  # первая сильная доля
CHORDS = [  # (бас, аккорд)
    ('C2', ['C4', 'E4', 'G4']),
    ('A1', ['A3', 'C4', 'E4']),
    ('F1', ['F3', 'A3', 'C4']),
    ('G1', ['G3', 'B3', 'D4']),
]
FINAL_T = 8.5

# 0.00–0.45: вступление — звезда вылетает из глубины
add(whoosh(0.5, 300, 6000, shape='rise'), 0.0, gain=0.35, rev=0.2)
add(riser(0.45), 0.0, gain=0.25)
add(glock(nm('G6'), dur=0.8), 0.02, gain=0.18, pan=-0.2, rev=0.5)

# барабаны: 4 такта
for bar in range(4):
    for b in range(4):
        t = T0 + bar * 2.0 + b * BEAT
        if bar == 3 and b == 3: continue          # 8.0 — место для «посадки» звезды
        add(kick(), t, gain=0.6)
        if b in (1, 3): add(clap(), t, gain=0.38, pan=0.05, rev=0.25)
        add(hat(), t + BEAT / 2, gain=0.16, pan=0.35)
        if bar >= 1: add(hat(), t + BEAT / 4 * 3, gain=0.07, pan=0.4)
# сбивка перед столкновением 6.5
for k, t in enumerate(np.arange(6.25, 6.5, 0.0625)): add(clap(), t, gain=0.12 + 0.05 * k, pan=-0.1)

# бас — восьмые, корень/октава
for bar, (root, _) in enumerate(CHORDS):
    m = nm(root)
    for e in range(8):
        t = T0 + bar * 2.0 + e * BEAT / 2
        if bar == 3 and e >= 6: continue
        add(bass_note(m + (12 if e % 2 else 0), 0.2), t, gain=0.3)
# аккордовые щипки на слабые доли, пэд фоном
for bar, (_, ch) in enumerate(CHORDS):
    ms = [nm(x) for x in ch]
    for b in range(4):
        if bar == 3 and b == 3: continue
        add(pluck_chord([m + 12 for m in ms]), T0 + bar * 2.0 + b * BEAT + BEAT / 2, gain=0.28, pan=-0.3, rev=0.3)
    add(pad(ms, 2.0), T0 + bar * 2.0, gain=0.14, rev=0.4)

# мелодия (глокеншпиль) во 2–3 тактах — поверх «ВАШИХ ДЕТЕЙ» и «В НАШ УЮТНЫЙ»
mel = [('E5', 0.0), ('G5', 0.5), ('A5', 1.0), ('G5', 1.25), ('E5', 1.5),
       ('A5', 2.0 + 0.0), ('C6', 2.0 + 0.5), ('A5', 2.0 + 1.0), ('F5', 2.0 + 1.5)]
for n_, off in mel: add(glock(nm(n_)), 2.5 + off, gain=0.13, pan=0.25, rev=0.45)

# --- SFX по событиям картинки ---
# «ПРИГЛАШАЕМ»: 10 попов — восходящая гамма
scale = ['C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6']
for i, n_ in enumerate(scale): add(pop(nm(n_)), 0.45 + i * 0.07, gain=0.32, pan=-0.6 + i * 0.13, rev=0.25)
# пролёты камеры: разные по окраске свисты
add(whoosh(0.45, 500, 3500), 2.13, gain=0.30, rev=0.15)
add(whoosh(0.45, 700, 4500), 4.13, gain=0.28, rev=0.15)
add(whoosh(0.55, 400, 2500), 7.30, gain=0.30, rev=0.15)
# «ВАШИХ ДЕТЕЙ»: кубики падают
penta = ['C4', 'D4', 'E4', 'G4', 'A4', 'G4', 'E4', 'D4', 'C4', 'G3']
for i, n_ in enumerate(penta): add(wood(nm(n_) + 12), 2.5 + i * 0.034, gain=0.3, pan=-0.5 + i * 0.1, rev=0.15)
add(thump(), 2.5, gain=0.5); add(thump(), 2.67, gain=0.35)
# «В НАШ»: попы, «УЮТНЫЙ»: мягкий буинг
for i, n_ in enumerate(['E5', 'G5', 'A5', 'C6']): add(pop(nm(n_)), 4.45 + i * 0.05, gain=0.22, pan=-0.3 + i * 0.2, rev=0.3)
add(boing(), 4.58, gain=0.3, rev=0.3)
# крыша: звезда рисует вверх — восходящее арпеджио, вниз — нисходящее
up = ['F5', 'A5', 'C6', 'F6', 'A6']; dn = ['G6', 'E6', 'C6', 'A5', 'F5']
for i, n_ in enumerate(up): add(glock(nm(n_), dur=0.7), 4.78 + i * 0.06, gain=0.12, pan=-0.5 + i * 0.12, rev=0.5)
for i, n_ in enumerate(dn): add(glock(nm(n_), dur=0.7), 5.08 + i * 0.06, gain=0.11, pan=0.1 + i * 0.1, rev=0.5)
add(pop(nm('E6')), 5.42, gain=0.3, rev=0.3)         # сердечко
# «ДЕТСКИЙ ЦЕНТР»: слова влетают и сталкиваются
add(whoosh(0.32, 300, 5000, shape='rise'), 6.19, gain=0.28, pan=-0.4)
add(whoosh(0.32, 350, 5500, shape='rise'), 6.19, gain=0.28, pan=0.4)
add(thump(), 6.5, gain=0.7); add(crash(0.5), 6.5, gain=0.35, rev=0.3)
# дуга звезды к логотипу: подъём + искры
add(riser(0.75), 7.27, gain=0.22)
for i, n_ in enumerate(['C6', 'E6', 'G6', 'C7', 'E7']): add(glock(nm(n_), dur=0.6), 7.52 + i * 0.1, gain=0.07, pan=-0.6 + i * 0.12, rev=0.5)
# посадка звезды 8.02: колокольчик-аккорд
for n_ in ['C6', 'E6', 'G6', 'C7']: add(glock(nm(n_), dur=2.0), 8.02, gain=0.14, rev=0.6)
add(kick(0.7), 8.02, gain=0.5)
# буквы Uniqkids — маримба вверх
for i, n_ in enumerate(['C5', 'E5', 'G5', 'C6', 'E5', 'G5', 'C6', 'E6']): add(marimba(nm(n_)), 8.06 + i * 0.05, gain=0.22, pan=-0.5 + i * 0.14, rev=0.3)
# финальный аккорд 8.5
add(kick(big=True), FINAL_T, gain=0.9)
add(crash(), FINAL_T, gain=0.32, rev=0.3)
add(bass_note(nm('C2'), 1.4), FINAL_T, gain=0.45)
add(pad([nm('C4'), nm('E4'), nm('G4'), nm('C5')], 1.5), FINAL_T, gain=0.2, rev=0.5)
for n_ in ['C5', 'E5', 'G5', 'C6']: add(marimba(nm(n_), dur=1.4), FINAL_T, gain=0.14, rev=0.4)
add(glock(nm('G6'), dur=1.4), FINAL_T + 0.25, gain=0.08, rev=0.6)
add(glock(nm('C7'), dur=1.2), FINAL_T + 0.5, gain=0.06, rev=0.6)

# ---------------- реверб и мастер ----------------
def make_ir(dur=1.1, seed=1):
    r = np.random.default_rng(seed); t = tt(dur)
    ir = r.standard_normal(len(t)) * np.exp(-t / 0.32); ir[:int(0.012 * SR)] = 0
    return lp_fft(ir, 6000) * 0.12
def conv(x, h):
    n = len(x) + len(h); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
L = mixL + conv(revL, make_ir(seed=1)); R = mixR + conv(revR, make_ir(seed=2))
# мягкая шина: лёгкая компрессия через tanh, финальное затухание 9.55–9.98
st = np.stack([L, R])
st = hp_fft(st[0], 28), hp_fft(st[1], 28)
st = np.stack(st)
peak = np.max(np.abs(st)); st = st / peak * 1.25
st = np.tanh(st) / np.tanh(1.25)
tt_all = np.arange(N) / SR
fade = np.clip((9.98 - tt_all) / 0.43, 0, 1) ** 1.5
fade *= np.clip(tt_all / 0.004, 0, 1)
st *= fade
st *= 10 ** (-1.0 / 20) / np.max(np.abs(st))   # пик −1 dBFS

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'music.wav')
pcm = (np.clip(st.T, -1, 1) * (2 ** 23 - 1)).astype(np.int32)
b = bytearray()
for v in pcm.reshape(-1): b += int(v).to_bytes(4, 'little', signed=True)[:3]
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(bytes(b))
print('written', out, 'peak dBFS', 20 * np.log10(np.max(np.abs(st))), 'rms dBFS', 20 * np.log10(np.sqrt(np.mean(st ** 2))))
