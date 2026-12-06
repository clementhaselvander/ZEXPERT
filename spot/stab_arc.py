"""Plan de l'arc stabilisé : rush 09.13.19_1 (0 → 19,4 s) stabilisé puis accéléré
pour remplacer exactement les images 493 → 618 du spot 1 (16,43 → 20,63 s), sans texte.

Usage : python3 stab_arc.py rush.mp4 spot.mp4 sortie.mp4 comparaison.mp4
"""
import subprocess
import sys

import cv2
import numpy as np

RUSH, SPOT, OUT, CMP = sys.argv[1:5]
SIG_S = float(sys.argv[5]) if len(sys.argv) > 5 else 6
RAW = len(sys.argv) > 7 and sys.argv[7] == "raw"   # sans étalonnage (fait au recollage)
ZMAX = float(sys.argv[6]) if len(sys.argv) > 6 else 1.10
W, H, FPS = 1920, 1080, 30
S_FIRST, S_LAST = 493, 618                  # images du plan dans le spot
N_OUT = S_LAST - S_FIRST + 1
# correspondance mesurée spot → rush (secondes), lissée ensuite
MAP_S = [16.43, 16.63, 16.83, 17.03, 17.23, 17.43, 17.63, 17.83, 18.03, 18.23, 18.43, 18.63,
         18.83, 19.03, 19.23, 19.43, 19.63, 19.83, 20.03, 20.23, 20.43, 20.63]
MAP_R = [0.00, 1.16, 1.96, 3.36, 4.03, 5.02, 5.89, 6.67, 7.80, 8.83, 9.70, 10.63,
         11.67, 12.50, 13.47, 14.43, 15.27, 16.30, 17.30, 18.13, 19.20, 20.10]

# ------------------------------------------------------------------ rush
cap = cv2.VideoCapture(RUSH)
frames, times = [], []
while True:
    ok, im = cap.read()
    if not ok:
        break
    t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
    if t > 21.5:
        break
    frames.append(im)
    times.append(t)
times = np.array(times)
n = len(frames)
h0, w0 = frames[0].shape[:2]
print("rush :", n, "images", w0, "x", h0)

# mouvement image à image (similitude) sur des points suivis
grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
traj = np.zeros((n, 4))                     # dx, dy, angle, log(échelle) cumulés
cum = np.zeros(4)
for i in range(1, n):
    p0 = cv2.goodFeaturesToTrack(grays[i - 1], 400, 0.01, 8)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(grays[i - 1], grays[i], p0, None, winSize=(21, 21), maxLevel=3)
    ok = st.ravel() == 1
    M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=2)
    if M is None:
        M = np.float32([[1, 0, 0], [0, 1, 0]])
    s = np.hypot(M[0, 0], M[1, 0])
    # déplacement du CENTRE de l'image (sinon un zoom passe pour une translation)
    c0 = np.array([w0 / 2, h0 / 2])
    tc = M[:, :2] @ c0 + M[:, 2] - c0
    cum = cum + [tc[0], tc[1], np.arctan2(M[1, 0], M[0, 0]), np.log(s)]
    traj[i] = cum

# trajectoire lissée (hyperlapse : lissage fort, ~1,2 s)
def gsmooth(x, sigma):
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    return np.convolve(np.pad(x, r, mode="reflect", reflect_type="odd"), k, mode="valid")

SIG = [36, 36, 36, SIG_S]                    # le zoom de l'opérateur est seulement adouci
smooth = np.column_stack([gsmooth(traj[:, j], SIG[j]) for j in range(4)])
corr = smooth - traj
np.save(OUT + ".traj.npy", np.column_stack([times, traj, smooth]))

# zoom minimal pour masquer les bords
ZOOM = 1.0
for i in np.where(times <= MAP_R[-1] + 0.2)[0]:
    dx, dy, da, ds = corr[i]
    need = (1 + 2 * max(abs(dx) / w0, abs(dy) / h0) + abs(da) * 0.6) / min(1, np.exp(ds))
    ZOOM = max(ZOOM, need)
print("besoin brut :", round((ZOOM - 1) * 100, 1), "%")
ZOOM = min(ZOOM, ZMAX)
print("recadrage :", round((ZOOM - 1) * 100, 1), "%")
# corrections bornées au recadrage disponible (jamais de bord visible)
m_s = np.log(ZOOM) * 0.5
corr[:, 3] = np.clip(corr[:, 3], -m_s, None)
room = ZOOM * np.exp(np.minimum(corr[:, 3], 0)) - 1 - np.abs(corr[:, 2]) * 0.6
corr[:, 0] = np.clip(corr[:, 0], -room * w0 / 2, room * w0 / 2)
corr[:, 1] = np.clip(corr[:, 1], -room * h0 / 2, room * h0 / 2)


