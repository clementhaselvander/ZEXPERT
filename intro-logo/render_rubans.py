"""Variante « rubans de lumière » : 3 s, 1920x1080, 60 i/s, son généré.

Des traînées bleues, blanches et dorées filent vers le centre et forment HVD,
flash, puis deux rubans dessinent les arcs et le reste du logo apparaît.
Usage : python3 render_rubans.py  -> hvd-web-outro-rubans.mp4
"""
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import render as R  # calques du logo, fond, outils communs

W, H, FPS, DUR, N = R.W, R.H, R.FPS, R.DUR, R.N
OUT = Path(__file__).parent / "hvd-web-outro-rubans.mp4"
seg, ease_out, ease_io, glow, place = R.seg, R.ease_out, R.ease_io, R.glow, R.place

T_IMPACT = 1.0
rng = np.random.default_rng(11)

# --------------------------------------------------------------- rubans
# cibles : points pris dans les lettres HVD, convertis en coordonnées écran
py_, px_ = np.where((R.layers["hvd"].sum(2) > 300))
pick = rng.choice(len(px_), 90, replace=False)
targets = np.c_[px_[pick] + R.OX, py_[pick] + R.OY].astype(float)

PALETTE = [np.array(c, float) for c in
           [(255, 255, 255), (230, 185, 90), (212, 165, 70), (110, 165, 255), (60, 110, 230)]]
WEIGHTS = [0.25, 0.2, 0.15, 0.22, 0.18]
ribbons = []
for q in targets:
    a = rng.uniform(0, 2 * np.pi)
    start = np.array([W / 2, H / 2]) + 1500 * np.array([np.cos(a), np.sin(a)])
    mid = (start + q) / 2
    perp = np.array([-np.sin(a), np.cos(a)])
    ctrl = mid + perp * rng.uniform(250, 600) * rng.choice([-1, 1])  # trajectoire courbe
    ta = T_IMPACT - rng.uniform(0.0, 0.18)
    ribbons.append(dict(p0=start, p1=ctrl, p2=q, ta=ta, ts=ta - rng.uniform(0.55, 0.8),
                        col=PALETTE[rng.choice(5, p=WEIGHTS)], w=rng.uniform(2, 6),
                        trail=rng.uniform(0.25, 0.45)))


def bez(r, u):
    u = np.asarray(u)[..., None]
    return (1 - u) ** 2 * r["p0"] + 2 * (1 - u) * u * r["p1"] + u ** 2 * r["p2"]


def draw_ribbons(t):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for r in ribbons:
        if t < r["ts"]:
            continue
        u = seg(t, r["ts"], r["ta"]) ** 1.6            # accélère vers le centre
        fade = 1.0 - seg(t, r["ta"], r["ta"] + 0.12)   # s'éteint à l'arrivée
        if fade <= 0:
            continue
        us = np.linspace(max(0, u - r["trail"]), u, 18)
        pts = bez(r, us)
        for k in range(len(pts) - 1):
            f = (k + 1) / (len(pts) - 1)               # 0 = queue, 1 = tête
            c = tuple(int(v) for v in r["col"] * f ** 1.5 * fade)
            d.line([tuple(pts[k]), tuple(pts[k + 1])], fill=c, width=max(1, int(r["w"] * (0.3 + 0.7 * f))))
        hx, hy = pts[-1]
        rad = r["w"] * 0.9
        d.ellipse([hx - rad, hy - rad, hx + rad, hy + rad], fill=tuple(int(255 * fade) for _ in range(3)))
    return np.asarray(img).astype(np.float32)


# --------------------------------------------------------------- images
def frame(i):
    t = i / FPS
    cam = 1.0 + 0.03 * ease_io(seg(t, T_IMPACT, DUR))
    out = R.background.copy()

    # rubans + lueur qui grandit à l'approche du centre
    rb = draw_ribbons(t)
    if rb.any():
        out += rb + glow(rb, 5) * 1.3 + glow(rb, 22) * 1.0
    build = seg(t, 0.4, T_IMPACT) ** 2 * (1 - 0.75 * seg(t, T_IMPACT, 1.8))
    flash = np.exp(-((t - T_IMPACT) / 0.08) ** 2) + 0.3 * np.exp(-max(t - T_IMPACT, 0) / 0.45) * (t > T_IMPACT)
    out += R.halo * (np.array([90, 140, 255]) * 0.45 * build + 255 * 0.6 * flash)

    # HVD : naît du flash, léger recul 1.12 → 1.0
    if t >= T_IMPACT - 0.04:
        k = ease_out(seg(t, T_IMPACT - 0.04, 1.9))
        s = (1.12 - 0.12 * k) * cam
        a = seg(t, T_IMPACT - 0.04, T_IMPACT + 0.06)
        hvd = place(R.layers["hvd"], s, R.HVD_C,
                    dx=(cam - 1) * (R.HVD_C[0] - R.CONTENT_CX), dy=(cam - 1) * (R.HVD_C[1] - R.CONTENT_CY))
        bloom = 1.0 - seg(t, T_IMPACT, 1.8)
        out += hvd * a + glow(hvd, 8) * (0.3 + 1.6 * bloom) * a + glow(hvd, 40) * (0.2 + 1.3 * bloom) * a

    # arcs dessinés par deux rubans (1.05 → 1.65 s), sens inverse de la v1
    p = ease_io(seg(t, 1.05, 1.65)) * 1.08
    if p > 0:
        prog = 1 - R.arc_prog                           # part du haut à droite
        reveal = np.clip((p - prog) / 0.04, 0, 1)
        head = np.exp(-((prog - p) / 0.03) ** 2) * (p < 1.07)
        arc_l = place(R.layers["arc"] * reveal[..., None], cam)
        head_l = place(R.layers["arc"] * head[..., None] * 2.4, cam)
        out += arc_l + glow(arc_l, 12) * 0.25 + glow(head_l, 9) * 1.8 + glow(head_l, 28) * 1.3

    # WEB, filet doré, slogan
    a = ease_out(seg(t, 1.45, 1.85))
    if a > 0:
        out += place(R.layers["web"], cam, dy=22 * (1 - a)) * a
    a = ease_out(seg(t, 1.65, 2.05))
    if a > 0:
        lm = (np.abs(R.xx - 731) <= a * 205)[..., None]
        ln = place(R.layers["line"] * lm, cam)
        out += ln + glow(ln, 6) * 0.8
    a = ease_out(seg(t, 1.90, 2.35))
    if a > 0:
        out += place(R.layers["tag"], cam, dy=14 * (1 - a)) * a

    out *= 0.2 + 0.8 * ease_io(seg(t, 0, 0.2))
    return np.clip(out, 0, 255).astype(np.uint8)


