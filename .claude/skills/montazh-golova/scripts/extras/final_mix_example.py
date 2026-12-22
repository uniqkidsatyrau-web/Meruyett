"""Final mix: base + pastel b-roll + static ASS subs + cleaned voice + ducked music + sfx"""
import json, os, subprocess, sys
R = '/home/user/Meruyett/montazh'; J = R + '/.montazh/jobs/video'
out = sys.argv[1] if len(sys.argv) > 1 else R + '/Готовые видео/video_60s.mp4'
it = json.load(open(J + '/broll_anim.json'))
dur = json.load(open(J + '/pieces.json'))['total']
# sfx: soft whoosh on each insert
ev = [dict(t=round(x['t0'] + 0.08, 3), k='whoosh', d=0.5, a=0.9, pan=0.15) for x in it]
json.dump(ev, open(J + '/sfx.json', 'w'))
subprocess.run(['python3', '-I', '/home/user/Meruyett/.claude/skills/montazh-golova/scripts/sfx_synth.py', J + '/sfx.json', J + '/sfx.wav', '%.2f' % (dur + 0.2)], check=True, capture_output=True)
args = ['ffmpeg', '-v', 'error', '-y', '-i', J + '/base_head.mp4']
fc = []; prev = '0:v'
for k, x in enumerate(it):
    args += ['-i', x['file']]
    d = x['t1'] - x['t0']
    fc.append("[%d:v]format=yuva420p,fade=in:st=0:d=0.12:alpha=1,fade=out:st=%.3f:d=0.12:alpha=1,setpts=PTS-STARTPTS+%.3f/TB[b%d]" % (k + 1, d - 0.12, x['t0'], k))
    fc.append("[%s][b%d]overlay=enable='between(t,%.3f,%.3f)':eof_action=pass[v%d]" % (prev, k, x['t0'], x['t1'], k))
    prev = 'v%d' % k
n = len(it) + 1
fc.append("[%s]ass=%s:fontsdir=%s,format=yuv420p[v]" % (prev, J + '/subs.ass', R + '/.montazh/fonts/Montserrat'))
args += ['-i', J + '/voice.wav', '-stream_loop', '-1', '-i', R + '/Исходники/Музыка/fon.mp3', '-i', J + '/sfx.wav']
M = R + '/.montazh/models/sh.rnnn'
fc.append("[%d:a]aresample=48000,volume=6dB,alimiter=limit=0.94:attack=1:release=40:level=disabled,asplit=2[vo][vk]" % n)   # original voice: only gain, no denoise/EQ/compression
fc.append("[%d:a]atrim=0:%.3f,loudnorm=I=-24:TP=-3,volume=0.25,afade=t=in:d=0.6,afade=t=out:st=%.3f:d=1.5,aresample=48000[mu0]" % (n + 1, dur, max(0, dur - 1.5)))
fc.append("[mu0][vk]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[mu]")
fc.append("[%d:a]aresample=48000,volume=0.9[sx]" % (n + 2))
fc.append("[vo][mu][sx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95:attack=1:release=40:level=disabled[a]")
args += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', '%.3f' % dur, '-r', '30',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
r = subprocess.run(args, capture_output=True, text=True)
print(r.returncode, r.stderr[-1500:])
