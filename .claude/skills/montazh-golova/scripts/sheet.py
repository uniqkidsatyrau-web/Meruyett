#!/usr/bin/env python3
"""Листы кадров: чтобы Claude «посмотрел» исходники и подобрал перебивки по смыслу.
python3 sheet.py --job имя <папка или файлы …> [--step 2]
→ .montazh/jobs/<имя>/sheets/лист_01.jpg … (по 5 клипов на лист, кадр каждые step с, подписи «K07 4.0с»)
  и clips.json: K01 → путь, длина, размер. В планах перебивок клип называем по этому коду."""
import argparse, glob, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()
from PIL import Image, ImageDraw, ImageFont

VIDEO = ('.mp4', '.mov', '.m4v', '.mkv', '.webm', '.avi', '.mts')
IMAGE = ('.jpg', '.jpeg', '.png', '.webp', '.heic')


def font(sz):
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc', 'C:/Windows/Fonts/arial.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def grab(path, step, tw=160):
    """Кадры клипа каждые step секунд одним проходом ffmpeg."""
    info = mz.probe(path)
    if not info['w']:
        return info, []
    th = int(round(info['h'] * tw / info['w'] / 2)) * 2
    d = info['duration'] or step
    n = max(1, min(12, int(d / step) + 1))
    out = []
    for i in range(n):
        t = max(0.0, min(d - 0.1, i * d / n))
        r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', '%.2f' % max(0, t), '-i', path, '-frames:v', '1',
                            '-vf', 'scale=%d:%d' % (tw, th), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        if len(r.stdout) >= tw * th * 3:
            out.append((t, Image.frombytes('RGB', (tw, th), r.stdout[:tw * th * 3])))
    return info, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--step', type=float, default=2.0)
    ap.add_argument('--prefix', default='K')
    a = ap.parse_args()
    J = mz.job(a.job)
    files = []
    for p in a.paths:
        if os.path.isdir(p):
            files += sorted(f for f in glob.glob(os.path.join(p, '**', '*'), recursive=True) if f.lower().endswith(VIDEO + IMAGE))
        elif os.path.exists(p):
            files.append(p)
    files = [os.path.abspath(f) for f in files if not os.path.basename(f).startswith('.')]
    if not files:
        sys.exit('⚠ Не нашёл видео в ' + ', '.join(a.paths))
    clips = mz.load(os.path.join(J, 'clips.json'), {}) or {}
    known = {v['path']: k for k, v in clips.items()}
    sd = os.path.join(J, 'sheets')
    os.makedirs(sd, exist_ok=True)
    rows = []
    for f in files:
        cid = known.get(f) or '%s%02d' % (a.prefix, len([k for k in clips if k.startswith(a.prefix)]) + 1)
        if f.lower().endswith(IMAGE):
            im = Image.open(f).convert('RGB')
            im.thumbnail((160, 284))
            clips[cid] = dict(path=f, duration=0, w=im.width, h=im.height, image=True)
            rows.append((cid, os.path.basename(f), [(0, im)]))
            continue
        info, fr = grab(f, a.step)
        clips[cid] = dict(path=f, duration=round(info['duration'], 2), w=info['w'], h=info['h'])
        rows.append((cid, os.path.basename(f), fr))
        mz.say('  %s  %5.1f с  %dx%d  %s' % (cid, info['duration'], info['w'], info['h'], os.path.basename(f)))
    mz.save(os.path.join(J, 'clips.json'), clips)
    F, Fs = font(18), font(14)
    per = 5
    sheets = []
    for s in range(0, len(rows), per):
        part = rows[s:s + per]
        rh = max((max((im.height for _, im in fr), default=100) for _, _, fr in part), default=100) + 30
        width = 160 * 12 + 10
        img = Image.new('RGB', (width, rh * len(part)), 'white')
        d = ImageDraw.Draw(img)
        for r, (cid, nm, fr) in enumerate(part):
            y = r * rh
            d.text((6, y + 4), '%s  %s' % (cid, nm[:60]), fill='black', font=F)
            for c, (t, im) in enumerate(fr):
                img.paste(im, (c * 160, y + 28))
                d.rectangle([c * 160, y + 28, c * 160 + 52, y + 46], fill='black')
                d.text((c * 160 + 3, y + 30), '%.1fс' % t, fill='white', font=Fs)
        p = os.path.join(sd, 'лист_%02d.jpg' % (s // per + 1))
        img.save(p, quality=82)
        sheets.append(p)
    mz.say('✓ Клипов: %d, листов: %d → %s' % (len(rows), len(sheets), sd))
    for p in sheets:
        mz.say('  ' + p)


if __name__ == '__main__':
    main()
