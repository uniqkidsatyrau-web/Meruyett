#!/usr/bin/env python3
"""Фирменный стиль с сайта или приложения (веб-версии): цвета кнопок и заголовков, шрифты, скриншоты экранов.
python3 brand_site.py https://site.ru [--pages /about /price] [--mobile]
→ .montazh/brand_site/ : скрин(ы) страниц, лист цветов colors.png и suggest.json (предложение для brand.json).
Claude смотрит скрины и лист, выбирает акцентный цвет и шрифты и записывает .montazh/brand.json."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()

JS = r'''() => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 20 && r.height > 12 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.1; };
  const rgb = c => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(x => parseFloat(x));
    if (p.length > 3 && p[3] < 0.5) return null; return '#' + p.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join(''); };
  const bg = {}, fg = {}, fonts = {};
  for (const e of document.querySelectorAll('a,button,[class*=btn],[class*=button],[role=button],h1,h2,h3,span,div,p,section,header,footer')) {
    if (!vis(e)) continue; const s = getComputedStyle(e); const r = e.getBoundingClientRect(); const area = Math.min(r.width * r.height, 200000);
    const b = rgb(s.backgroundColor); if (b) bg[b] = (bg[b] || 0) + area * (/(A|BUTTON)/.test(e.tagName) || /btn|button/i.test(e.className) ? 6 : 1);
    if (e.childElementCount === 0 && e.textContent.trim().length > 1) { const f = rgb(s.color); if (f) fg[f] = (fg[f] || 0) + e.textContent.trim().length *
      (/H1|H2|H3/.test(e.tagName) ? 4 : 1); const ff = s.fontFamily.split(',')[0].replace(/["']/g, '').trim();
      fonts[ff] = (fonts[ff] || 0) + e.textContent.trim().length * (/H1|H2/.test(e.tagName) ? 6 : 1); }
  }
  const h = document.querySelector('h1,h2'); const body = getComputedStyle(document.body);
  return { bg, fg, fonts, heading_font: h ? getComputedStyle(h).fontFamily : '', heading_weight: h ? getComputedStyle(h).fontWeight : '',
           body_font: body.fontFamily, body_bg: rgb(body.backgroundColor), title: document.title };
}'''


def sat(hx):
    r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx, mx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--pages', nargs='*', default=[])
    ap.add_argument('--mobile', action='store_true', help='снимать как телефон (430×932) — для экранов приложения')
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageDraw
    out = os.path.join(mz.home(), 'brand_site')
    os.makedirs(out, exist_ok=True)
    br = mz.env().get('browser', 'chromium')
    urls = [a.url] + [a.url.rstrip('/') + p for p in a.pages]
    agg = dict(bg={}, fg={}, fonts={})
    info = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel=None if br == 'chromium' else br)
        vp = {'width': 430, 'height': 932} if a.mobile else {'width': 1280, 'height': 900}
        pg = b.new_page(viewport=vp, device_scale_factor=2 if a.mobile else 1)
        for i, u in enumerate(urls):
            try:
                pg.goto(u, wait_until='networkidle', timeout=45000)
            except Exception:
                pg.goto(u, timeout=45000)
            pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(out, 'страница_%02d.png' % (i + 1)), full_page=not a.mobile)
            if a.mobile:
                h = pg.evaluate('document.body.scrollHeight')
                for k in range(1, min(6, int(h / vp['height']) + 1)):
                    pg.evaluate('window.scrollTo(0, %d)' % (k * vp['height']))
                    pg.wait_for_timeout(500)
                    pg.screenshot(path=os.path.join(out, 'экран_%02d_%02d.png' % (i + 1, k + 1)))
            r = pg.evaluate(JS)
            info = info or r
            for key in ('bg', 'fg', 'fonts'):
                for c, v in r[key].items():
                    agg[key][c] = agg[key].get(c, 0) + v
        b.close()
    bg = sorted(agg['bg'].items(), key=lambda x: -x[1])
    accent = [c for c, v in bg if sat(c)[0] > 0.35 and sat(c)[1] > 0.3][:5]
    neutrals = [c for c, v in bg if sat(c)[0] <= 0.35][:4]
    fonts = [f for f, v in sorted(agg['fonts'].items(), key=lambda x: -x[1]) if f][:5]
    sug = dict(accent_candidates=accent, neutrals=neutrals, text_colors=[c for c, v in sorted(agg['fg'].items(), key=lambda x: -x[1])][:4],
               fonts=fonts, heading_font=info.get('heading_font', ''), heading_weight=info.get('heading_weight', ''), body_font=info.get('body_font', ''),
               site=a.url, title=info.get('title', ''))
    mz.save(os.path.join(out, 'suggest.json'), sug)
    cols = (accent + neutrals)[:9]
    im = Image.new('RGB', (130 * max(1, len(cols)), 150), 'white')
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        d.rectangle([i * 130 + 5, 5, i * 130 + 125, 115], fill=c)
        d.text((i * 130 + 10, 122), c, fill='black')
    im.save(os.path.join(out, 'colors.png'))
    mz.say('✓ Сайт снят: ' + out)
    mz.say('  акцентные цвета: ' + ', '.join(accent) + '   нейтральные: ' + ', '.join(neutrals))
    mz.say('  шрифты: ' + ', '.join(fonts) + '   заголовки: ' + sug['heading_font'])
    mz.say('  Посмотри страница_01.png и colors.png, выбери и запиши в .montazh/brand.json')


if __name__ == '__main__':
    main()
