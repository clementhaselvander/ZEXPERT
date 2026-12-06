"""Spot 1 : insère le plan drone de la v10 (7,7 → 8,4 s) après le flash du zoom satellite.

Durée totale inchangée : le zoom satellite est raccourci de 11 images à la fin et
le plan drone actuel du spot 1 garde ses 10 images propres (8,13 → 8,43 s).
Usage : python3 raccord_drone.py base.mp4 v10.mp4 sortie.mp4
"""
import subprocess
import sys

import cv2
import numpy as np

BASE, V10, OUT = sys.argv[1:4]
W, H, FPS = 1920, 1080, 30

V10_FIRST, V10_LAST = 231, 252          # 7,7 s → 8,4 s dans la v10 (22 images)
N_INS = V10_LAST - V10_FIRST + 1
NEW_START = 222                          # première image du plan v10 dans le spot
CLEAN = 244                              # première image propre du plan drone du spot 1
FLASH = [.347, .532, .599, .535, .47, .401, .337, .268, .201, .127, .068]  # mesuré sur le spot 1
PRE_FLASH = {219: .01, 220: .02, 221: .03}
BADGE = (22, 24, 492, 130)               # x0, y0, x1, y1 du badge Z'EXPERT


def read_frames(path, first, last):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    out = []
    for _ in range(first, last + 1):
        ok, im = cap.read()
        out.append(im)
    return out


def badge_mask(pad=3, feather=2):
    x0, y0, x1, y1 = BADGE
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (x0 - pad, y0 - pad), (x1 + pad, y1 + pad), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), feather)
    return m.astype(np.float32)[..., None] / 255


def align(src, dst):
    """Similitude (échelle + translation) qui amène src sur dst."""
    excl = np.full((H, W), 255, np.uint8)
    excl[:150, :520] = 0
    g = lambda im: cv2.equalizeHist(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    orb = cv2.ORB_create(6000)
    ka, da = orb.detectAndCompute(g(src), excl)
    kb, db = orb.detectAndCompute(g(dst), excl)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    pa = np.float32([ka[x.queryIdx].pt for x in m])
    pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.5)
    return M, int(inl.sum())


def fit_lut(src, dst, valid):
    """Courbe par canal qui amène les couleurs de src sur celles de dst (pixels alignés)."""
    luts = []
    for c in range(3):
        s, d = src[..., c][valid].astype(int), dst[..., c][valid].astype(np.float32)
        lut = np.full(256, np.nan, np.float32)
        for v in range(256):
            sel = d[s == v]
            if len(sel) > 30:
                lut[v] = np.median(sel)
        idx = np.where(~np.isnan(lut))[0]
        lut = np.interp(np.arange(256), idx, lut[idx])
        lut = np.convolve(np.pad(lut, 6, mode="edge"), np.ones(13) / 13, mode="valid")
        lut = np.maximum.accumulate(lut)
        luts.append(np.clip(lut, 0, 255).astype(np.uint8))
    return luts


def apply_lut(im, luts):
    return np.dstack([cv2.LUT(im[..., c], luts[c]) for c in range(3)])


def smoothstep(t):
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ préparation
ins = read_frames(V10, V10_FIRST, V10_LAST)
ref = read_frames(BASE, CLEAN, CLEAN)[0]
M, n_inl = align(ins[-1], ref)
print("alignement dernière image v10 → spot 1 :", M.round(4).tolist(), "points :", n_inl)

warped_last = cv2.warpAffine(ins[-1], M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
valid = np.ones((H, W), bool)
valid[:160, :540] = False
valid[:40, :] = valid[-40:, :] = False
valid[:, :40] = valid[:, -40:] = False
LUTS = fit_lut(warped_last, ref, valid)

BM = badge_mask()
BADGE_IMG = ref.astype(np.float32)
I = np.float32([[1, 0, 0], [0, 1, 0]])


# efface le badge d'origine de la v10 (il bougerait avec le zoom)
INP = np.zeros((H, W), np.uint8)
INP[16:138, 14:500] = 255
ins = [cv2.inpaint(f, INP, 9, cv2.INPAINT_TELEA) for f in ins]
DISSOLVE = 5                              # fondu vers le plan du spot 1 sur les dernières images


def build_insert(k):
    e = smoothstep(k / (N_INS - 1))
    A = (1 - e) * I + e * M
    im = apply_lut(ins[k], LUTS)
    im = cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    im = im.astype(np.float32)
    j = k - (N_INS - DISSOLVE)                                   # fondu vers le spot 1 (plan quasi fixe)
    if j >= 0:
        t = (j + 1) / (DISSOLVE + 1)
        im = im * (1 - t) + ref.astype(np.float32) * t
    im = im * (1 - BM) + BADGE_IMG * BM                          # badge identique au spot 1
    if k < len(FLASH):
        im = im * (1 - FLASH[k]) + 255 * FLASH[k]
    return np.clip(im, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ montage
dec = cv2.VideoCapture(BASE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", BASE,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
n = 0
while True:
    ok, im = dec.read()
    if not ok:
        break
    if NEW_START <= n < CLEAN:
        im = build_insert(n - NEW_START)
    elif n in PRE_FLASH:
        w = PRE_FLASH[n]
        im = np.clip(im.astype(np.float32) * (1 - w) + 255 * w, 0, 255).astype(np.uint8)
    enc.stdin.write(im.tobytes())
    n += 1
enc.stdin.close(); enc.wait()
print("images :", n)
