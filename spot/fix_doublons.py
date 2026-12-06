"""Remplace les images doublées par une image intermédiaire calculée (flux optique).

Usage : python3 fix_doublons.py entree.mp4 sortie.mp4
"""
import subprocess
import sys

import cv2
import numpy as np

SRC, OUT = sys.argv[1:3]
W, H, FPS = 1920, 1080, 30


def small(im):
    return cv2.cvtColor(cv2.resize(im, (480, 270)), cv2.COLOR_BGR2GRAY)[60:220, 40:440].astype(np.int16)


# 1er passage : repérer les doublons (image identique à la précédente au milieu d'un plan qui bouge)
cap = cv2.VideoCapture(SRC)
d, prev = [], None
while True:
    ok, im = cap.read()
    if not ok:
        break
    s = small(im)
    d.append(99.0 if prev is None else float(np.abs(s - prev).mean()))
    prev = s
n = len(d)
DUPS = {i for i in range(1, n - 1) if d[i] < 0.15 and d[i - 1] > 2 and d[i + 1] > 2}
print("doublons :", sorted(DUPS))

dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def midframe(a, b):
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    f_ab = dis.calc(ga, gb, None)
    f_ba = dis.calc(gb, ga, None)
    wa = cv2.remap(a, gx - 0.5 * f_ab[..., 0], gy - 0.5 * f_ab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(b, gx - 0.5 * f_ba[..., 0], gy - 0.5 * f_ba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(wa, 0.5, wb, 0.5, 0)


# 2e passage : écriture, avec une image d'avance pour calculer l'intermédiaire
cap = cv2.VideoCapture(SRC)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
frames = [cap.read()[1] for _ in range(2)]
i = 0
last = None
while frames[0] is not None:
    cur = frames[0]
    if i in DUPS and last is not None and frames[1] is not None:
        cur = midframe(last, frames[1])
    enc.stdin.write(cur.tobytes())
    last = frames[0]
    ok, nxt = cap.read()
    frames = [frames[1], nxt if ok else None]
    i += 1
enc.stdin.close(); enc.wait()
print("images :", i)
