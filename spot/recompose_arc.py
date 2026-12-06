"""Remet le plan de l'arc stabilisé dans le spot 1 en conservant TOUS les textes d'origine.

Calques extraits du spot lui-même :
 - badge + bandeau (fixes, semi-transparents, ombre comprise) : régression par pixel
   spot = T * fond + K sur les 126 images (fond = rush recalé, étalonné) ;
 - 3 pastilles : même régression sur leurs images « posées », puis à chaque image
   on retrouve leur décalage horizontal et leur opacité (glissement d'entrée, fondu de sortie).
Usage : python3 recompose_arc.py rush.mp4 spot.mp4 arc_stab.mp4 align.pkl sortie.mp4
"""
import pickle, subprocess, sys
import cv2
import numpy as np

RUSH, SPOT, NEW, ALIGN, OUT = sys.argv[1:6]
W, H, FPS = 1920, 1080, 30
K0, K1 = 493, 618
N = K1 - K0 + 1
align = pickle.load(open(ALIGN, "rb"))

cap = cv2.VideoCapture(RUSH); rush = []
while True:
    ok, im = cap.read()
    if not ok or len(rush) > 640: break
    rush.append(im)
sc = cv2.VideoCapture(SPOT); sc.set(1, K0)
spot = np.stack([sc.read()[1] for _ in range(N)])
nc = cv2.VideoCapture(NEW)
new = np.stack([nc.read()[1] for _ in range(N)])

