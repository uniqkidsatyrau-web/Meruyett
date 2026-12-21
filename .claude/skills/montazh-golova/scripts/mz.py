"""Общий модуль ИИ-монтажёра: пути, ffmpeg, звук, задания, фирменный стиль.
Все скрипты скилла импортируют его первым: mz.boot() перезапускает скрипт в окружении .montazh/venv.
Работает на Mac, Windows и Linux, Python 3.9+."""
import json, os, re, shutil, subprocess, sys, warnings
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ASSETS = os.path.join(SKILL, 'assets')
W, H = 1080, 1920
# Слепые зоны рилс и рекламы Meta (Reels/Stories): сверху 270 px, снизу всё ниже 1250 px, по бокам 65 px
SAFE = dict(top=270, bottom=1250, left=65, right=1015)


def _format():
    """Формат ролика: 9:16 (по умолчанию) или 16:9 — "format": "16:9" в .montazh/brand.json, как у исходника"""
    try:
        import json as _j
        f = os.environ.get('MONTAZH_FORMAT') or _j.load(open(os.path.join(os.getcwd(), '.montazh', 'brand.json'), encoding='utf-8')).get('format', '9:16')
    except Exception:
        f = '9:16'
    return str(f).replace('x', ':').strip()


if _format() == '16:9':
    W, H = 1920, 1080
    SAFE = dict(top=60, bottom=1020, left=120, right=1800)        # горизонталь: титры снизу, над плеерными кнопками


# ---------- проект и окружение ----------
def project():
    """Папка ИИ-монтажёра: где лежат «Исходники». Ищем от текущей папки вверх; иначе — текущая."""
    p = os.path.abspath(os.environ.get('MONTAZH_PROJECT') or os.getcwd())
    q = p
    for _ in range(6):
        if any(os.path.isdir(os.path.join(q, n)) for n in ('Исходники', 'ИСХОДНИКИ', 'исходники')):
            return q
        if os.path.dirname(q) == q:
            break
        q = os.path.dirname(q)
    return p


def home():
    d = os.path.join(project(), '.montazh')
    os.makedirs(d, exist_ok=True)
    return d


