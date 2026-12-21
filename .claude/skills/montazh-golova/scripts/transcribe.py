#!/usr/bin/env python3
"""Расшифровка речи по словам (faster-whisper): у каждого слова время начала и конца.
python3 transcribe.py <видео или аудио> [--job имя] [--model large-v3-turbo] [--lang ru] [--prompt "термины"]
→ .montazh/jobs/<имя>/words.json, transcript.txt (фразы с номерами слов и паузами), audio48.wav"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()

# то, что Whisper «слышит» в тишине — выбрасываем
HALLU = ['субтитры', 'продолжение следует', 'подписывайтесь', 'спасибо за просмотр', 'dimatorzok', 'редактор субтитров', 'корректор']


def backend(model):
    """Mac на M-процессоре — mlx-whisper (в 3–5 раз быстрее), иначе — faster-whisper (CPU или видеокарта NVIDIA).
    → функция (аудио 16 кГц, язык, подсказка) → [(текст фразы, вероятность тишины, [(слово, начало, конец, уверенность)])]"""
    import platform
    if platform.system() == 'Darwin' and platform.machine() == 'arm64':
        try:
            import mlx_whisper
            repo = {'large-v3-turbo': 'mlx-community/whisper-large-v3-turbo', 'large-v3': 'mlx-community/whisper-large-v3-mlx',
                    'medium': 'mlx-community/whisper-medium-mlx', 'small': 'mlx-community/whisper-small-mlx'}.get(model, model)

            def rec(audio, lang, prompt):
                r = mlx_whisper.transcribe(audio, path_or_hf_repo=repo, language=lang, word_timestamps=True, condition_on_previous_text=False,
                                           initial_prompt=prompt, verbose=None)
                return [(sg.get('text', ''), sg.get('no_speech_prob', 0), [(w['word'], w['start'], w['end'], w.get('probability', 1))
                                                                            for w in sg.get('words', [])]) for sg in r.get('segments', [])]
            return rec
        except ImportError:
            pass
    from faster_whisper import WhisperModel
    m = None
    for dev, ct in (('cuda', 'float16'), ('cpu', 'int8')):
        try:
            m = WhisperModel(model, device=dev, compute_type=ct)
            break
        except Exception:
            continue
    if m is None:
        sys.exit('⚠ Модель распознавания не загрузилась')

    def rec(audio, lang, prompt):
        segs, _ = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False, condition_on_previous_text=False,
                               initial_prompt=prompt, beam_size=2)
        return [(sg.text, sg.no_speech_prob, [(w.word, w.start, w.end, w.probability) for w in (sg.words or [])]) for sg in segs]
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('--job')
    ap.add_argument('--model', default='large-v3-turbo')
    ap.add_argument('--lang', default='ru')
    ap.add_argument('--prompt', default=None)
    ap.add_argument('--out', default='words.json', help='имя файла слов (для проверки монтажа — другое)')
    a = ap.parse_args()
    src = os.path.abspath(a.src)
    name = a.job or os.path.splitext(os.path.basename(src))[0]
    J = mz.job(name)
    w16 = os.path.join(J, 'audio16.wav' if a.out == 'words.json' else 'check16.wav')
    mz.say('• Достаю звук …')
    mz.run(['-i', src, '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', w16])
    if a.out == 'words.json':
        mz.run(['-i', src, '-vn', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', os.path.join(J, 'audio48.wav')])
        mz.save(os.path.join(J, 'source.json'), mz.probe(src))
    mz.say('• Распознаю речь (модель %s; первый раз она скачивается, ~1,5 ГБ) …' % a.model)
    recognize = backend(a.model)
    # Распознаём короткими кусками по паузам (до ~12 с): в длинном окне Whisper «проглатывает» повторы и дубли,
    # а нам как раз важно увидеть каждый дубль.
    import numpy as np
    x = mz.read_audio(w16, 16000)
    db = mz.energy_db(x, 16000, 0.01)
    floor, loud = np.percentile(db, 10), np.percentile(db, 95)
    thr = floor + max(6.0, 0.22 * (loud - floor))
    speech = db > thr
    chunks, i, n = [], 0, len(db)
    while i < n:
        while i < n and not speech[i]:
            i += 1
        if i >= n:
            break
        st, last, quiet, cut_at = i, i, 0, None
        while i < n:
            if speech[i]:
                last, quiet = i, 0
            else:
                quiet += 1
                if quiet >= 45:                                # пауза 0,45 с — конец куска
                    break
                if quiet >= 18 and i - st > 800:               # кусок уже длинный — режем на паузе 0,18 с
                    break
            if i - st > 1400:                                  # совсем без пауз 14 с — режем как есть
                break
            i += 1
        chunks.append([st, last])
    # запас тишины вокруг куска — не больше половины паузы до соседа (иначе слово попадёт в два куска)
    padded = []
    for k, (st, last) in enumerate(chunks):
        g0 = st - chunks[k - 1][1] if k else 40
        g1 = chunks[k + 1][0] - last if k + 1 < len(chunks) else 50
        padded.append((max(0, st - min(20, g0 // 2)), min(n, last + min(25, g1 // 2))))
    chunks = padded
    words = []
    for k, (c0, c1) in enumerate(chunks):
        seg_audio = x[c0 * 160:c1 * 160]
        if len(seg_audio) < 1600:
            continue
        off = c0 * 0.01
        for text, nsp, ws in recognize(seg_audio, None if a.lang == 'auto' else a.lang, a.prompt):
            txt = mz.word_clean(text.replace(' ', '_')).replace('_', ' ').strip()
            if not txt or nsp > 0.85 or (any(h in txt for h in HALLU) and len(txt) < 60) or txt in ('спасибо', 'спасибо за внимание'):
                continue
            for t, ws_, we_, pr in ws:
                t = t.strip()
                if t and pr > 0.05 and we_ - ws_ > 0.015:          # слова нулевой длины Whisper выдумывает
                    words.append(dict(i=len(words), w=t, s=round(off + ws_, 3), e=round(off + we_, 3), p=round(pr, 2)))
        if k % 10 == 9:
            mz.say('  … %d%%' % int(100 * c1 / n))
    mz.save(os.path.join(J, a.out), words)
    if a.out == 'words.json':
        # короткие фразы: по точке/вопросу/восклицанию и по паузам больше 0,3 с — так видны дубли и оговорки
        phrases, cur = [], []
        for w in words:
            if cur and (w['s'] - words[cur[-1]]['e'] > 0.3):
                phrases.append((cur[0], cur[-1]))
                cur = []
            cur.append(w['i'])
            if w['w'][-1:] in '.?!…':
                phrases.append((cur[0], cur[-1]))
                cur = []
        if cur:
            phrases.append((cur[0], cur[-1]))
        lines = ['# Расшифровка: %s' % os.path.basename(src), '# Формат: [начало–конец] #первое–последнее слово: текст. «пауза» — тишина между фразами.', '']
        prev = None
        for i0, i1 in phrases:
            s, e = words[i0]['s'], words[i1]['e']
            if prev is not None and s - prev > 0.35:
                lines.append('   … пауза %.1f с' % (s - prev))
            low = [w['w'] for w in words[i0:i1 + 1]]
            lines.append('[%6.2f–%6.2f] #%d–%d: %s' % (s, e, i0, i1, ' '.join(low)))
            prev = e
        open(os.path.join(J, 'transcript.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    dur = words[-1]['e'] if words else 0
    mz.say('✓ Слов: %d, речь до %.1f с → %s' % (len(words), dur, os.path.join(J, a.out)))
    if a.out == 'words.json':
        mz.say('  Текст по фразам: ' + os.path.join(J, 'transcript.txt'))


if __name__ == '__main__':
    main()
