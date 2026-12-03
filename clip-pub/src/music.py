# Nappe musicale douce et "premium" de 45 s, synthétisée (libre de droits).
# Usage : python3 music.py musique.wav
import sys, wave
import numpy as np

SR = 44100
DUR = 45.0
N = int(SR * DUR)
t = np.arange(N) / SR

def hz(m):  # note MIDI -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)

# Progression (≈ 76 bpm, accords longs) calée sur les scènes
# (début, fin, notes MIDI)
chords = [
    (0.0,  5.6,  [45, 57, 60, 64, 67]),   # Am9-ish   : Nancy
    (5.6,  12.0, [41, 53, 57, 60, 64]),   # Fmaj7     : problèmes
    (12.0, 16.2, [43, 55, 59, 62, 67]),   # G         : révélation
    (16.2, 25.2, [48, 55, 60, 64, 71]),   # Cmaj7     : méthode
    (25.2, 32.2, [41, 57, 60, 65, 69]),   # F/A       : chiffres
    (32.2, 38.2, [45, 57, 60, 64, 72]),   # Am        : avis
    (38.2, 45.0, [48, 55, 64, 67, 72]),   # C (add9)  : CTA
]

out = np.zeros(N)
for a, b, notes in chords:
    i0, i1 = int(a * SR), int(min(b + 1.5, DUR) * SR)   # 1.5 s de traîne
    seg = t[i0:i1] - a
    L = b - a
    env = np.clip(seg / 1.2, 0, 1) * np.clip((L + 1.5 - seg) / 2.0, 0, 1)
    env = env ** 1.5
    for k, m in enumerate(notes):
        f = hz(m)
        amp = 0.16 if k == 0 else 0.09
        det = 1 + 0.0025 * np.sin(2 * np.pi * 0.13 * seg + k)
        tone = (np.sin(2 * np.pi * f * det * seg)
                + 0.30 * np.sin(2 * np.pi * 2 * f * seg + 0.4)
                + 0.10 * np.sin(2 * np.pi * 3 * f * seg + 1.1))
        trem = 0.85 + 0.15 * np.sin(2 * np.pi * (0.21 + 0.05 * k) * seg)
        out[i0:i1] += amp * env * tone * trem

# Petites notes de piano/cloche sur les temps forts (arpège)
def bell(at, m, v=0.10):
    i0 = int(at * SR)
    if i0 >= N: return
    seg = t[i0:] - at
    f = hz(m)
    e = np.exp(-seg * 2.2)
    out[i0:] += v * e * (np.sin(2*np.pi*f*seg) + 0.4*np.sin(2*np.pi*2.01*f*seg) + 0.15*np.sin(2*np.pi*3.98*f*seg))

beat = 60 / 76
for a, b, notes in chords[3:]:
    arp = notes[2:] + [notes[-1] + 12]
    x, j = a + 0.2, 0
    while x < b - 0.3:
        bell(x, arp[j % len(arp)] + 12, 0.045)
        x += beat; j += 1
for at, m in [(14.0, 79), (14.35, 84), (38.3, 76), (38.6, 79), (38.9, 84)]:  # apparitions du logo
    bell(at, m, 0.09)

# Réverb simple (lignes de retard en peigne)
rev = np.zeros(N)
for d, g in [(0.031, .45), (0.047, .40), (0.071, .35), (0.113, .30), (0.173, .22), (0.257, .15)]:
    k = int(d * SR)
    rev[k:] += g * out[:-k]
out = 0.75 * out + 0.45 * rev

# Fondu de fin et normalisation
fade = np.clip((DUR - t) / 3.0, 0, 1)
out *= fade * np.clip(t / 0.8, 0, 1)
out /= np.max(np.abs(out)) + 1e-9
out *= 0.7
pcm = (out * 32767).astype(np.int16)
stereo = np.stack([pcm, np.roll(pcm, 220)], axis=1)   # léger élargissement stéréo

with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'musique.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(stereo.tobytes())
print('ok')
