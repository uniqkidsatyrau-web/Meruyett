#!/usr/bin/env python3
"""Озвучка через ElevenLabs (API-ключ в .montazh/.env → ELEVENLABS_API_KEY).
  python3 tts.py check                       — ключ работает? сколько символов осталось? какие голоса есть
  python3 tts.py say --job имя --text script.txt --voice ГОЛОС [--model auto] [--speed 1.0] [--name voice]
       → .montazh/jobs/имя/<name>_raw.mp3 и <name>_words.json (каждое слово со временем — для титров и монтажа)
  ГОЛОС — id или имя голоса из check (свой клон голоса или голос из библиотеки ElevenLabs).
Текст: как его увидят в титрах. Числа озвучиваются словами автоматически («4 980» → «четыре тысячи девятьсот восемьдесят»).
Свой вариант озвучки слова: {как в титрах|как произнести}, например {14-дневный|четырнадцатидневный}, {₸|тенге}.
Ударение: заглавная буква не помогает — пиши «+» перед ударной гласной в части «как произнести»: {замок|зам+ок}."""
import argparse, base64, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz
mz.boot()

API = 'https://api.elevenlabs.io/v1'


def key():
    k = os.environ.get('ELEVENLABS_API_KEY', '')
    p = os.path.join(mz.home(), '.env')
    if not k and os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            if line.strip().startswith('ELEVENLABS_API_KEY='):
                k = line.split('=', 1)[1].strip().strip('"\'')
    if not k:
        sys.exit('⚠ Нет ключа ElevenLabs. Открой файл %s и впиши после ELEVENLABS_API_KEY= свой ключ '
                 '(elevenlabs.io → Settings → API Keys), сохрани и скажи «готово».' % p)
    return k


def req(method, path, **kw):
    import requests
    r = requests.request(method, API + path, headers={'xi-api-key': key()}, timeout=180, **kw)
    if r.status_code == 401:
        sys.exit('⚠ ElevenLabs не принял ключ (401). Проверь, что ключ скопирован целиком и у него есть доступ к Text to Speech.')
    if r.status_code >= 400:
        sys.exit('⚠ ElevenLabs ответил %d: %s' % (r.status_code, r.text[:400]))
    return r


# ---------- числа словами ----------
U = ['', 'один', 'два', 'три', 'четыре', 'пять', 'шесть', 'семь', 'восемь', 'девять', 'десять', 'одиннадцать', 'двенадцать', 'тринадцать',
     'четырнадцать', 'пятнадцать', 'шестнадцать', 'семнадцать', 'восемнадцать', 'девятнадцать']
UF = ['', 'одна', 'две'] + U[3:]
T = ['', '', 'двадцать', 'тридцать', 'сорок', 'пятьдесят', 'шестьдесят', 'семьдесят', 'восемьдесят', 'девяносто']
HN = ['', 'сто', 'двести', 'триста', 'четыреста', 'пятьсот', 'шестьсот', 'семьсот', 'восемьсот', 'девятьсот']


