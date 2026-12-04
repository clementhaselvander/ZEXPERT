"""Variante « particules dorées » : 3 s, 1920x1080, 60 i/s, son généré.

Une poussière d'or flotte, tourbillonne et s'assemble pour former le logo,
qui s'allume dans un éclat doux puis brille d'un reflet.
Usage : python3 render_particules.py  -> hvd-web-outro-particules.mp4
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

import render as R  # calques du logo, fond, outils communs

W, H, FPS, DUR, N = R.W, R.H, R.FPS, R.DUR, R.N
OUT = Path(__file__).parent / "hvd-web-outro-particules.mp4"
seg, ease_out, ease_io, glow, place = R.seg, R.ease_out, R.ease_io, R.glow, R.place

T_LOCK = 1.6          # moment où le logo « s'allume »
NP = 26000
rng = np.random.default_rng(23)

# --------------------------------------------------------------- particules
full = sum(R.layers.values())                      # logo complet (écart au fond)
lum = full.sum(2)
py_, px_ = np.where(lum > 120)
w = lum[py_, px_] / lum[py_, px_].sum()
pick = rng.choice(len(px_), NP, replace=True, p=w)
tgt = np.c_[px_[pick] + R.OX, py_[pick] + R.OY].astype(np.float32)
tcol = np.clip(full[py_[pick], px_[pick]] * 1.15, 0, 255)  # couleur finale (blanc ou or)

# départ : nuage dispersé sur tout l'écran (et un peu au-delà)
start = np.c_[rng.uniform(-200, W + 200, NP), rng.uniform(-150, H + 150, NP)].astype(np.float32)
# arrivée échelonnée : les arcs d'abord (gauche), puis les lettres vers la droite
xnorm = (tgt[:, 0] - tgt[:, 0].min()) / np.ptp(tgt[:, 0])
t_arr = 1.05 + 0.45 * xnorm + rng.uniform(-0.12, 0.12, NP)
t_dep = t_arr - rng.uniform(0.75, 1.0, NP)
swirl = rng.uniform(1.2, 2.4, NP) * rng.choice([-1, 1], NP, p=[0.25, 0.75])
gold = np.array([255, 165, 45], np.float32) * rng.uniform(0.6, 1.0, NP)[:, None]
tw_f = rng.uniform(4, 11, NP)
tw_p = rng.uniform(0, 2 * np.pi, NP)
drift = rng.normal(0, 1, (NP, 2)).astype(np.float32) * 18


def splat(xy, col):
    """Dépose chaque particule (interpolation bilinéaire) dans une image."""
    x, y = xy[:, 0], xy[:, 1]
    ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < H - 1)
    x, y, col = x[ok], y[ok], col[ok]
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    img = np.zeros((H * W, 3), np.float32)
    for dx, dy, wt in [(0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                       (0, 1, (1 - fx) * fy), (1, 1, fx * fy)]:
        idx = (y0 + dy) * W + x0 + dx
        for c in range(3):
            img[:, c] += np.bincount(idx, col[:, c] * wt, minlength=H * W)
    return img.reshape(H, W, 3)


# --------------------------------------------------------------- images
def frame(i):
    t = i / FPS
    cam = 1.0 + 0.03 * ease_io(seg(t, 0, DUR))
    out = R.background.copy()

    # position : spirale qui se resserre vers la cible
    k = np.clip((t - t_dep) / (t_arr - t_dep), 0, 1)
    e = 1 - (1 - k) ** 3
    theta = swirl * (1 - e) ** 1.5
    v = (start + drift * t) - tgt
    c, s = np.cos(theta), np.sin(theta)
    rot = np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c]
    pos = tgt + rot * (1 - e)[:, None]
    pos = (pos - [W / 2, H / 2]) * cam + [W / 2, H / 2]

    # couleur : or scintillant en vol → couleur du logo à l'arrivée
    twinkle = 0.55 + 0.45 * np.sin(tw_p + tw_f * t)
    eg = k ** 4                                                 # reste doré jusqu'au dernier moment
    col = gold * (1 - eg)[:, None] + tcol * eg[:, None]
    bright = (1.0 + 1.6 * twinkle) * (1 - eg) + 0.6 * eg
    bright = bright * ease_io(seg(t, 0, 0.35))
    fade_out = 1 - seg(t, T_LOCK - 0.05, T_LOCK + 0.35)       # cèdent la place au logo
    col = col * (bright * (0.45 + 0.55 * fade_out))[:, None] * 0.6
    if fade_out <= 0:  # quelques paillettes restent autour
        col = col * (np.sin(tw_p * 7 + t * 6) > 0.985)[:, None] * 3
    pts = splat(pos, col)
    out += pts + glow(pts, 3) * 2.0 + glow(pts, 14) * 1.4

    # lueur d'or qui grossit pendant l'assemblage, éclat au verrouillage
    build = seg(t, 0.6, T_LOCK) ** 2 * (1 - 0.8 * seg(t, T_LOCK, 2.3))
    burst = np.exp(-((t - T_LOCK) / 0.1) ** 2)
    out += R.halo * (np.array([235, 180, 80]) * 0.4 * build + np.array([255, 235, 190]) * 0.45 * burst)

    # le vrai logo apparaît, net, avec un halo qui retombe
    a = ease_io(seg(t, T_LOCK - 0.2, T_LOCK + 0.25))
    if a > 0:
        logo = place(full, cam)
        bloom = 1 - seg(t, T_LOCK, 2.4)
        out += logo * a + glow(logo, 7) * (0.15 + 1.2 * bloom) * a + glow(logo, 35) * (0.08 + 0.9 * bloom) * a
        sp = seg(t, 2.0, 2.65)                                  # reflet doré qui balaie
        if 0 < sp < 1:
            bx = -300 + sp * (W + 600)
            band = np.exp(-(((R.gx - bx) + (R.gy - H / 2) * 0.35) / 80) ** 2)[..., None]
            out += logo * band * np.array([1.0, 0.85, 0.55]) * 0.9

    out *= 0.15 + 0.85 * ease_io(seg(t, 0, 0.3))
    return np.clip(out, 0, 255).astype(np.uint8)


# --------------------------------------------------------------- son
def make_audio(path, sr=48000):
    n = int(sr * DUR)
    t = np.arange(n) / sr
    L, Rr = np.zeros(n), np.zeros(n)

    # pluie de paillettes : petites notes cristallines de plus en plus denses
    scale = [1046.5, 1174.7, 1318.5, 1568.0, 1760.0, 2093.0, 2349.3, 2637.0, 3136.0]
    tt0 = 0.1
    while tt0 < T_LOCK:
        dens = 6 + 50 * (tt0 / T_LOCK) ** 2
        f = rng.choice(scale) * rng.choice([1, 2], p=[0.8, 0.2])
        i0 = int(tt0 * sr); m = int(0.35 * sr)
        tl = np.arange(min(m, n - i0)) / sr
        g = np.sin(2 * np.pi * f * tl) * np.exp(-tl / 0.08) * rng.uniform(0.02, 0.06)
        pan = rng.uniform(0, 1)
        L[i0:i0 + len(g)] += g * (1 - pan); Rr[i0:i0 + len(g)] += g * pan
        tt0 += rng.exponential(1 / dens)

    # souffle doux qui monte + basse qui gonfle vers le verrouillage
    nz = rng.standard_normal(n)
    lp, air = 0.0, np.zeros(n)
    for j in range(n):
        lp += (0.01 + 0.12 * min(t[j] / T_LOCK, 1)) * (nz[j] - lp)
        air[j] = lp
    air *= np.clip(t / T_LOCK, 0, 1) ** 2 * (t < T_LOCK + 0.02) * 0.5
    rise = np.clip((t - 0.5) / (T_LOCK - 0.5), 0, 1) * (t < T_LOCK)
    sub = np.sin(2 * np.pi * np.cumsum(40 + 60 * rise ** 2) / sr) * rise ** 2 * 0.3

    # verrouillage : impact rond + accord de cloches
    tt = np.clip(t - T_LOCK, 0, None)
    on = t >= T_LOCK
    ph = 2 * np.pi * np.cumsum(42 + 90 * np.exp(-tt * 14)) / sr
    boom = np.sin(ph) * np.exp(-tt / 0.7) * on * 0.85
    bells = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-tt / d)
                for f, a, d in [(587.3, 0.10, 1.2), (880, 0.08, 1.0), (1174.7, 0.06, 0.8),
                                (1480, 0.04, 0.6), (2349, 0.03, 0.4)]) * on
    pad = sum(np.sin(2 * np.pi * f * t + q) for q, f in enumerate([73.4, 146.8, 220, 293.7, 370]))
    pad *= np.clip(tt / 0.3, 0, 1) * np.clip((DUR - t) / 0.7, 0, 1) * on * 0.06
    shim = sum(np.sin(2 * np.pi * f * t) for f in [2093, 2637, 3136, 4186]) * np.exp(-((t - 2.3) / 0.25) ** 2) * 0.02

    common = air + sub + boom + bells + pad + shim
    st = np.stack([L + common, Rr + common], 1)
    rev = st.copy()
    for d, g in [(0.031, 0.4), (0.057, 0.33), (0.083, 0.27), (0.127, 0.22), (0.181, 0.16), (0.263, 0.11), (0.37, 0.07)]:
        k = int(d * sr)
        rev[k:] += st[:-k][:, ::-1] * g        # échos croisés : effet d'espace
    rev *= np.clip((DUR - t) / 0.25, 0, 1)[:, None]
    rev = rev / np.abs(rev).max() * 0.89
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((rev * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    wav = OUT.with_name("_audio_particules.wav")
    make_audio(wav)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); ff.wait()
    wav.unlink()
    print("OK ->", OUT)
