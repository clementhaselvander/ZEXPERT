"""Remplace le QR « appeler Vincent » et ajoute un QR sur la carte Z'EXPERT."""
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT, QR_A, QR_B, FONT = sys.argv[1:6]
W, H, FPS = 1920, 1080, 30
S = 3  # suréchantillonnage du rendu de la carte

NAVY_TXT = (19, 38, 49)
QR_DARK = (13, 18, 31)


def qr_modules(path):
    """Renvoie la matrice booléenne des modules du QR (sans marge blanche)."""
    a = np.asarray(Image.open(path).convert("L")) < 128
    ys, xs = np.where(a)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    # taille d'un module = longueur du premier trait noir du repère (7 modules)
    run = np.argmin(a[0]) if not a[0].all() else a.shape[1]
    mod = run / 7
    n = int(round(a.shape[0] / mod))
    c = (np.arange(n) + 0.5) * mod
    return a[c.astype(int)][:, c.astype(int)]


def make_card(qr_path, line2):
    """Carte blanche arrondie 300x353 identique à l'originale, en RGBA."""
    cw, ch, rad = 300 * S, 353 * S, 24 * S
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], rad, fill=(255, 255, 255, 255))
    m = qr_modules(qr_path)
    n = m.shape[0]
    qsz = 224 * S
    px = qsz / n
    x0, y0 = (1508 - 1470) * S, (278 - 240) * S
    for j in range(n):
        for i in range(n):
            if m[j, i]:
                d.rectangle([x0 + round(i * px), y0 + round(j * px),
                             x0 + round((i + 1) * px) - 1, y0 + round((j + 1) * px) - 1], fill=QR_DARK)
    f = ImageFont.truetype(FONT, 23 * S)
    for txt, cap_top in [("SCANNEZ POUR", 531), (line2, 559)]:
        bb = d.textbbox((0, 0), txt, font=f)
        tx = (cw - (bb[2] - bb[0])) / 2 - bb[0]
        # aligne le haut des capitales sur la ligne d'origine
        cap = d.textbbox((0, 0), "H", font=f)[1]
        ty = (cap_top - 240) * S - cap
        d.text((tx, ty), txt, font=f, fill=NAVY_TXT)
    return card.resize((300, 353), Image.LANCZOS)


CARD_A = make_card(QR_A, "NOUS TROUVER")
CARD_B = make_card(QR_B, "NOUS CONTACTER")
CARD_A.save(OUT + ".cardA.png"); CARD_B.save(OUT + ".cardB.png")


def comp(frame, card, x, y, alpha=1.0):
    """Pose la carte (RGBA) sur l'image numpy, coin haut-gauche (x, y)."""
    c = np.asarray(card).astype(np.float32)
    h, w = c.shape[:2]
    a = c[..., 3:4] / 255 * alpha
    reg = frame[y:y + h, x:x + w].astype(np.float32)
    frame[y:y + h, x:x + w] = (reg * (1 - a) + c[..., :3] * a).astype(np.uint8)


# --- scène 1 : « APPELLE VINCENT ! » -----------------------------------
A_FIRST, A_LAST = 1140, 1268
A_STABLE = 1158   # à partir d'ici le cadre est posé (taille 1, opaque)
REF_IDX = 1240
CX, CY = 1619.5, 426.0
TOP = 250
OLD = None  # cadre d'origine, opaque, capturé sur une image stable (1240)
MASK = np.asarray(CARD_A)[..., 3].astype(np.float32) / 255
NEW_RGB = np.asarray(CARD_A)[..., :3].astype(np.float32)


def measure(frame):
    L = frame[int(CY)].astype(np.float32).mean(1)
    lbg = np.median(L[1380:1420])
    lpk = np.percentile(L[1440:1800], 95)
    if lpk - lbg < 12:
        return 0.0, 1.0
    thr = (lbg + lpk) / 2
    xs = np.where(L[1380:1620] > thr)[0]
    if not len(xs):
        return 0.0, 1.0
    xl = 1380 + xs[0] - 0.5
    sc = (CX - xl) / 150
    a = float(np.clip((lpk - lbg) / (255 - lbg), 0, 1))
    return a, sc


def scaled(img, sc):
    """Image 300x353 mise à l'échelle sc autour du centre, posée dans la zone (x, y)."""
    w, h = max(2, int(round(300 * sc))), max(2, int(round(353 * sc)))
    x, y = int(round(CX - w / 2)), int(round(CY - h / 2))
    return np.asarray(Image.fromarray(img).resize((w, h), Image.LANCZOS)).astype(np.float32), x, y


