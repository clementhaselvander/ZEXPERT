# Étalonnage progressif du plongeon satellite vers les couleurs du plan drone (moyenne / écart-type par canal).
# Usage : python3 grade_plonge.py dossier_images image_drone.png   (images modifiées sur place)
import sys, os, glob, numpy as np
from PIL import Image
D, REF = sys.argv[1], sys.argv[2]
T0, TCUT, FPS = 3.8, 7.8333, 30
def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
files = sorted(glob.glob(os.path.join(D, '*.jpg')))
st = lambda a: (a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0))
mt, sd_t = st(np.asarray(Image.open(REF).convert('RGB'), np.float32)[600:])   # sol + façades du plan drone
ms, sd_s = st(np.asarray(Image.open(files[-1]).convert('RGB'), np.float32))
for j, f in enumerate(files):
    w = 0.85 * smooth((T0 + j / FPS - 5.6) / (TCUT - 5.6))
    if w <= 0: continue
    a = np.asarray(Image.open(f).convert('RGB'), np.float32)
    b = (a - ms) / sd_s * sd_t + mt
    Image.fromarray(np.clip(a + w * (b - a), 0, 255).astype(np.uint8)).save(f, quality=94)
print('étalonné', len(files))
