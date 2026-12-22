"""Static plain white subtitles (ASS): python subs_ass.py words_cut.json out.ass fontdir"""
import json, sys
W = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]
MAXC, MAXW, GAP = 22, 3, 0.35
groups, cur = [], []
for w in W:
    t = w['w'].strip().strip('.,!?…;:«»"')
    if not t:
        continue
    w = dict(w, w=t)
    if cur and (w['s'] - cur[-1]['e'] > GAP or w.get('piece') != cur[-1].get('piece') or len(cur) >= MAXW
                or len(' '.join(x['w'] for x in cur + [w])) > MAXC):
        groups.append(cur); cur = []
    cur.append(w)
if cur:
    groups.append(cur)
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return '%d:%02d:%05.2f' % (h, m, s)
lines = []
for i, g in enumerate(groups):
    a = g[0]['s'] - 0.05
    nxt = groups[i + 1][0]['s'] - 0.05 if i + 1 < len(groups) else None
    b = g[-1]['e'] + 0.35
    if nxt is not None and (nxt - g[-1]['e'] < 0.6 or b > nxt):
        b = nxt
    lines.append('Dialogue: 0,%s,%s,Sub,,0,0,0,,%s' % (ts(a), ts(b), ' '.join(x['w'] for x in g)))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat SemiBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,100,100,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, 'w', encoding='utf-8').write(hdr + '\n'.join(lines) + '\n')
print(len(lines), 'lines'); print('\n'.join(lines[:12]))
