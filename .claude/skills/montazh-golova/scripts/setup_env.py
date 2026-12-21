#!/usr/bin/env python3
"""Подготовка окружения ИИ-монтажёра (один раз на папку проекта, общий для всех четырёх скиллов).
Создаёт .montazh/venv, ставит библиотеки, проверяет ffmpeg и браузер для рендера графики.
Запуск: python3 setup_env.py [--whisper]      (Windows: py -3 setup_env.py [--whisper])
  --whisper  — ещё и распознавание речи (нужно для «говорящей головы»).
Только стандартная библиотека: работает до установки всего остального."""
import json, os, platform, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mz  # noqa: E402

BASE = ['numpy', 'pillow', 'opencv-python-headless', 'requests', 'imageio-ffmpeg', 'playwright']
import platform as _pl
WHISPER = ['mlx-whisper'] if (_pl.system() == 'Darwin' and _pl.machine() == 'arm64') else ['faster-whisper']


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)


def main():
    need_whisper = '--whisper' in sys.argv
    if sys.version_info < (3, 9):
        sys.exit('⚠ Нужен Python 3.9 или новее. Сейчас %s. Поставь с python.org и запусти снова.' % platform.python_version())
    home = mz.home()
    venv = os.path.join(home, 'venv')
    py = mz.venv_python()
    if not os.path.exists(py):
        mz.say('• Создаю окружение .montazh/venv …')
        r = sh([sys.executable, '-m', 'venv', venv])
        if r.returncode != 0:
            sys.exit('⚠ Не получилось создать окружение:\n' + r.stderr[-1500:])
    have = sh([py, '-m', 'pip', 'list', '--format=freeze']).stdout.lower()
    pk = [p for p in BASE + (WHISPER if need_whisper else []) if p.lower() + '==' not in have]
    if pk:
        mz.say('• Ставлю библиотеки: ' + ', '.join(pk) + ' (первый раз 2–5 минут) …')
        sh([py, '-m', 'pip', 'install', '-q', '--upgrade', 'pip'])
        r = sh([py, '-m', 'pip', 'install', '-q'] + pk)
        if r.returncode != 0:
            sys.exit('⚠ pip не смог поставить библиотеки:\n' + r.stderr[-2000:])
    # ffmpeg: системный лучше (есть ffprobe), иначе — из pip (imageio-ffmpeg)
    ff, fp = shutil.which('ffmpeg'), shutil.which('ffprobe')
    if not ff:
        for c in ('/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg'):
            if os.path.exists(c):
                ff = c
                fp = fp or (c[:-6] + 'ffprobe' if os.path.exists(c[:-6] + 'ffprobe') else None)
    if not ff:
        ff = sh([py, '-c', 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())']).stdout.strip()
    if not ff or not os.path.exists(ff):
        sys.exit('⚠ Нет ffmpeg. Mac: brew install ffmpeg · Windows: winget install Gyan.FFmpeg — и запусти снова.')
    # браузер для рендера графики (титры, плашки, анимация): Chromium из Playwright или установленный Chrome
    test = ("import sys\nfrom playwright.sync_api import sync_playwright\nch=sys.argv[1] or None\n"
            "with sync_playwright() as p:\n b=p.chromium.launch(channel=ch) if ch else p.chromium.launch()\n b.close()\nprint('ok')")
    browser = None
    for ch in ('', 'chrome', 'msedge'):
        if sh([py, '-c', test, ch], timeout=120).stdout.strip().endswith('ok'):
            browser = ch or 'chromium'
            break
    if not browser:
        mz.say('• Скачиваю браузер для рендера (Chromium, ~150 МБ) …')
        sh([py, '-m', 'playwright', 'install', 'chromium'], timeout=1800)
        if sh([py, '-c', test, ''], timeout=120).stdout.strip().endswith('ok'):
            browser = 'chromium'
    if not browser:
        sys.exit('⚠ Браузер для рендера не запускается. Поставь Google Chrome и запусти setup_env.py снова.')
    whisper_ok = False
    if need_whisper:
        mod = 'mlx_whisper' if WHISPER == ['mlx-whisper'] else 'faster_whisper'
        whisper_ok = sh([py, '-c', 'import %s;print("ok")' % mod]).stdout.strip() == 'ok'
    e = dict(python=py, ffmpeg=ff, ffprobe=fp, browser=browser, whisper=whisper_ok or mz.env().get('whisper', False),
             os=platform.system(), updated=time.strftime('%Y-%m-%d %H:%M'))
    mz.save(os.path.join(home, 'env.json'), e)
    keys = os.path.join(home, '.env')
    if not os.path.exists(keys):
        open(keys, 'w', encoding='utf-8').write('# Ключи для ИИ-монтажёра. Этот файл никуда не отправляется.\n'
                                                '# ElevenLabs: https://elevenlabs.io/app/settings/api-keys\nELEVENLABS_API_KEY=\n')
    for d in ('src', 'ref', 'out'):
        mz.folder(d)
    mz.say('✓ Окружение готово')
    mz.say('  Python:   ' + py)
    mz.say('  ffmpeg:   ' + ff + ('' if fp else '  (без ffprobe — работает, но медленнее)'))
    mz.say('  браузер:  ' + browser)
    if need_whisper:
        mz.say('  речь:     ' + (WHISPER[0] + ' ✓ (модель скачается при первой расшифровке, ~1,5 ГБ)' if whisper_ok else '⚠ не установился'))
    mz.say('  проект:   ' + mz.project())


if __name__ == '__main__':
    main()
