#!/usr/bin/env python3
"""Финал: картинка + титры + голос (−14 LUFS, как в соцсетях) + тихая музыка → «Готовые видео».
python3 compose.py --job имя [--base base.mp4] [--titles titles] [--music файл] [--music-vol 0.12] [--name имя_файла]
  имя готового файла по умолчанию — как у исходника, .mp4 (при правках перезаписывается).
→ Готовые видео/<имя>.mp4 и лист проверки check_final.jpg (кадр из каждого плана с титрами)"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--base', default='base.mp4')
    ap.add_argument('--titles', default='titles')
    ap.add_argument('--music', default=None)
    ap.add_argument('--music-vol', type=float, default=0.12, help='громкость музыки под голосом (0.08–0.2)')
    ap.add_argument('--name', default=None)
    ap.add_argument('--sfx', default=None, help='звуки (вуш, поп) из sfx_synth.py: wav на шкале ролика')
    ap.add_argument('--sfx-vol', type=float, default=1.0)
    a = ap.parse_args()
    J = mz.job(a.job)
    base = os.path.join(J, a.base)
    info = mz.probe(base)
    dur = info['duration']
    SH = mz.load(os.path.join(J, 'shots.json'), {}) or {}
    fps = SH.get('fps') or mz.nice_fps(info['fps'])
    src = mz.load(os.path.join(J, 'source.json'), {}) or {}
    name = a.name or os.path.splitext(os.path.basename(src.get('path', a.job)))[0]
    out = os.path.join(mz.folder('out'), name + '.mp4')
    args = ['-i', base]
    tl = os.path.join(J, a.titles, 'list.ffconcat')
    vf = '[0:v]format=yuv420p[v]'
    if os.path.exists(tl):
        args += ['-f', 'concat', '-safe', '0', '-i', tl]
        vf = '[1:v]fps=%s,format=rgba[tt];[0:v][tt]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]' % fps
    n_in = len([x for x in args if x == '-i'])
    af = '[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:%.3f[vo]' % dur
    music = a.music or (mz.brand().get('music') if mz.brand().get('music') and os.path.exists(mz.brand().get('music')) else None)
    if music:
        args += ['-stream_loop', '-1', '-i', music]
        af += (';[%d:a]loudnorm=I=-24:TP=-3,volume=%.3f,atrim=0:%.3f,afade=t=in:d=0.4,afade=t=out:st=%.3f:d=1.2[mu];'
               '[vo][mu]amix=inputs=2:normalize=0:duration=first[ao]') % (n_in, a.music_vol * 3, dur, max(0, dur - 1.2))
    else:
        af += ';[vo]anull[ao]'
    if a.sfx and os.path.exists(a.sfx):                          # звуки поверх голоса и музыки
        args += ['-i', a.sfx]
        k = len([x for x in args if x == '-i']) - 1
        af = af[:af.rindex('[ao]')] + '[a0];[%d:a]aresample=48000,volume=%.3f,apad,atrim=0:%.3f[sx];[a0][sx]amix=inputs=2:normalize=0:duration=first[ao]' % (k, a.sfx_vol, dur)
    mz.run(args + ['-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[ao]', '-t', '%.3f' % dur, '-r', fps,
                   '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                   '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                   '-movflags', '+faststart', out])
    sheet(out, SH.get('shots', []), os.path.join(J, 'check_final.jpg'), dur)
    mz.say('✓ Готово: %s (%.1f с, %d×%d)' % (out, dur, mz.W, mz.H))
    mz.say('  Лист проверки: ' + os.path.join(J, 'check_final.jpg'))


def _font(sz=16):
    from PIL import ImageFont
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', 'C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sheet(video, shots, path, dur):
    TW, TH = (270, 480) if mz.H > mz.W else (480, 270)
    from PIL import Image, ImageDraw
    ts = [(s['t0'] + s['t1']) / 2 for s in shots if s['t1'] - s['t0'] > 0.25] or [dur * i / 12 for i in range(12)]
    tiles = []
    for t in ts:
        r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % t, '-i', video, '-frames:v', '1', '-vf', 'scale=%d:%d' % (TW, TH),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        if len(r.stdout) >= TW * TH * 3:
            im = Image.frombytes('RGB', (TW, TH), r.stdout[:TW * TH * 3])
            d = ImageDraw.Draw(im)
            k = TW / mz.W
            d.line([0, mz.SAFE['top'] * k, TW, mz.SAFE['top'] * k], fill=(255, 0, 0))
            d.line([0, mz.SAFE['bottom'] * k, TW, mz.SAFE['bottom'] * k], fill=(255, 0, 0))
            d.text((4, TH - 22), '%.1fс' % t, fill=(255, 255, 0), font=_font())
            tiles.append(im)
    if not tiles:
        return
    cols = min(8, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * TW, rows * TH), 'black')
    for i, im in enumerate(tiles):
        sh.paste(im, ((i % cols) * TW, (i // cols) * TH))
    sh.save(path, quality=82)


if __name__ == '__main__':
    main()