# ---------------------------------------------------------------- fond d'origine recalé
old = np.stack([cv2.warpPerspective(cv2.resize(rush[align[K0 + j][0]], (W, H), interpolation=cv2.INTER_CUBIC),
                                    align[K0 + j][1], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                for j in range(N)])
clean = np.ones((H, W), bool)
clean[:560, :900] = False; clean[800:1010, :1720] = False; clean[:140, :520] = False
clean[:20] = clean[-20:] = False; clean[:, :20] = clean[:, -20:] = False
sub = clean.copy(); sub[::4] = False; sub[1::4] = False; sub[2::4] = False   # échantillon (LUT)
gsub = np.zeros((H, W), bool); gsub[160:760:3, 960:1880:3] = True              # gain par image

# étalonnage global (LUT) puis gain/offset par image (absorbe le flash d'entrée)
src = np.concatenate([old[j][sub] for j in range(8, N, 4)]); dst = np.concatenate([spot[j][sub] for j in range(8, N, 4)])
LUT = []
for c in range(3):
    s, d = src[:, c].astype(int), dst[:, c].astype(np.float32)
    lut = np.array([np.median(d[s == v]) if (s == v).sum() > 40 else np.nan for v in range(256)])
    ok = ~np.isnan(lut); lut = np.interp(np.arange(256), np.where(ok)[0], lut[ok])
    lut = np.convolve(np.pad(lut, 8, mode="edge"), np.ones(17) / 17, mode="valid")
    LUT.append(np.clip(np.maximum.accumulate(lut), 0, 255).astype(np.uint8))
lutf = lambda im: np.dstack([cv2.LUT(im[..., c], LUT[c]) for c in range(3)])
oldG = np.zeros((N, H, W, 3), np.float32); GAIN = []
for j in range(N):
    o = lutf(old[j]).astype(np.float32); g = []
    for c in range(3):
        x, y = o[..., c][gsub], spot[j][..., c][gsub].astype(np.float32)
        a, b = np.linalg.lstsq(np.c_[x, np.ones_like(x)], y, rcond=None)[0]; g.append((a, b))
        oldG[j][..., c] = o[..., c] * a + b
    GAIN.append(g)
print("gains entrée :", [round(GAIN[j][1][0], 2) for j in range(6)])
del old

# ---------------------------------------------------------------- régression par pixel
def regress(y0, y1, x0, x1, frames, base=None, snap=0.985):
    T = np.zeros((y1 - y0, x1 - x0), np.float32); K = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for r in range(y0, y1, 60):
        r1 = min(r + 60, y1)
        X = oldG[frames, r:r1, x0:x1] if base is None else base(frames, r, r1, x0, x1)
        Y = spot[frames, r:r1, x0:x1].astype(np.float32)
        Xm, Ym = X.mean(0), Y.mean(0)
        cov = ((X - Xm) * (Y - Ym)).mean(0); var = ((X - Xm) ** 2).mean(0)
        T[r - y0:r1 - y0] = (cov.sum(-1) + 300.0) / (var.sum(-1) + 300.0)   # sans info : transparent
        K[r - y0:r1 - y0] = Ym                       # provisoire : moyenne de Y
        T_ = T[r - y0:r1 - y0]
        K[r - y0:r1 - y0] = Ym - np.clip(T_, 0, 1)[..., None] * Xm
    T = np.clip(T, 0, 1)
    soft = cv2.GaussianBlur(T, (0, 0), 6)
    T = np.where(cv2.GaussianBlur((T < 0.75).astype(np.float32), (0, 0), 3) < 0.01, soft, cv2.GaussianBlur(T, (0, 0), 0.8))
    T[T > snap] = 1.0; T[T < 0.04] = 0.0
    return T, K

ALL = [j for j in range(6, N - 1)]
# calque fixe plein cadre (badge, bandeau, dégradé sombre), hors zone des pastilles
ST, SK = regress(0, H, 0, W, ALL)
PZ = np.zeros((H, W), np.uint8); PZ[165:530, :960] = 255
w = np.linspace(0, 1, 530 - 165)[:, None]                 # zone des pastilles : interpolation verticale
ST[165:530, :960] = ST[164, :960] * (1 - w) + ST[530, :960] * w
SK[165:530, :960] = SK[164, :960] * (1 - w[..., None]) + SK[530, :960] * w[..., None]
# K recalculé après lissage de T : K = moyenne(Y) - T * moyenne(X)
for r in range(0, H, 60):
    Xm = oldG[ALL, r:r + 60].mean(0); Ym = spot[ALL, r:r + 60].astype(np.float32).mean(0)
    k = Ym - ST[r:r + 60, :, None] * Xm
    keep = PZ[r:r + 60] == 0
    SK[r:r + 60][keep] = k[keep]
print("calque fixe : transparence min", round(float(ST.min()), 2), "pixels touchés", round(float((ST < 1).mean()), 3))
static = [((0, H, 0, W), ST, SK)]
def with_static(frames, r, r1, x0, x1):
    return oldG[frames, r:r1, x0:x1] * ST[r:r1, x0:x1, None] + SK[r:r1, x0:x1]
START = [8, 33, 54]
PAST = [(170, 282, 0, 900, list(range(28, 117))),     # étude gratuite
        (290, 402, 0, 900, list(range(56, 117))),     # réponse sous 48h
        (410, 522, 0, 900, list(range(70, 117)))]     # sans engagement
past = []
for p in PAST:
    T, K = regress(p[0], p[1], p[2], p[3], p[4], base=with_static, snap=0.95)
    # pastilles opaques : forme pleine, bords adoucis, couleur = médiane des images posées
    m = (T < 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n_, lab, st_, _ = cv2.connectedComponentsWithStats(m)
    big = 1 + int(np.argmax(st_[1:, cv2.CC_STAT_AREA]))
    m = (lab == big).astype(np.uint8)
    inv = (1 - m).copy(); ff = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8)
    cv2.floodFill(inv, ff, (m.shape[1] - 1, 0), 0)
    m = np.maximum(m, inv)                                   # trous bouchés
    T = 1 - cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
    fr_ = list(range(95, 117))
    Ys = np.median(spot[fr_, p[0]:p[1], p[2]:p[3]].astype(np.float32), 0)
    Xs = np.median(with_static(fr_, p[0], p[1], p[2], p[3]), 0)
    K = Ys - T[..., None] * Xs
    K[T >= 1] = 0
    past.append((p, T, K)); cv2.imwrite(f"rush/T_{p[0]}.png", (T * 255).astype(np.uint8))
cv2.imwrite("rush/ST.png", (ST * 255).astype(np.uint8))
for (p, T, K) in past:
    print("pastille", p[:2], "couverture", round(float((T < 0.5).mean()), 3))


def shift_x(a, dx, fill):
    out = np.full_like(a, fill)
    if dx >= 0:
        out[:, dx:] = a[:, :a.shape[1] - dx]
    else:
        out[:, :dx] = a[:, -dx:]
    return out


def warp(T, K, dx, sc, cxy):
    """Décalage horizontal dx + zoom sc autour du centre cxy de la pastille."""
    if sc == 1.0:
        return shift_x(T, dx, 1.0), shift_x(K, dx, 0.0)
    cx, cy = cxy
    M = np.float32([[sc, 0, (1 - sc) * cx + dx], [0, sc, (1 - sc) * cy]])
    h, w = T.shape
    return (cv2.warpAffine(T, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=1.0),
            cv2.warpAffine(K, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0)))


