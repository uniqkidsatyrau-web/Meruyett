#!/usr/bin/env python3
"""Шрифты: свои файлы из «Исходники/Шрифты» или любой шрифт Google Fonts по названию (скачивается в .montazh/fonts).
Как модуль: path(family, weight) → файл .ttf/.otf; css(brand) → @font-face для страниц рендера.
Как скрипт: python3 fonts.py "Oswald" 600 — скачать и проверить; python3 fonts.py --list — что уже есть.
Для русского текста шрифт должен поддерживать кириллицу (проверяется)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz

OLD_UA = 'Wget/1.21'                                         # такому клиенту Google отдаёт обычный .ttf


def fonts_dir():
    d = os.path.join(mz.home(), 'fonts')
    os.makedirs(d, exist_ok=True)
    return d


def user_fonts():
    src = mz.folder('src')
    out = []
    for d in ('Шрифты', 'шрифты', 'ШРИФТЫ', 'Fonts', 'fonts'):
        out += glob.glob(os.path.join(src, d, '**', '*.[ot]tf'), recursive=True)
        out += glob.glob(os.path.join(src, d, '**', '*.[OT]TF'), recursive=True)
    return out


def norm(s):
    return re.sub(r'[^a-zа-я0-9]', '', s.lower())


def has_cyrillic(path):
    try:
        from PIL import ImageFont
        f = ImageFont.truetype(path, 40)
        miss = bytes(f.getmask('\uffff'))                      # «пустой» знак, которым шрифт рисует отсутствующие буквы
        return all(bytes(f.getmask(ch)) != miss for ch in 'ЖдЯ')
    except Exception:
        return True


def path(family, weight=400):
    """Файл шрифта: сначала свои (Исходники/Шрифты), потом скачанные, потом Google Fonts."""
    fam = norm(family)
    for f in user_fonts():
        if fam and fam in norm(os.path.basename(f)):
            return f
    d = os.path.join(fonts_dir(), re.sub(r'\W+', '_', family))
    want = os.path.join(d, '%s-%d.ttf' % (re.sub(r'\W+', '', family), int(weight)))
    if os.path.exists(want):
        return want
    import requests
    r = None
    for wt in [int(weight)] + [x for x in (700, 600, 500, 400, 800, 300, 900) if x != int(weight)]:   # нет такого веса — ближайший
        r = requests.get('https://fonts.googleapis.com/css2?family=%s:wght@%d' % (family.replace(' ', '+'), wt), headers={'User-Agent': OLD_UA}, timeout=30)
        if r.status_code == 200:
            break
    if r is None or r.status_code != 200:
        raise SystemExit('⚠ Шрифт «%s» не найден ни в «Исходники/Шрифты», ни в Google Fonts' % family)
    m = re.findall(r'url\((https://[^)]+\.ttf)\)', r.text) or re.findall(r'url\((https://[^)]+)\)', r.text)
    if not m:
        raise SystemExit('⚠ Google Fonts не отдал файл шрифта «%s»' % family)
    os.makedirs(d, exist_ok=True)
    b = requests.get(m[0], timeout=60).content
    if not (b[:4] in (b'\x00\x01\x00\x00', b'OTTO', b'true')):
        raise SystemExit('⚠ Google Fonts отдал не .ttf для «%s». Положи файл шрифта в «Исходники/Шрифты».' % family)
    open(want, 'wb').write(b)
    if not has_cyrillic(want):
        mz.say('⚠ В шрифте «%s» нет кириллицы — русские буквы будут другим шрифтом. Лучше выбрать другой.' % family)
    return want


def face_rule(name, f, weight):
    url = 'file:///' + os.path.abspath(f).replace('\\', '/').lstrip('/')
    fmt = 'opentype' if f.lower().endswith('.otf') else 'truetype'
    return "@font-face{font-family:'%s';src:url('%s') format('%s');font-weight:%d;font-display:block}" % (name, url, fmt, int(weight))


def css(b=None):
    """@font-face для главного (акцентного) и второстепенного шрифта: семейства 'MainF' и 'SecondF'."""
    b = b or mz.brand()
    out = []
    for key, name in (('font_main', 'MainF'), ('font_second', 'SecondF')):
        fd = b[key]
        base_w = int(fd.get('weight', 400))
        for wt in sorted({base_w, 400, 800}):               # обычный, фирменный и жирный — для плашек и цифр
            try:
                out.append(face_rule(name, path(fd['family'], wt), wt))
            except SystemExit:
                if wt == base_w:
                    raise
    return '\n'.join(out)


if __name__ == '__main__':
    mz.boot()
    if '--list' in sys.argv:
        for f in user_fonts():
            print('свой:', f)
        for f in glob.glob(os.path.join(fonts_dir(), '*', '*')):
            print('скачан:', f)
        sys.exit(0)
    fam = sys.argv[1]
    wt = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    p = path(fam, wt)
    print('✓', fam, wt, '→', p, '| кириллица:', 'да' if has_cyrillic(p) else 'НЕТ')
