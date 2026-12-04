"""Animation de fin de spot HVD Web : 3 s, 1920x1080, 60 i/s, son généré.

Usage : python3 render.py logo-source.jpg  -> hvd-web-outro.mp4
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "logo-source.jpg")
OUT = HERE / "hvd-web-outro.mp4"
W, H, FPS, DUR = 1920, 1080, 60, 3.0
N = int(FPS * DUR)

# ---------------------------------------------------------------- calques
src = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
BG = src[20, 20].copy()                       # bleu nuit du logo
diff = np.clip(src - BG, 0, None)             # ce qui est plus clair que le fond
diff[diff.sum(2) < 18] = 0                     # nettoie le bruit JPEG
sh, sw = diff.shape[:2]
yy, xx = np.mgrid[0:sh, 0:sw]


def box(x0, x1, y0, y1):
    return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)


m_hvd = box(272, 1152, 375, 672)
m_web = box(520, 850, 700, 790)
m_line = box(528, 934, 798, 812)
m_tag = box(305, 1097, 832, 916)
m_arc = ~(m_hvd | m_web | m_line | m_tag)
layers = {k: diff * m[..., None] for k, m in
          dict(hvd=m_hvd, web=m_web, line=m_line, tag=m_tag, arc=m_arc).items()}

# géométrie des arcs : cercle ajusté par moindres carrés
ay, ax = np.where((diff.sum(2) > 150) & m_arc)
A = np.c_[2 * ax, 2 * ay, np.ones_like(ax)]
cx, cy, c = np.linalg.lstsq(A, ax ** 2 + ay ** 2, rcond=None)[0]
ang = np.degrees(np.arctan2(yy - cy, xx - cx))  # angle polaire
ang = (ang - (-60)) % 360                        # 0 = bout en haut à droite
a_arc = ang[(diff.sum(2) > 150) & m_arc]
A0, A1 = a_arc.min(), a_arc.max()
arc_prog = np.clip((ang - A0) / (A1 - A0), 0, 1)  # 0 → 1 le long du tracé

# placement : contenu du logo centré dans le cadre 16:9
CONTENT_CX, CONTENT_CY = 622, 612
OX, OY = W / 2 - CONTENT_CX, H / 2 - CONTENT_CY

# fond : bleu nuit + vignettage + halo central
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((gx - W / 2) / (W * 0.62)) ** 2 + ((gy - H / 2) / (H * 0.75)) ** 2)
vign = np.clip(1.15 - 0.75 * r ** 1.6, 0.25, 1.15)
background = BG[None, None, :] * vign[..., None]
halo = np.exp(-(((gx - W / 2) / 520) ** 2 + ((gy - H / 2) / 300) ** 2))[..., None]
GOLD = np.array([212, 165, 70], np.float32)


# --------------------------------------------------------------- outils
def ease_out(t):  return 1 - (1 - t) ** 3
def ease_io(t):   return t * t * (3 - 2 * t)
def seg(t, a, b): return float(np.clip((t - a) / (b - a), 0, 1))


def place(layer, scale, cxy=(CONTENT_CX, CONTENT_CY), dy=0.0, dx=0.0):
    """Met à l'échelle le calque autour de cxy et le pose dans le cadre."""
    img = Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8))
    sw2, sh2 = int(sw * scale), int(sh * scale)
    img = img.resize((sw2, sh2), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H))
    px = int(round(W / 2 - cxy[0] * scale + (cxy[0] - CONTENT_CX) + dx))
    py = int(round(H / 2 - cxy[1] * scale + (cxy[1] - CONTENT_CY) + dy))
    canvas.paste(img, (px, py))
    return np.asarray(canvas).astype(np.float32)


def glow(img, radius):
    return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
                      .filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)


HVD_C = (711, 523)  # centre des lettres HVD


