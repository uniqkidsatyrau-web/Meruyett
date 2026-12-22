"""Frosted-glass blur over the LEFT person's face (the mother), tracked per frame with YuNet.
usage: face_blur.py in.mp4 out.mp4"""
import sys, subprocess, numpy as np, cv2, json
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
src, dst = sys.argv[1], sys.argv[2]
W, H = 1920, 1080; DW, DH = 960, 540
det = cv2.FaceDetectorYN.create(mz.ASSETS + '/face_detection_yunet_2023mar.onnx', '', (DW, DH), 0.6, 0.3, 50)
fps = 30
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', str(fps), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
box = None; miss = 0; n = 0; found = 0
yy, xx = np.mgrid[0:H, 0:W]
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    _, faces = det.detect(cv2.resize(f, (DW, DH)))
    cand = []
    if faces is not None:
        for fc in faces:
            x, y, w, h = fc[:4] * 2
            cx = x + w / 2
            cand.append((cx, x, y, w, h))
    # the mother sits on the left: take the left-most face, but only if it is left of the right person
    cand.sort()
    pick = None
    if cand:
        c = cand[0]
        if len(cand) >= 2 or c[0] < W * 0.5 or (box is not None and abs(c[0] - (box[0] + box[2] / 2)) < 200):
            pick = np.array(c[1:])
    if pick is not None:
        found += 1; miss = 0
        box = pick if box is None or np.abs(pick - box).max() > 250 else box * 0.6 + pick * 0.4
    else:
        miss += 1
    if box is not None and miss < fps * 2:
        x, y, w, h = box
        cx, cy = x + w / 2, y + h * 0.42
        rx, ry = w * 0.95, h * 1.05                    # cover glasses + beanie
        x0, x1 = int(max(0, cx - rx * 1.3)), int(min(W, cx + rx * 1.3)); y0, y1 = int(max(0, cy - ry * 1.3)), int(min(H, cy + ry * 1.3))
        if x1 > x0 and y1 > y0:
            roi = f[y0:y1, x0:x1]
            k = int(max(61, w * 1.0)) | 1
            bl = cv2.GaussianBlur(cv2.resize(roi, None, fx=.25, fy=.25), (k // 4 | 1, k // 4 | 1), 0)
            bl = cv2.resize(cv2.GaussianBlur(bl, (k // 4 | 1, k // 4 | 1), 0), (x1 - x0, y1 - y0))
            bl = cv2.addWeighted(bl, 0.82, np.full_like(bl, 245), 0.18, 0)      # frosted (milky) glass tint
            d = ((xx[y0:y1, x0:x1] - cx) / rx) ** 2 + ((yy[y0:y1, x0:x1] - cy) / ry) ** 2
            m = np.clip((1.0 - d) / 0.25 + 0.0, 0, 1)[..., None]            # soft feathered edge
            f[y0:y1, x0:x1] = (roi * (1 - m) + bl * m).astype(np.uint8)
    wr.stdin.write(f.tobytes()); n += 1
wr.stdin.close(); wr.wait()
print(json.dumps(dict(frames=n, detected=found)))
