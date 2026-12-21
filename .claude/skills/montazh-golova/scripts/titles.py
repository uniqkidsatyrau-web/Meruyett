#!/usr/bin/env python3
"""Титры как в уроке (рилс C0129 и «Эксперт 01–05 — новые титры», стиль креативов 21/22/24) — шаблон assets/titles_tpl.html:
- субтитры по 1–2 слова, звучащее слово на прыгающей плашке фирменного цвета (второстепенный шрифт, буквы плотнее);
- акцент-плашки на главных словах влетают по одной с наклоном и пружиной (главный шрифт); цифры — крупно, цена — со знаком ₸;
  пока на экране плашка, субтитров этих слов нет — плашка их заменяет;
- карточки программы (перечисление) с иконкой/эмодзи и чипами, которые появляются по словам;
- каждый элемент уходит до появления следующего; место — сверху (над головой) или снизу, где в этом кадре нет лица; блика нет.
accents.json в папке задания (пишет Claude, номера слов — из words_cut.json):
  {"plaques": [[3, 4], [22, 23], [47, 48]],                       ← главные слова и фразы: результат, срок, боль, название
   "price":   [[18, 21]],                                          ← цена: «всего за 4 980 тенге» → «всего» «за» «4 980 ₸»
   "cards": {"items": [{"at": 64, "title": "Утром зарядка", "sub": "от отёков, 10 минут", "emoji": "☀️"},
                       {"at": 79, "title": "Комплексы", "chips": [["на живот", 83], ["целлюлит", 87]], "emoji": "💪"}],
             "until": 88}}                                         ← перечисление карточками; до слова until
python3 titles.py --job имя [--words words_cut.json] [--video base.mp4] → titles/ (кадры с прозрачностью), titles.json"""
import argparse, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()
import fonts as FT
from render_html import render

S = mz.SAFE
TOP, BOT = S['top'] + 2, S['bottom'] - 10
NO_TAIL = set('а и в во на но за с со к ко у о об от по до из для при без под над'.split())
END = re.compile(r'[.!?…]$')
TENGE = ('тенге', 'тг', '₸')


def norm_tokens(WC):
    """«14» + «-дневный» → «14-дневный», «4980» → «4 980», без знаков препинания (как в Instagram)"""
    out = []
    for w in WC:
        t = w['w'].strip()
        if out and (t.startswith('-') or (t in ('%', 'процентов') and out[-1]['t'][-1:].isdigit())):
            out[-1]['t'] += ('%' if t in ('%', 'процентов') else t)
            out[-1]['e'] = w['e']
            out[-1]['ids'].append(w['i'])
            out[-1]['end'] = bool(END.search(t))
            continue
        out.append(dict(t=t, s=w['s'], e=w['e'], ids=[w['i']], end=bool(END.search(t))))
    for o in out:
        t = re.sub(r'^[«"„“(]+|[»"”),.;:!?…]+$', '', o['t'])
        o['t'] = re.sub(r'(?<=\d)(?=(\d{3})+(?!\d))', ' ', t) if re.fullmatch(r'\d{4,}', t) else t
    return [o for o in out if o['t']]


def measure(text, fd, size):
    from PIL import ImageFont
    f = ImageFont.truetype(FT.path(fd['family'], fd.get('weight', 400)), size)
    t = text.upper() if fd.get('upper') else text
    return f.getlength(t) * (1 + fd.get('tracking', 0))


def shade(h, k):
    h = h.lstrip('#')
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))