def _tri(n, fem=False):
    w = [HN[n // 100]]
    r = n % 100
    if r < 20:
        w.append((UF if fem else U)[r])
    else:
        w += [T[r // 10], (UF if fem else U)[r % 10]]
    return [x for x in w if x]


def _form(n, f1, f2, f5):
    n = n % 100
    if 11 <= n <= 19:
        return f5
    return f1 if n % 10 == 1 else (f2 if 2 <= n % 10 <= 4 else f5)


def num_ru(n):
    if n == 0:
        return 'ноль'
    out = []
    for val, forms, fem in ((10 ** 9, ('миллиард', 'миллиарда', 'миллиардов'), False), (10 ** 6, ('миллион', 'миллиона', 'миллионов'), False),
                            (1000, ('тысяча', 'тысячи', 'тысяч'), True)):
        if n >= val:
            k = n // val
            out += _tri(k, fem) + [_form(k, *forms)]
            n %= val
    out += _tri(n)
    return ' '.join(out)


def spoken_tokens(text):
    """Текст → [(как в титрах, как произнести)] по словам"""
    toks = []
    for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}|(\S+)', text):
        if m.group(3) is None:
            toks.append((m.group(1).strip(), m.group(2).strip()))
            continue
        t = m.group(3)
        core = re.sub(r'^[«"(]+|[»")\.,!?;:…]+$', '', t)
        tail = t[len(t.rstrip('.,!?;:…»")')):]
        if re.fullmatch(r'\d{1,9}', core.replace(' ', '')):
            toks.append((t, num_ru(int(core)) + tail))
        elif core in ('₸', 'тг'):
            toks.append((t, 'тенге' + tail))
        elif core == '%':
            toks.append((t, 'процентов' + tail))
        else:
            m2 = re.fullmatch(r'(\d+)%', core)
            toks.append((t, (num_ru(int(m2.group(1))) + ' процентов' + tail) if m2 else t))
    # «4 980» в тексте — это два токена-числа подряд: склеиваем «4» + «980» в одно число
    out = []
    for d, s in toks:
        if out and re.fullmatch(r'\d{1,3}', re.sub(r'\D', '', out[-1][0]) or 'x') and re.fullmatch(r'\d{3}[.,!?]?', d) and out[-1][0].isdigit():
            n = int(out[-1][0] + re.sub(r'\D', '', d))
            out[-1] = (out[-1][0] + ' ' + d, num_ru(n) + d[len(d.rstrip('.,!?')):])
            continue
        out.append((d, s))
    return out


def pick_model(m):
    if m != 'auto':
        return m
    try:
        ms = req('GET', '/models').json()
        ids = {x['model_id']: x for x in ms if x.get('can_do_text_to_speech')}
        for cand in ('eleven_v3', 'eleven_multilingual_v2', 'eleven_turbo_v2_5', 'eleven_flash_v2_5'):
            if cand in ids:
                langs = [l.get('language_id') for l in ids[cand].get('languages', [])]
                if not langs or 'ru' in langs:
                    return cand
    except SystemExit:
        raise
    except Exception:
        pass
    return 'eleven_multilingual_v2'


def find_voice(v):
    vs = req('GET', '/voices').json().get('voices', [])
    for x in vs:
        if x['voice_id'] == v:
            return x
    low = v.lower()
    for x in vs:
        if x['name'].lower() == low:
            return x
    for x in vs:
        if low in x['name'].lower():
            return x
    sys.exit('⚠ Голос «%s» не найден. Есть: %s' % (v, ', '.join(x['name'] for x in vs)))


def check():
    u = req('GET', '/user/subscription').json()
    left = u.get('character_limit', 0) - u.get('character_count', 0)
    mz.say('✓ Ключ ElevenLabs работает. Тариф: %s, символов осталось: %d' % (u.get('tier', '?'), left))
    vs = req('GET', '/voices').json().get('voices', [])
    own = [x for x in vs if x.get('category') in ('cloned', 'professional', 'generated')]
    mz.say('  Свои голоса: ' + (', '.join('%s (%s)' % (x['name'], x['voice_id']) for x in own) or 'нет — можно сделать клон (Voices → Create Voice → Instant Voice Clone)'))
    mz.say('  Готовые голоса: ' + ', '.join(x['name'] for x in vs if x.get('category') == 'premade')[:600])


def say(a):
    J = mz.job(a.job)
    text = open(a.text, encoding='utf-8').read().strip() if os.path.exists(a.text) else a.text
    text = re.sub(r'\s+', ' ', text)
    toks = spoken_tokens(text)
    spoken = ' '.join(s for _, s in toks)
    v = find_voice(a.voice)
    model = pick_model(a.model)
    mz.say('• Озвучиваю голосом «%s», модель %s, %d символов …' % (v['name'], model, len(spoken)))
    body = dict(text=spoken, model_id=model, voice_settings=dict(stability=a.stability, similarity_boost=a.similarity, style=a.style,
                                                                  use_speaker_boost=True, speed=a.speed))
    if model != 'eleven_v3':
        body['language_code'] = 'ru'
    r = req('POST', '/text-to-speech/%s/with-timestamps?output_format=mp3_44100_192' % v['voice_id'], json=body)
    j = r.json()
    mp3 = os.path.join(J, a.name + '_raw.mp3')
    open(mp3, 'wb').write(base64.b64decode(j['audio_base64']))
    al = j.get('normalized_alignment') or j.get('alignment') or {}
    chars, st, en = al.get('characters', []), al.get('character_start_times_seconds', []), al.get('character_end_times_seconds', [])
    # символы → слова озвучки → слова титров
    sp_words, cur, cs = [], '', None
    for ch, s, e in zip(chars, st, en):
        if ch.isspace():
            if cur:
                sp_words.append((cur, cs, pe))
            cur, cs = '', None
            continue
        if not cur:
            cs = s
        cur += ch
        pe = e
    if cur:
        sp_words.append((cur, cs, pe))
    words, k = [], 0
    for disp, sp in toks:
        n = len(sp.split())
        grp = sp_words[k:k + n]
        k += n
        if not grp:
            continue
        words.append(dict(i=len(words), w=disp, s=round(grp[0][1], 3), e=round(grp[-1][2], 3)))
    if abs(len(sp_words) - sum(len(s.split()) for _, s in toks)) > 2:
        mz.say('  ⚠ Тайминги слов разошлись с текстом — уточню их распознаванием (transcribe.py), если нужно.')
    mz.save(os.path.join(J, a.name + '_words.json'), words)
    mz.save(os.path.join(J, 'tts.json'), dict(voice=v['name'], voice_id=v['voice_id'], model=model, text=text, spoken=spoken))
    mz.say('✓ Озвучка: %s (%.1f с, слов %d)' % (mp3, words[-1]['e'] if words else 0, len(words)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check', 'say', 'voices'])
    ap.add_argument('--job')
    ap.add_argument('--text')
    ap.add_argument('--voice')
    ap.add_argument('--model', default='auto')
    ap.add_argument('--speed', type=float, default=1.0)
    ap.add_argument('--stability', type=float, default=0.45)
    ap.add_argument('--similarity', type=float, default=0.85)
    ap.add_argument('--style', type=float, default=0.15)
    ap.add_argument('--name', default='voice')
    a = ap.parse_args()
    if a.cmd in ('check', 'voices'):
        check()
    else:
        if not (a.job and a.text and a.voice):
            sys.exit('нужно --job, --text, --voice')
        say(a)


if __name__ == '__main__':
    main()
