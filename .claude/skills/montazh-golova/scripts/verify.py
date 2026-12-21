#!/usr/bin/env python3
"""Проверка нарезки: расшифровываем готовый голос заново и сравниваем со словами, которые должны остаться.
Так находим обрезанные на склейке слова и случайно выкинутые куски.
python3 verify.py --job имя → отчёт; при проблемах — подсказка, какой кусок расширить в keep.json (pre/post)."""
import argparse, difflib, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mz
mz.boot()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--job', required=True)
    ap.add_argument('--audio', default='voice.wav')
    ap.add_argument('--model', default='large-v3-turbo')
    ap.add_argument('--lang', default='ru')
    a = ap.parse_args()
    J = mz.job(a.job)
    exp = mz.load(os.path.join(J, 'words_cut.json'))
    P = mz.load(os.path.join(J, 'pieces.json'), {}).get('pieces', [])
    r = subprocess.run([sys.executable, os.path.join(HERE, 'transcribe.py'), os.path.join(J, a.audio), '--job', a.job, '--out', 'check_words.json',
                        '--model', a.model, '--lang', a.lang], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    got = mz.load(os.path.join(J, 'check_words.json'), [])
    A = [mz.word_clean(w['w']) for w in exp]
    B = [mz.word_clean(w['w']) for w in got]
    bounds = [p['t0'] for p in P[1:]]
    problems = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        t = exp[i1]['s'] if i1 < len(exp) else (exp[-1]['e'] if exp else 0)
        near = [k + 1 for k, b in enumerate(bounds) if abs(b - t) < 0.35 or (i2 > i1 and abs(b - exp[i2 - 1]['e']) < 0.35)]
        problems.append(dict(op=op, t=round(t, 2), want=' '.join(w['w'] for w in exp[i1:i2]), heard=' '.join(w['w'] for w in got[j1:j2]),
                             near_cut=near))
    serious = [p for p in problems if (p['near_cut'] and p['op'] in ('delete', 'replace')) or
               (p['op'] in ('insert', 'replace') and len(p['heard'].split()) - len(p['want'].split()) >= 2)]
    for p in problems:
        tag = '⚠ на склейке' if p in serious else '·'
        mz.say('%s %6.2f с: должно «%s» → слышно «%s»%s' % (tag, p['t'], p['want'], p['heard'],
                                                         ('  (склейка перед куском %s)' % p['near_cut']) if p['near_cut'] else ''))
    mz.save(os.path.join(J, 'verify.json'), dict(problems=problems, serious=serious))
    if not problems:
        mz.say('✓ Все слова на месте, обрезанных нет')
    elif not serious:
        mz.say('✓ Обрезанных слов на склейках нет (остальные расхождения — разночтения распознавания, проверь на слух при сомнении)')
    else:
        mz.say('⚠ Есть проблемы:')
        mz.say('  • «на склейке» + слово обрезано/исковеркано → добавь запас этому куску в keep.json ({"pre": 0.06} или {"post": 0.10});')
        mz.say('  • слышно лишние слова → в кусок попал дубль или оговорка: разбей диапазон в keep.json и выкинь лишнее;')
        mz.say('  потом снова cut.py и verify.py.')


if __name__ == '__main__':
    main()