def stabilized(i):
    dx, dy, da, ds = corr[i]
    s = np.exp(ds) * ZOOM
    c, sn = np.cos(da) * s, np.sin(da) * s
    cx, cy = w0 / 2, h0 / 2
    M = np.float32([[c, -sn, (1 - c) * cx + sn * cy + dx * ZOOM],
                    [sn, c, -sn * cx + (1 - c) * cy + dy * ZOOM]])
    return cv2.warpAffine(frames[i], M, (w0, h0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ cadence du spot
s_times = S_FIRST / FPS + np.arange(N_OUT) / FPS
r_times = np.interp(s_times, MAP_S, MAP_R)
r_times = gsmooth(r_times, 4)              # vitesse régulière
idx_out = [int(np.argmin(np.abs(times - t))) for t in r_times]

# ------------------------------------------------------------------ étalonnage sur le spot
spot_cap = cv2.VideoCapture(SPOT)


def spot_frame(k):
    spot_cap.set(cv2.CAP_PROP_POS_FRAMES, k)
    return spot_cap.read()[1]


def blur3(k):
    """Léger flou de mouvement : moyenne de l'image stabilisée et de ses voisines."""
    i = idx_out[k]
    js = [max(0, i - 1), i, min(n - 1, i + 1)]
    acc = sum(stabilized(j).astype(np.float32) for j in js) / 3
    return acc.astype(np.uint8)


orb = cv2.ORB_create(4000)
excl = np.full((H, W), 255, np.uint8)
excl[:560, :900] = 0
excl[820:1000, :1700] = 0
src_px, dst_px = [], []
for k in range(10, N_OUT - 5, 12):
    a = cv2.resize(stabilized(idx_out[k]), (W, H), interpolation=cv2.INTER_LANCZOS4)
    b = spot_frame(S_FIRST + k)
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    ka, da = orb.detectAndCompute(ga, excl)
    kb, db = orb.detectAndCompute(gb, excl)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(m) < 40:
        continue
    pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or inl.sum() < 30:
        continue
    aw = cv2.warpAffine(a, M, (W, H))
    valid = (excl > 0) & (aw.sum(2) > 0)
    src_px.append(aw[valid]); dst_px.append(b[valid])
src_px, dst_px = np.concatenate(src_px), np.concatenate(dst_px)
LUTS = []
for c in range(3):
    s, d = src_px[:, c].astype(int), dst_px[:, c].astype(np.float32)
    lut = np.full(256, np.nan)
    for v in range(256):
        sel = d[s == v]
        if len(sel) > 50:
            lut[v] = np.median(sel)
    ok = ~np.isnan(lut)
    lut = np.interp(np.arange(256), np.where(ok)[0], lut[ok])
    lut = np.convolve(np.pad(lut, 8, mode="edge"), np.ones(17) / 17, mode="valid")
    LUTS.append(np.clip(np.maximum.accumulate(lut), 0, 255).astype(np.uint8))
print("étalonnage : ", len(src_px), "pixels")


def finish(im):
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    if not RAW:
        im = np.dstack([cv2.LUT(im[..., c], LUTS[c]) for c in range(3)])
    blur = cv2.GaussianBlur(im, (0, 0), 1.2)
    return cv2.addWeighted(im, 1.35, blur, -0.35, 0)        # léger renfort de netteté


# ------------------------------------------------------------------ export
def encoder(path, size):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", path],
                            stdin=subprocess.PIPE)


enc = encoder(OUT, (W, H))
cmp = encoder(CMP, (W, H // 2 + 60))
font = cv2.FONT_HERSHEY_DUPLEX
for k in range(N_OUT):
    im = finish(blur3(k))
    enc.stdin.write(im.tobytes())
    old = cv2.resize(spot_frame(S_FIRST + k), (W // 2, H // 2))
    new = cv2.resize(im, (W // 2, H // 2))
    canvas = np.zeros((H // 2 + 60, W, 3), np.uint8)
    canvas[60:, :W // 2], canvas[60:, W // 2:] = old, new
    cv2.putText(canvas, "AVANT (spot actuel)", (20, 42), font, 1.1, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(canvas, "APRES (stabilise, sans texte)", (W // 2 + 20, 42), font, 1.1, (80, 210, 255), 2, cv2.LINE_AA)
    cmp.stdin.write(canvas.tobytes())
for e in (enc, cmp):
    e.stdin.close(); e.wait()
print("images :", N_OUT)