# --------------------------------------------------------------- son
def lowpass(x, alphas):
    y, lp = np.zeros_like(x), 0.0
    for i in range(len(x)):
        lp += alphas[i] * (x[i] - lp)
        y[i] = lp
    return y


def make_audio(path, sr=48000):
    n = int(sr * DUR)
    t = np.arange(n) / sr
    L, Rr = np.zeros(n), np.zeros(n)

    # passages de rubans : souffles qui accélèrent, gauche/droite alternés
    for j, (t0, t1) in enumerate([(0.15, 0.75), (0.35, 0.9), (0.5, 0.97), (0.62, 1.0)]):
        e = np.clip((t - t0) / (t1 - t0), 0, 1) ** 2.5 * (t < t1 + 0.03)
        nz = rng.standard_normal(n)
        sw = lowpass(nz, 0.01 + 0.3 * np.clip((t - t0) / (t1 - t0), 0, 1)) * e * (0.6 + 0.15 * j)
        pan = (j % 2) * 0.6 + 0.2
        L += sw * (1 - pan); Rr += sw * pan

    # aspiration grave qui monte vers l'impact
    rise = np.clip((t - 0.4) / 0.6, 0, 1) * (t < T_IMPACT)
    ph = 2 * np.pi * np.cumsum(45 + 90 * rise ** 2) / sr
    sub = np.sin(ph) * rise ** 2 * 0.35

    # impact « DUM » + craquement
    tt = np.clip(t - T_IMPACT, 0, None)
    f = 38 + 110 * np.exp(-tt * 16)
    ph2 = 2 * np.pi * np.cumsum(f) / sr
    boom = (np.sin(ph2) + 0.3 * np.sin(2 * ph2)) * np.exp(-tt / 0.8) * (t >= T_IMPACT)
    crack = rng.standard_normal(n) * np.exp(-tt / 0.04) * (t >= T_IMPACT) * 0.3

    # swoosh des arcs (1.05 → 1.65 s), de droite à gauche
    e = np.sin(np.pi * np.clip((t - 1.05) / 0.6, 0, 1)) ** 2
    arcs = lowpass(rng.standard_normal(n), 0.05 + 0.15 * e) * e * 0.5
    pan = np.clip((t - 1.05) / 0.6, 0, 1)

    # nappe lumineuse + scintillement
    pad = sum(np.sin(2 * np.pi * fq * t + k) for k, fq in enumerate([73.4, 110, 146.8, 220, 277.2]))
    pad_env = np.clip((t - T_IMPACT) / 0.3, 0, 1) * np.clip((DUR - t) / 0.8, 0, 1)
    shim = sum(np.sin(2 * np.pi * fq * t) for fq in [1760, 2093, 2637, 3136])
    shim_env = np.exp(-((t - 1.95) / 0.25) ** 2)

    common = sub + boom + crack + pad * pad_env * 0.07 + shim * shim_env * 0.02
    L += common + arcs * (1 - pan * 0.7)
    Rr += common + arcs * (0.3 + pan * 0.7)

    st = np.stack([L, Rr], 1)
    rev = st.copy()
    for d, g in [(0.029, 0.35), (0.053, 0.3), (0.079, 0.25), (0.121, 0.2), (0.173, 0.14), (0.251, 0.1)]:
        k = int(d * sr)
        rev[k:] += st[:-k] * g
    rev *= np.clip((DUR - t) / 0.25, 0, 1)[:, None]
    rev = rev / np.abs(rev).max() * 0.89
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((rev * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    wav = OUT.with_name("_audio_rubans.wav")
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