def scene_a(frame, idx):
    global OLD
    if idx >= A_STABLE:
        # cadre posé : on remplace seulement les pixels encore identiques à l'image de
        # référence (pendant le balayage jaune/bleu, le reste est déjà recouvert)
        sl = (slice(TOP, TOP + 353), slice(1470, 1770))
        reg = frame[sl].astype(np.float32)
        keep = (np.abs(reg - OLD.astype(np.float32)).mean(2) < 40).astype(np.float32)
        dark = OLD.mean(2) < 100                      # modules noirs de l'ancien QR
        if keep[dark].mean() < 0.3:                   # cadre recouvert : rien à faire
            return
        keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32) / 255
        m = (MASK * keep)[..., None]
        frame[sl] = (reg * (1 - m) + NEW_RGB * m).astype(np.uint8)
        return
    a, sc = measure(frame)
    if a < 0.03 or not (0.3 < sc < 1.1):
        return
    # en animation : on recouvre entièrement l'ancien cadre
    new, x, y = scaled(NEW_RGB.astype(np.uint8), sc)
    m8 = Image.fromarray((MASK * 255).astype(np.uint8)).resize(new.shape[1::-1], Image.LANCZOS)
    m = np.asarray(m8).astype(np.float32)[..., None] / 255
    cover = np.asarray(m8.filter(ImageFilter.MaxFilter(5))).astype(np.float32)[..., None] / 255
    h, w = new.shape[:2]
    p = 14  # fond estimé : médiane d'une bande juste autour du cadre
    big = frame[y - p:y + h + p, x - p:x + w + p].astype(np.float32)
    band = np.concatenate([big[:p // 2].reshape(-1, 3), big[-p // 2:].reshape(-1, 3),
                           big[:, :p // 2].reshape(-1, 3), big[:, -p // 2:].reshape(-1, 3)])
    bgc = np.median(band, 0)
    reg = frame[y:y + h, x:x + w].astype(np.float32)
    under = reg * (1 - cover) + bgc * cover            # ancien cadre effacé
    frame[y:y + h, x:x + w] = np.clip(under * (1 - a * m) + new * a * m, 0, 255).astype(np.uint8)


# --- scène 2 : carte Z'EXPERT (images 1326 → 1409) ----------------------
B_FIRST, B_LAST = 1298, 1350
B_SCALE, B_CX, B_CY = 0.85, 1700, 862


def ease_pop(k):
    """0 → 1 avec léger dépassement, comme l'apparition du cadre d'origine."""
    if k >= 1:
        return 1.0
    return 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2


SHADOW = None


def scene_b(frame, idx):
    global SHADOW
    k = (idx - B_FIRST) / 11
    s = B_SCALE * (0.6 + 0.4 * ease_pop(min(k, 1)))
    a = float(np.clip(k / 0.6, 0, 1))
    w, h = int(round(300 * s)), int(round(353 * s))
    card = CARD_B.resize((w, h), Image.LANCZOS)
    # ombre portée douce
    pad = 40
    sh = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + w, pad + h], int(24 * s), fill=255)
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(16))).astype(np.float32)[..., None] / 255 * 0.35 * a
    x, y = int(round(B_CX - w / 2)), int(round(B_CY - h / 2))
    sx, sy = x - pad, y - pad + 10
    reg = frame[sy:sy + sh.shape[0], sx:sx + sh.shape[1]].astype(np.float32)
    frame[sy:sy + sh.shape[0], sx:sx + sh.shape[1]] = (reg * (1 - sh)).astype(np.uint8)
    comp(frame, card, x, y, a)


# --- traitement image par image ----------------------------------------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
bg, idx, pending = None, 0, []
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if idx == REF_IDX:
        OLD = fr[TOP:TOP + 353, 1470:1770].copy()
    if A_FIRST <= idx <= A_LAST:
        pending.append((idx, fr))
        if idx < A_LAST:
            idx += 1
            continue
        for j, f in pending:
            scene_a(f, j)
            enc.stdin.write(f.tobytes())
        pending = []
        idx += 1
        continue
    if B_FIRST <= idx <= B_LAST:
        scene_b(fr, idx)
    enc.stdin.write(fr.tobytes())
    idx += 1
enc.stdin.close(); enc.wait()
print("images :", idx)