def fit_past(j, p, T, K, cxy):
    """Décalage, zoom et opacité de la pastille à l'image j."""
    y0, y1, x0, x1, _ = p
    bg = oldG[j, y0:y1, x0:x1] * ST[y0:y1, x0:x1, None] + SK[y0:y1, x0:x1]
    D = spot[j, y0:y1, x0:x1].astype(np.float32) - bg
    def err(dx, sc):
        Ts, Ks = warp(T, K, dx, sc, cxy)
        A = Ks - (1 - Ts)[..., None] * bg
        o = float(np.clip((A * D).sum() / ((A * A).sum() + 1e-6), 0, 1))
        return float(((D - o * A) ** 2).sum()), o
    best = (1e18, 0, 1.0, 0.0)
    if j >= 116:                                            # sortie : fondu + léger zoom
        for sc in np.arange(1.0, 1.161, 0.01):
            for dx in range(-8, 9, 2):
                e, o = err(dx, float(sc))
                if e < best[0]: best = (e, dx, float(sc), o)
    else:                                                   # entrée : glissement
        for dx in range(-900, 61, 12):
            e, o = err(dx, 1.0)
            if e < best[0]: best = (e, dx, 1.0, o)
        for dx in range(best[1] - 12, best[1] + 13):
            e, o = err(dx, 1.0)
            if e < best[0]: best = (e, dx, 1.0, o)
    e0 = float((D ** 2).sum())
    return best[1], best[2], best[3], best[0] / max(e0, 1)


import os
if os.environ.get("DRY"): sys.exit()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                        "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for j in range(N):
    im = lutf(new[j]).astype(np.float32)
    for c in range(3):
        a, b = GAIN[j][c]; im[..., c] = im[..., c] * a + b
    for (b, T, K) in static:
        y0, y1, x0, x1 = b
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * T[..., None] + K
    for e, (p, T, K) in enumerate(past):
        if j < START[e]: continue
        ys, xs = np.where(T < 0.5); cxy = (float(xs.mean()), float(ys.mean()))
        dx, sc, o, rel = fit_past(j, p, T, K, cxy)
        if o < 0.05 or rel > 0.75: continue
        y0, y1, x0, x1, _ = p
        Ts, Ks = warp(T, K, dx, sc, cxy)
        reg = im[y0:y1, x0:x1]
        im[y0:y1, x0:x1] = reg * (1 - o * (1 - Ts))[..., None] + o * Ks
        if j % 5 == 0 or j >= 116: print(j, "pastille", p[0], "dx", dx, "zoom", round(sc, 2), "o", round(o, 2), "résidu", round(rel, 3), flush=True)
    enc.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
