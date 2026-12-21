#!/usr/bin/env python3
"""Лица в кадре (OpenCV YuNet, модель в assets/). Нужны, чтобы титры и плашки не ложились на лицо,
а приближение и кадрирование держали лицо в кадре.
Как модуль: frames(video, times, width) → кадры; detect(img) → [(x, y, w, h, score)]; head(box) → рамка головы с волосами.
Как скрипт: python3 faces.py <видео> [--every 0.5] — печатает найденные лица (для отладки)."""
import os, subprocess, sys
os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz

_det = {}


def frames(video, times, width=540, vf_pre='', height=None):
    """Кадры видео в моменты times (с), ширина width, BGR numpy. vf_pre — фильтр до масштаба (например, кадрирование);
    если он меняет пропорции — передай height."""
    import numpy as np
    if height:
        h = height
    else:
        info = mz.probe(video)
        if not info['w']:
            return []
        h = int(round(info['h'] * width / info['w'] / 2)) * 2
    out = []
    for t in times:
        vf = (vf_pre + ',' if vf_pre else '') + 'scale=%d:%d' % (width, h)
        r = subprocess.run([mz.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % max(0, t), '-i', video, '-frames:v', '1',
                            '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        b = r.stdout
        if len(b) >= width * h * 3:
            out.append(np.frombuffer(b[:width * h * 3], np.uint8).reshape(h, width, 3).copy())
        else:
            out.append(None)
    return out


def detect(img, thr=0.6):
    import cv2
    if img is None:
        return []
    h, w = img.shape[:2]
    key = (w, h)
    if key not in _det:
        _det[key] = cv2.FaceDetectorYN.create(os.path.join(mz.ASSETS, 'face_detection_yunet_2023mar.onnx'), '', (w, h), thr, 0.3, 50)
    _, faces = _det[key].detect(img)
    res = []
    if faces is not None:
        for f in faces:
            x, y, fw, fh, s = float(f[0]), float(f[1]), float(f[2]), float(f[3]), float(f[-1])
            if fw * fh > (w * h) * 0.001:                       # совсем мелкие (лица на экране ТВ, далеко) не считаем
                res.append((x, y, fw, fh, s))
    return res


def head(box, scale=1.0):
    """Лицо с небольшим запасом (лоб, подбородок) → (x0, y0, x1, y1). Титры не должны заходить сюда."""
    x, y, w, h = box[:4]
    return ((x - 0.12 * w) * scale, (y - 0.3 * h) * scale, (x + 1.12 * w) * scale, (y + 1.1 * h) * scale)


if __name__ == '__main__':
    mz.boot()
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--every', type=float, default=1.0)
    a = ap.parse_args()
    d = mz.probe(a.video)['duration']
    ts = [i * a.every for i in range(int(d / a.every) + 1)]
    for t, im in zip(ts, frames(a.video, ts, 540)):
        k = 1080 / 540
        print('%6.2f с:' % t, [tuple(int(v * k) for v in head(f)) for f in detect(im)])
