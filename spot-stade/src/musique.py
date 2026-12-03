# Musique énergique « stade » (≈ 30 s, 128 bpm), synthétisée : sans droits d'auteur.
# Kick, clap, charleston, basse et accords, avec des impacts sur chaque coupe du montage.
# Usage : python3 musique.py musique.wav [config.json]
import sys, wave
import numpy as np

SR = 44100
import json, os
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[2]))) if len(sys.argv) > 2 else {'cuts': [4.6, 10.0, 15.0, 20.0, 25.0], 'dur': 30.2, 'break': [0, 4.4], 'big': [4.6, 10.0, 15.0, 20.0, 25.0]}
DUR = CFG['dur']
N = int(SR * DUR)
t = np.arange(N) / SR
BPM = 128
B = 60 / BPM
out = np.zeros(N)
rng = np.random.default_rng(7)

def add(at, sig, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    n = min(len(sig), N - i)
    out[i:i + n] += gain * sig[:n]

def kick():
    d = np.arange(int(.35 * SR)) / SR
    f = 50 + 110 * np.exp(-d * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-d * 9)

def clap():
    d = np.arange(int(.25 * SR)) / SR
    n = rng.standard_normal(len(d))
    n = np.convolve(n, [1, -0.9], 'same')
    return n * np.exp(-d * 22) * 0.5

def hat():
    d = np.arange(int(.06 * SR)) / SR
    n = np.diff(rng.standard_normal(len(d) + 1))
    return n * np.exp(-d * 70) * 0.25

def hz(m): return 440 * 2 ** ((m - 69) / 12)

def saw(f, d, bright=8):
    x = np.zeros_like(d)
    for k in range(1, bright + 1):
        x += np.sin(2 * np.pi * k * f * d) / k
    return x

def impact():  # gros « boum » + souffle sur les coupes
    d = np.arange(int(1.4 * SR)) / SR
    f = 35 + 80 * np.exp(-d * 8)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-d * 3)
    noise = rng.standard_normal(len(d)) * np.exp(-d * 6) * 0.25
    return boom + noise

def riser(length):
    d = np.arange(int(length * SR)) / SR
    n = rng.standard_normal(len(d))
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1800 * (d / length) ** 2) / SR)
    env = (d / length) ** 2
    return (0.25 * n + 0.3 * sweep) * env

# Progression : Am – F – C – G (accords d'une mesure)
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
bar = 4 * B
nbars = int(DUR / bar) + 1

for b in range(nbars):
    t0 = b * bar
    root, chord = prog[b % 4]
    intro = CFG['break'][0] <= t0 + 0.01 < CFG['break'][1]   # break : accords seuls
    outro = t0 > DUR - 4.2
    for k in range(4):
        tb = t0 + k * B
        intro = CFG['break'][0] <= tb + 0.01 < CFG['break'][1]
        add(tb, kick(), 0.9 if not intro else 0.5)
        if not intro and k in (1, 3): add(tb, clap(), 0.7)
        if not intro:
            add(tb + B / 2, hat(), 1.0); add(tb + B / 4 * 3, hat(), 0.5)
        # basse en croches décalées
        if not intro:
            for h in (0.5, ):
                d = np.arange(int(B / 2 * SR)) / SR
                add(tb + h * B, saw(hz(root - 24), d, 5) * np.exp(-d * 6), 0.32)
    # accords (stabs sur les contretemps ou nappe pendant le break)
    intro = CFG['break'][0] <= t0 + 0.01 < CFG['break'][1]
    if intro or outro:
        d = np.arange(int(bar * SR)) / SR
        env = np.clip(d / .3, 0, 1) * np.clip((bar - d) / .3, 0, 1)
        sig = sum(saw(hz(m), d, 6) for m in chord) * env
        add(t0, sig, 0.05)
    else:
        for k in range(8):
            if k % 2 == 1:
                d = np.arange(int(B / 2.5 * SR)) / SR
                sig = sum(saw(hz(m + 12), d, 6) for m in chord) * np.exp(-d * 10)
                add(t0 + k * B / 2, sig, 0.07)

# Impacts sur les coupes et montées avant
for c in CFG['big']:
    add(c - 1.2, riser(1.2), 0.5)
    add(c, impact(), 0.7)
for c in CFG['cuts']:
    if c not in CFG['big']: add(c, impact()[:int(.4*SR)], 0.25)

# Simple réverb
rev = np.zeros(N)
for dl, g in [(0.029, .3), (0.053, .25), (0.089, .2), (0.137, .14)]:
    k = int(dl * SR); rev[k:] += g * out[:-k]
out = out + 0.5 * rev

# Compression douce + fondu final
out = np.tanh(out * 1.4)
out *= np.clip((DUR - t) / 1.2, 0, 1)
out /= np.max(np.abs(out)) + 1e-9
out *= 0.89
pcm = (out * 32767).astype(np.int16)
st = np.stack([pcm, np.roll(pcm, 180)], 1)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'musique.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('ok')
