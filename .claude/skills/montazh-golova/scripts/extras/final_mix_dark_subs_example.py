"""Final mix (Uniqkids): base + pastel b-roll + logo outro + static ASS subs + mic voice (level only) + soft music + whooshes"""
import json, subprocess, sys
R = '/home/user/Meruyett/montazh3'; J = R + '/.montazh/jobs/video'
SK = '/home/user/Meruyett/.claude/skills/montazh-golova/scripts'
out = [a for a in sys.argv[1:] if not a.startswith('--')][0] if [a for a in sys.argv[1:] if not a.startswith('--')] else R + '/Готовые видео/otbasy_3_ereje.mp4'
it = json.load(open(J + '/broll_anim.json'))
speech = json.load(open(J + '/pieces.json'))['total']
dur = max(x['t1'] for x in it)                       # outro runs past the last word
for a, b in zip(it, it[1:]):                         # no overlapping inserts
    a['t1'] = min(a['t1'], b['t0'])
ev = [dict(t=round(x['t0'] + 0.08, 3), k='whoosh', d=0.5, a=0.8, pan=0.15) for x in it]
json.dump(ev, open(J + '/sfx.json', 'w'))
subprocess.run(['python3', '-I', SK + '/sfx_synth.py', J + '/sfx.json', J + '/sfx.wav', '%.2f' % (dur + 0.2)], check=True, capture_output=True)
args = ['ffmpeg', '-v', 'error', '-y', '-i', J + '/base.mp4']
fc = ["[0:v]tpad=stop_mode=clone:stop_duration=%.3f[v0]" % (dur - speech + 0.5)]; prev = 'v0'
for k, x in enumerate(it):
    args += ['-i', x['file']]
    d = x['t1'] - x['t0']
    fo = '' if x is it[-1] else ',fade=out:st=%.3f:d=0.12:alpha=1' % (d - 0.12)
    fc.append("[%d:v]format=yuva420p,trim=0:%.3f,fade=in:st=0:d=0.12:alpha=1%s,setpts=PTS-STARTPTS+%.3f/TB[b%d]" % (k + 1, d, fo, x['t0'], k))
    fc.append("[%s][b%d]overlay=enable='between(t,%.3f,%.3f)':eof_action=pass[o%d]" % (prev, k, x['t0'], x['t1'], k))
    prev = 'o%d' % k
n = len(it) + 1
# subtitles over light (paper) B-roll -> dark ink colour; over the talking head stay white
def _ts(x):
    h, m, sec = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(sec)
_out = []
for ln in open(J + '/subs.ass', encoding='utf-8'):
    if ln.startswith('Dialogue:'):
        f = ln.split(',', 9); a, b = _ts(f[1]), _ts(f[2])
        ov = sum(max(0, min(b, x['t1']) - max(a, x['t0'])) for x in it)
        if ov > 0.5 * (b - a):
            f[9] = '{\\c&H5E3124&}' + f[9]; ln = ','.join(f)
    _out.append(ln)
open(J + '/subs_final.ass', 'w', encoding='utf-8').write(''.join(_out))
fc.append("[%s]ass=%s:fontsdir=%s,format=yuv420p[v]" % (prev, J + '/subs_final.ass', R + '/.montazh/fonts/Montserrat'))
args += ['-i', J + '/voice.wav', '-stream_loop', '-1', '-i', R + '/Исходники/Музыка/fon.mp3', '-i', J + '/sfx.wav']
# voice: lav-mic recording as is — only level (gentle leveller between the two speakers + gain + peak limiter); no denoise / EQ
fc.append("[%d:a]aresample=48000,volume=4dB,alimiter=limit=0.94:attack=2:release=60:level=disabled,apad=whole_dur=%.3f,asplit=2[vo][vk]" % (n, dur))
fc.append("[%d:a]atrim=0:%.3f,loudnorm=I=-24:TP=-3,volume=0.25,afade=t=in:d=0.6,afade=t=out:st=%.3f:d=2.0,aresample=48000[mu0]" % (n + 1, dur, max(0, dur - 2.0)))
fc.append("[mu0][vk]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[mu]")
NOMUSIC = '--no-music' in sys.argv
fc.append("[%d:a]aresample=48000,volume=0.8[sx]" % (n + 2))
fc.append(("[mu]anullsink;[vo][sx]amix=inputs=2" if NOMUSIC else "[vo][mu][sx]amix=inputs=3") + ":normalize=0:duration=first,alimiter=limit=0.95:attack=1:release=40:level=disabled[a]")
args += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', '%.3f' % dur, '-r', '30',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
r = subprocess.run(args, capture_output=True, text=True)
print(r.returncode, r.stderr[-1500:])