# --------------------------------------------------------------- images
def frame(i):
    t = i / FPS
    cam = 1.0 + 0.035 * ease_io(seg(t, 0, DUR))        # léger travelling avant
    out = background.copy()

    # 1) tracé des arcs (0.05 → 0.95 s) avec tête lumineuse
    p = ease_io(seg(t, 0.05, 0.95)) * 1.08
    reveal = np.clip((p - arc_prog) / 0.04, 0, 1)
    head = np.exp(-((arc_prog - p) / 0.025) ** 2) * (p < 1.07)
    arc = layers["arc"] * reveal[..., None]
    arc_head = layers["arc"] * head[..., None] * 2.2
    arc_l = place(arc, cam)
    head_l = place(arc_head, cam)
    out += arc_l + glow(head_l, 10) * 1.6 + glow(head_l, 30) * 1.2
    out += glow(arc_l, 14) * 0.25

    # 2) montée de lumière puis flash (0.70 → 1.25 s)
    build = seg(t, 0.55, 1.0) ** 2
    flash = np.exp(-((t - 1.0) / 0.09) ** 2) + 0.35 * np.exp(-max(t - 1.0, 0) / 0.5) * (t > 1.0)
    out += halo * (GOLD * 0.35 * build + 255 * 0.55 * flash)

    # 3) HVD : surgit au flash, zoom qui recule 1.45 → 1.0
    if t >= 0.93:
        k = ease_out(seg(t, 0.93, 2.1))
        s = (1.45 - 0.45 * k) * cam
        a = seg(t, 0.93, 1.05)
        hvd = place(layers["hvd"], s, HVD_C,
                    dx=(cam - 1) * (HVD_C[0] - CONTENT_CX), dy=(cam - 1) * (HVD_C[1] - CONTENT_CY))
        bloom = max(0.0, 1.0 - seg(t, 1.0, 1.9))
        out += hvd * a + glow(hvd, 8) * (0.35 + 1.4 * bloom) * a
        out += glow(hvd, 40) * (0.25 + 1.2 * bloom) * a
        # reflet lumineux qui balaie les lettres (1.9 → 2.5 s)
        sp = seg(t, 1.9, 2.5)
        if 0 < sp < 1:
            band_x = -300 + sp * (W + 600)
            band = np.exp(-(((gx - band_x) + (gy - H / 2) * 0.35) / 70) ** 2)[..., None]
            out += hvd * band * 0.9

    # 4) WEB, filet doré, slogan
    a = ease_out(seg(t, 1.30, 1.75))
    if a > 0:
        out += place(layers["web"], cam, dy=25 * (1 - a)) * a
    a = ease_out(seg(t, 1.55, 2.0))
    if a > 0:
        cx_line = 731
        lm = (np.abs(xx - cx_line) <= a * 205)[..., None]
        ln = place(layers["line"] * lm, cam)
        out += ln + glow(ln, 6) * 0.8
    a = ease_out(seg(t, 1.80, 2.30))
    if a > 0:
        out += place(layers["tag"], cam, dy=15 * (1 - a)) * a

    # fondu d'entrée depuis le noir
    out *= 0.15 + 0.85 * ease_io(seg(t, 0, 0.25))
    return np.clip(out, 0, 255).astype(np.uint8)


# --------------------------------------------------------------- son
def make_audio(path, sr=48000):
    n = int(sr * DUR)
    t = np.arange(n) / sr
    rng = np.random.default_rng(7)
    snd = np.zeros(n)

    # souffle montant (bruit filtré dont la brillance augmente) 0 → 1 s
    noise = rng.standard_normal(n)
    env = np.clip(t / 0.95, 0, 1) ** 2.2 * (t < 1.0)
    y, lp = np.zeros(n), 0.0
    for idx in range(n):
        alpha = 0.02 + 0.25 * min(t[idx] / 1.0, 1.0)
        lp += alpha * (noise[idx] - lp)
        y[idx] = lp
    snd += y * env * 0.9

    def hit(t0, f0, f1, decay, amp):
        tt = np.clip(t - t0, 0, None)
        freq = f1 + (f0 - f1) * np.exp(-tt * 18)
        ph = 2 * np.pi * np.cumsum(freq) / sr
        e = np.exp(-tt / decay) * (t >= t0) * np.clip(tt / 0.004, 0, 1)
        return (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * e * amp

    snd += hit(0.78, 160, 58, 0.18, 0.55)          # « ta »
    snd += hit(1.00, 140, 41, 0.75, 1.0)           # « DUM »
    tt = np.clip(t - 1.0, 0, None)                  # craquement de l'impact
    snd += rng.standard_normal(n) * np.exp(-tt / 0.05) * (t >= 1.0) * 0.35

    # nappe chaude après l'impact (accord ré-la-ré-fa#)
    pad = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate([73.4, 110, 146.8, 185, 220]))
    pad_env = np.clip((t - 1.0) / 0.3, 0, 1) * np.clip((DUR - t) / 0.8, 0, 1)
    snd += pad * pad_env * 0.07

    # scintillement sur le reflet des lettres
    shim = sum(np.sin(2 * np.pi * f * t) for f in [1760, 2217, 2637, 3520])
    snd += shim * np.exp(-((t - 2.15) / 0.18) ** 2) * 0.025

    # réverbération simple (échos amortis)
    rev = snd.copy()
    for d, g in [(0.031, 0.35), (0.047, 0.3), (0.071, 0.25), (0.113, 0.2), (0.167, 0.15), (0.241, 0.1)]:
        k = int(d * sr)
        rev[k:] += snd[:-k] * g
    rev *= np.clip((DUR - t) / 0.25, 0, 1)
    rev = rev / np.abs(rev).max() * 0.89
    stereo = np.stack([rev, np.roll(rev, 37)], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    wav = HERE / "_audio.wav"
    make_audio(wav)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
        if i % 30 == 0:
            print(f"image {i}/{N}", flush=True)
    ff.stdin.close(); ff.wait()
    wav.unlink()
    print("OK ->", OUT)