def venv_python():
    v = os.path.join(home(), 'venv')
    return os.path.join(v, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(v, 'bin', 'python')


def boot():
    """Перезапустить текущий скрипт питоном из .montazh/venv (если он есть и мы ещё не в нём)."""
    py = venv_python()
    if os.path.exists(py) and os.path.abspath(sys.prefix) != os.path.abspath(os.path.join(home(), 'venv')):
        os.environ['MONTAZH_PROJECT'] = project()
        r = subprocess.call([py] + sys.argv)
        sys.exit(r)
    if not os.path.exists(py) and os.path.basename(sys.argv[0]) != 'setup_env.py':
        print('⚠ Окружение не настроено. Сначала: python3 "%s" (или py -3 на Windows)' % os.path.join(HERE, 'setup_env.py'))
        sys.exit(2)


def env():
    p = os.path.join(home(), 'env.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def folder(kind):
    """Стандартные папки ученика: Исходники, Перебивки, Референсы, Готовые видео (регистр любой)."""
    root = project()
    names = {'src': ['Исходники', 'ИСХОДНИКИ', 'исходники'], 'ref': ['Референсы', 'РЕФЕРЕНСЫ', 'референсы'],
             'out': ['Готовые видео', 'ГОТОВЫЕ ВИДЕО', 'готовые видео']}[kind]
    for n in names:
        if os.path.isdir(os.path.join(root, n)):
            return os.path.join(root, n)
    d = os.path.join(root, names[0])
    os.makedirs(d, exist_ok=True)
    return d


def job(name):
    d = os.path.join(home(), 'jobs', safe_name(name))
    os.makedirs(d, exist_ok=True)
    return d


def safe_name(s):
    return re.sub(r'[\\/:*?"<>|]+', '_', s).strip() or 'job'


# ---------- json ----------
def load(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save(p, data):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return p


# ---------- фирменный стиль (общий для всех скиллов) ----------
BRAND_DEFAULT = {
    'project': '',
    'font_main': {'family': 'Oswald', 'weight': 600, 'upper': True, 'tracking': -0.03},     # акценты: узкий, как Bebas, с кириллицей; буквы плотнее
    'font_second': {'family': 'Manrope', 'weight': 600, 'upper': False, 'tracking': -0.025}, # остальные титры; буквы чуть плотнее обычного
    'colors': {'accent': '#FF4D2E', 'accent_text': '#FFFFFF', 'text': '#FFFFFF', 'dark': '#141414', 'bg': '#FFFFFF'},
    'site': '', 'logo': '', 'screens': [], 'emoji': True,
    'voice': {'voice_id': '', 'name': '', 'speed': 1.0},
    'notes': '',
}


def brand():
    b = json.loads(json.dumps(BRAND_DEFAULT))
    u = load(os.path.join(home(), 'brand.json'), {}) or {}
    for k, v in u.items():
        if isinstance(v, dict) and isinstance(b.get(k), dict):
            b[k].update(v)
        else:
            b[k] = v
    return b


def brand_exists():
    return os.path.exists(os.path.join(home(), 'brand.json'))


# ---------- ffmpeg ----------
def ffmpeg():
    e = env().get('ffmpeg')
    if e and os.path.exists(e):
        return e
    p = shutil.which('ffmpeg')
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit('⚠ Нет ffmpeg. Запусти setup_env.py')


def ffprobe():
    e = env().get('ffprobe')
    if e and os.path.exists(e):
        return e
    return shutil.which('ffprobe')


def run(args, quiet=True):
    a = [ffmpeg(), '-hide_banner', '-y'] + (['-loglevel', 'error'] if quiet else []) + [str(x) for x in args]
    r = subprocess.run(a, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise RuntimeError('ffmpeg упал: ' + ' '.join(a[:12]) + ' …')
    return r


def probe(path):
    """Длительность, размер (с учётом поворота телефона), fps, есть ли звук."""
    info = dict(path=path, duration=0.0, w=0, h=0, fps=30.0, audio=False, rotation=0)
    fp = ffprobe()
    if fp:
        r = subprocess.run([fp, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        try:
            j = json.loads(r.stdout)
        except Exception:
            j = {}
        info['duration'] = float(j.get('format', {}).get('duration', 0) or 0)
        for s in j.get('streams', []):
            if s.get('codec_type') == 'video' and not info['w'] and s.get('disposition', {}).get('attached_pic', 0) == 0:
                info['w'], info['h'] = int(s.get('width', 0)), int(s.get('height', 0))
                fr = s.get('avg_frame_rate') or s.get('r_frame_rate') or '30/1'
                try:
                    a, b = fr.split('/')
                    info['fps'] = float(a) / float(b) if float(b) else 30.0
                except Exception:
                    pass
                rot = 0
                for sd in s.get('side_data_list', []) or []:
                    if 'rotation' in sd:
                        rot = int(float(sd['rotation']))
                rot = rot or int(float((s.get('tags') or {}).get('rotate', 0) or 0))
                info['rotation'] = rot
            if s.get('codec_type') == 'audio':
                info['audio'] = True
    else:   # нет ffprobe (ffmpeg из pip) — читаем вывод ffmpeg -i
        r = subprocess.run([ffmpeg(), '-hide_banner', '-i', path], capture_output=True, text=True, encoding='utf-8', errors='replace')
        t = r.stderr
        m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', t)
        if m:
            info['duration'] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        m = re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', t)
        if m:
            info['w'], info['h'] = int(m.group(1)), int(m.group(2))
        m = re.search(r'([\d.]+) fps', t)
        if m:
            info['fps'] = float(m.group(1))
        m = re.search(r'rotation of (-?[\d.]+)', t)
        if m:
            info['rotation'] = int(float(m.group(1)))
        info['audio'] = 'Audio:' in t
    if abs(info['rotation']) in (90, 270):
        info['w'], info['h'] = info['h'], info['w']
    return info


def nice_fps(f):
    """Частота ролика по частоте камеры без дёрганья: 24→24, 25/50→25, остальное →30."""
    if 23.5 < f < 24.5:
        return 24
    if 24.5 < f < 25.5 or 49 < f < 51:
        return 25
    return 30


# ---------- звук ----------
def read_audio(path, sr=16000, start=None, dur=None):
    import numpy as np
    a = []
    if start is not None:
        a += ['-ss', '%.3f' % start]
    a += ['-i', path]
    if dur is not None:
        a += ['-t', '%.3f' % dur]
    r = subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error'] + a + ['-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def energy_db(x, sr, hop=0.01):
    """Громкость по окнам 10 мс, дБ."""
    import numpy as np
    n = int(sr * hop)
    k = len(x) // n
    if k == 0:
        return np.array([-100.0])
    e = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(e)


def word_clean(w):
    return re.sub(r'[^\wё-]+', '', w.lower().replace('ё', 'е'))


def say(*a):
    print(*a, flush=True)