def tint(h, a):
    h = h.lstrip('#')
    return '#%02x%02x%02x' % tuple(int(255 - (255 - int(h[i:i + 2], 16)) * a) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--words', default='words_cut.json')
    ap.add_argument('--video', default='base.mp4')
    ap.add_argument('--zone', default='auto', choices=['auto', 'top', 'bottom'],
                    help='всегда сверху/снизу (крупный план, лицо на весь кадр: сверху — над глазами, на лбу/платке)')
    a = ap.parse_args()
    J = mz.job(a.job)
    B = mz.brand()
    WC = mz.load(os.path.join(J, a.words))
    SH = mz.load(os.path.join(J, 'shots.json'), {}) or {}
    AC = mz.load(os.path.join(J, 'accents.json'), {}) or {}
    video = os.path.join(J, a.video)
    total = SH.get('total') or mz.probe(video)['duration']
    shots = SH.get('shots', [])
    fm, fs = B['font_main'], B['font_second']
    WI = {w['i']: w for w in WC}
    toks = norm_tokens(WC)
    tok_of = {i: k for k, o in enumerate(toks) for i in o['ids']}

    # старый формат «accent»: [номера слов] → диапазоны подряд
    plaques = [list(r) for r in AC.get('plaques', [])]
    if AC.get('accent'):
        for i in sorted(set(AC['accent'])):
            if plaques and i == plaques[-1][1] + 1:
                plaques[-1][1] = i
            else:
                plaques.append([i, i])
    prices = AC.get('price', [])
    if prices and isinstance(prices[0], int):
        prices = [[min(prices), max(prices)]]

    # ---------- фон под текстом (светлый — тёмные субтитры на белой плашке, как на экране приложения в уроке) ----------
    import numpy as np
    GW, GH = mz.W // 4, mz.H // 4
    r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i', video, '-vf', 'fps=4,scale=%d:%d,format=gray' % (GW, GH), '-f', 'rawvideo', '-'],
                       capture_output=True)
    gray = np.frombuffer(r.stdout, np.uint8)
    gray = gray[:len(gray) // (GW * GH) * GW * GH].reshape(-1, GH, GW) if len(gray) else None

    def bright(t, y0, y1):
        if gray is None or not len(gray):
            return 80
        f = gray[min(len(gray) - 1, int(t * 4))]
        reg = f[max(0, int(y0 / 4)):max(1, int(y1 / 4)), (GW - 190) // 2:(GW + 190) // 2]
        return float(reg.mean()) if reg.size else 80

    def obstacles(t0, t1):
        ob = []
        for s_ in shots:
            if s_['t1'] > t0 and s_['t0'] < t1:
                ob += s_.get('heads', [])
                if s_.get('phone_box'):
                    ob.append(s_['phone_box'])
        return ob

    def overlap(box, ob):
        return sum(max(0, min(box[2], h[2]) - max(box[0], h[0])) * max(0, min(box[3], h[3]) - max(box[1], h[1])) for h in ob)

    zone_mem = {}

    def zone(t0, t1, height):
        """Сверху над головой или снизу — где свободно в этом кадре; сверху, если свободно и там и там; на одном плане — одно место"""
        if a.zone != 'auto':
            return a.zone
        shot = next((i for i, s_ in enumerate(shots) if s_['t0'] <= t0 < s_['t1']), -1)
        ob = obstacles(t0, t1)
        top = (S['left'], TOP - 8, S['right'], TOP + height + 10)
        bot = (S['left'], BOT - height - 10, S['right'], BOT + 8)
        ot, obt = overlap(top, ob), overlap(bot, ob)
        prev = zone_mem.get(shot)
        if prev and (ot if prev == 'top' else obt) == 0:
            return prev
        z = 'top' if ot == 0 else ('bottom' if obt == 0 else ('top' if ot <= obt else 'bottom'))
        if ot and obt:
            mz.say('  ⚠ %.1f с: лицо и сверху, и снизу — поставил %s; лучше взять другой момент кадра' % (t0, 'сверху' if z == 'top' else 'снизу'))
        zone_mem[shot] = z
        return z

    # ---------- плашки ----------
    taken = set()
    GRPS = []

    def group(rng):
        ks = sorted({tok_of[i] for i in range(int(rng[0]), int(rng[1]) + 1) if i in tok_of})
        items, skip = [], set()
        for n, k in enumerate(ks):
            if k in skip:
                continue
            o = toks[k]
            if re.fullmatch(r'[\d ]+%?', o['t']):
                tg = n + 1 < len(ks) and toks[ks[n + 1]]['t'].lower() in TENGE
                if tg:
                    skip.add(ks[n + 1])
                items.append(dict(k='n', s=o['t'], t=round(o['s'], 3), tg=tg))
            elif o['t'].lower() not in TENGE:
                items.append(dict(k='w', s=o['t'], t=round(o['s'], 3)))
        taken.update(ks)
        if not items:
            return
        # длинная фраза — две строки (строки плашек плотно), не больше трёх плашек в строке
        ln = lambda it: len(it['s']) + (2 if it.get('tg') else 0)
        rows = [items]
        if len(items) >= 2 and (sum(ln(i) for i in items) > 14 or len(items) > 3):
            cut = min(range(1, len(items)), key=lambda c: abs(sum(ln(i) for i in items[:c]) - sum(ln(i) for i in items[c:])))
            rows = [items[:cut], items[cut:]]

        def w_of(it):
            return (measure(it['s'], fm, 150) + 52 + (70 if it.get('tg') else 0)) if it['k'] == 'n' else measure(it['s'], fm, 66) + 56
        rw = max(sum(w_of(i) for i in row) + 14 * (len(row) - 1) for row in rows)
        sc = round(min(1.0, 940 / rw), 3)
        h = sum((160 if any(i['k'] == 'n' for i in row) else 96) for row in rows) * sc + 8 * (len(rows) - 1)
        last = toks[ks[-1]]
        t0 = items[0]['t'] - 0.12
        end = total if last['e'] > total - 2.5 else last['e'] + 0.7
        GRPS.append(dict(rows=rows, end=round(end, 3), sc=sc, zone=zone(t0, end, h)))

    for rg in prices:
        group(rg)
    for rg in plaques:
        group(rg)
    # плашка держится на экране не меньше HOLD с: при быстрой речи следующий субтитр иначе сбивает её через долю секунды.
    # Слова, сказанные за это время, субтитрами не показываем — плашка их «накрывает».
    HOLD = 1.3
    for g in GRPS:
        first = min(i['t'] for row in g['rows'] for i in row)
        hold = min(total, first + HOLD)
        covered = [k for k, o in enumerate(toks) if k not in taken and first < o['s'] < hold - 0.25]
        taken.update(covered)
        if covered:
            hold = max(hold, toks[covered[-1]]['e'] + 0.2)
        g['end'] = round(max(g['end'], hold), 3)

    # ---------- карточки программы ----------
    PROG, PROG_OUT, PROG_ZONE = [], 0.0, 'top'
    cards = AC.get('cards') or {}
    if isinstance(cards, list):
        cards = dict(items=cards)
    if cards.get('items'):
        for c in cards['items']:
            at = WI.get(int(c.get('at', c.get('from', 0))), WC[0])['s']
            p = dict(b=c.get('title', ''), t=round(at, 3))
            if c.get('chips'):
                p['chips'] = [[ch[0], round(WI.get(int(ch[1]), WC[-1])['s'], 3)] for ch in c['chips']]
            else:
                p['s'] = c.get('sub', '')
            if c.get('icon'):
                ip = c['icon'] if os.path.isabs(c['icon']) else os.path.join(mz.project(), c['icon'])
                p['icon'] = 'file:///' + os.path.abspath(ip).replace('\\', '/').lstrip('/')
            elif c.get('emoji') and B.get('emoji', True):
                p['emoji'] = c['emoji']
            PROG.append(p)
        u = cards.get('until', cards.get('to'))
        PROG_OUT = (WI[int(u)]['e'] + 0.5) if u is not None and int(u) in WI else PROG[-1]['t'] + 2.0
        PROG_ZONE = zone(PROG[0]['t'] - 0.1, PROG_OUT, len(PROG) * 110 + 12 * (len(PROG) - 1))
        c0, c1 = PROG[0]['t'] - 0.1, PROG_OUT
        taken.update(k for k, o in enumerate(toks) if c0 <= o['s'] < c1)      # во время карточек субтитров нет — как в уроке

    # ---------- субтитры: остальные слова по 1–2 ----------
    SUBS = []
    rest = [k for k in range(len(toks)) if k not in taken]
    i = 0
    while i < len(rest):
        k = rest[i]
        c = [k]
        if i + 1 < len(rest) and rest[i + 1] == k + 1:
            a_, b_ = toks[k], toks[k + 1]
            ok = not a_['end'] and b_['s'] - a_['e'] < 0.35 and len(a_['t']) + len(b_['t']) + 1 <= (18 if a_['t'].lower() in NO_TAIL else 15)
            if ok and b_['t'].lower() in NO_TAIL and i + 2 < len(rest) and rest[i + 2] == k + 2 and not b_['end']:
                ok = False                                  # предлог — в начало следующей пары
            if ok:
                c.append(k + 1)
        ws = [toks[x] for x in c]
        nxt = toks[rest[i + len(c)]]['s'] if i + len(c) < len(rest) else None
        end = nxt - 0.05 if (nxt is not None and nxt - ws[-1]['e'] < 0.7) else min(total, ws[-1]['e'] + 0.45)
        width = sum(measure(w['t'], fs, 64) for w in ws) + 30 * (len(ws) - 1)
        two = len(ws) == 2 and width > 900                # не влезает — две строки с плотным интервалом, а не мельче
        h = 150 if two else 80
        z = zone(ws[0]['s'] - 0.06, end, h)
        y0 = TOP if z == 'top' else BOT - h
        SUBS.append(dict(w=[w['t'] for w in ws], t=[round(w['s'], 3) for w in ws], end=round(end, 3), zone=z, two=two,
                         light=bright((ws[0]['s'] + end) / 2, y0, y0 + h) > 170))
        i += len(c)

    mz.save(os.path.join(J, 'titles.json'), dict(subs=SUBS, grps=GRPS, prog=PROG, prog_out=PROG_OUT, prog_zone=PROG_ZONE))
    acc = B['colors']['accent']
    dk = shade(acc, 0.72)
    html = open(os.path.join(mz.ASSETS, 'titles_tpl.html'), encoding='utf-8').read()
    rep = {'/*FONTS*/': FT.css(B), '__ACC_HI__': shade(acc, 1.06), '__ACC_DK__': shade(acc, 0.9), '__ACC_TXT__': B['colors'].get('accent_text', '#ffffff'),
           '__ACC__': acc, '__INK__': B['colors'].get('dark', '#111111'), '__PALE__': tint(acc, 0.12),
           '__SHADOW__': 'rgba(%d,%d,%d,.45)' % tuple(int(dk[i:i + 2], 16) for i in (1, 3, 5)),
           '__TRS__': str(fs.get('tracking', -0.025)), '__TRM__': str(fm.get('tracking', -0.03)),
           '__WM__': str(fm.get('weight', 600)), '__CASE__': 'uppercase' if fm.get('upper') else 'none',
           '/*DATA*/': 'const SUBS = %s;\nconst GRPS = %s;\nconst PROG = %s;\nconst PROG_OUT = %.3f;\nconst PROG_ZONE = %s;' % (
               json.dumps(SUBS, ensure_ascii=False), json.dumps(GRPS, ensure_ascii=False), json.dumps(PROG, ensure_ascii=False), PROG_OUT, json.dumps(PROG_ZONE))}
    for k, v in rep.items():
        html = html.replace(k, v)
    if mz.W > mz.H:                                          # горизонталь 16:9
        html = (html.replace('width: 1080px; height: 1920px', 'width: %dpx; height: %dpx' % (mz.W, mz.H))
                .replace('left: 60px; width: 960px', 'left: %dpx; width: 960px' % ((mz.W - 960) // 2))
                .replace('const TOP = 272, BOT = 1240', 'const TOP = %d, BOT = %d' % (TOP, BOT))
                .replace('540 - ', '%d - ' % (mz.W // 2)))
    hp = os.path.join(J, 'titles.html')
    open(hp, 'w', encoding='utf-8').write(html)
    shutil.copy(os.path.join(mz.ASSETS, 'core.js'), os.path.join(J, 'core.js'))
    fps = SH.get('fps', 30)
    out = os.path.join(J, 'titles')
    render(hp, out, total, fps, alpha=True, size=(mz.W, mz.H), label='титры')
    mz.say('✓ Титры: субтитров %d, плашек %d, карточек %d → %s' % (len(SUBS), len(GRPS), len(PROG), os.path.join(out, 'list.ffconcat')))


if __name__ == '__main__':
    main()
