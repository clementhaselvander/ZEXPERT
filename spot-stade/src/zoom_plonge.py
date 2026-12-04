# Zoom « vue de l'espace → place Stanislas » à partir de vraies images satellites libres.
#   - globe et grandes échelles : Sentinel-2 cloudless 2016 by EOX IT Services GmbH
#     (Contains modified Copernicus Sentinel data 2016), licence CC BY 4.0, usage commercial autorisé.
#   - Nancy et la place : orthophotos IGN (Géoplateforme), Licence Ouverte Etalab 2.0.
# Rendu image par image (projection orthographique d'un globe qui devient une vue verticale),
# zoom logarithmique continu, fondu entre niveaux de tuiles. Sortie : dossier de JPEG 1920x1080 à 30 i/s.
# v12 (zoom_plonge.py) : segment final seulement, avec rotation, bascule et accélération.
# Usage : python3 zoom_plonge.py dossier_sortie [cache_tuiles]
import sys, os, io, math, ssl, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image

OUT = sys.argv[1]; CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, '_tuiles')
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
W, H, FPS, DUR = 1920, 1080, 30, float(os.environ.get('ZOOM_DUR', '9.5'))
R = 6371000.0
LAT_T, LON_T = 48.69353, 6.18322          # centre de la place Stanislas
S0 = 250.0                                 # rayon du globe à la 1re image (px)
S1 = 7.0 * R                               # 7 px par mètre à la fin (la place remplit l'écran)
EOX = 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'
IGN = ('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS'
       '&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&FORMAT=image/jpeg')
ZMIN, ZIGN, ZMAX = 5, 14, 19               # EOX de 5 à 13, IGN de 14 à 19
CTX = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE', '/root/.ccr/ca-bundle.crt')
                                 if os.path.exists('/root/.ccr/ca-bundle.crt') else None)

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return path
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'zoom-video-render/1.0'})
            data = urllib.request.urlopen(req, timeout=60, context=CTX).read()
            open(path, 'wb').write(data); return path
        except Exception as e: err = e
    raise RuntimeError(f'{url}: {err}')

def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease_log(x):  # départ doux (on voit le globe), accélération, arrivée douce
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x ** 1.15)

# ---- v12 : seul le segment « Nancy → place » est rendu, calé sur le montage final (3,8 s → 7,83 s) ----
T0, TCUT = 3.8, 7.8333                     # début du segment (fondu depuis le zoom IA) et coupe sur le temps fort
NSEG = int(round((TCUT - T0) * FPS))       # 121 images
L0, SL0 = 10.977, 2.08                     # échelle (log) et vitesse de zoom du zoom v11 au même instant (raccord)
L1, SL1 = math.log(10.0 * R), 3.0          # fin : 10 px/m, et le zoom ACCÉLÈRE jusqu'à la coupe (plongeon)
PSI1 = -25.0                               # cap final : on regarde vers le nord-ouest, l'axe hôtel de ville → statue → arc Héré
TILT1 = 30.0                               # bascule finale de la caméra (0 = vue verticale)
ANCHOR1 = (902 - W / 2, 730 - H / 2)       # position de la statue dans la 1re image du plan drone
FOC = 1500.0

def camera(j):                             # j : n° d'image (fractionnaire) dans le segment
    t = j / FPS; h = TCUT - T0; u = min(max(t / h, 0.0), 1.0)
    h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
    logS = h00 * L0 + h10 * SL0 * h + h01 * L1 + h11 * SL1 * h
    tf = T0 + t
    psi = PSI1 * smooth((tf - T0) / (TCUT - T0))
    tilt = TILT1 * smooth((tf - 6.2) / (TCUT - 6.2))
    k = smooth((tf - 6.3) / (TCUT - 6.3))
    return math.exp(logS), LAT_T, LON_T, psi, tilt, (ANCHOR1[0] * k, ANCHOR1[1] * k)

def view(u, v, psi, tilt, anc):            # écran → coordonnées « vue verticale nord en haut »
    u = u - anc[0]; v = v - anc[1]
    th = math.radians(tilt); den = v * math.sin(th) + FOC * math.cos(th)
    up = u * FOC / den; vp = (v * math.cos(th) - FOC * math.sin(th)) * FOC / den + FOC * math.tan(th)
    p = math.radians(psi)
    return math.cos(p) * up - math.sin(p) * vp, math.sin(p) * up + math.cos(p) * vp

# ---------- grille écran et projection orthographique inverse ----------
uu, vv = np.meshgrid(np.arange(W) - W / 2 + 0.5, np.arange(H) - H / 2 + 0.5)
def inv_ortho(S, lat0, lon0, u=uu, v=vv):
    x, y = u / S, -v / S
    rho = np.sqrt(x * x + y * y); inside = rho < 1.0
    c = np.arcsin(np.clip(rho, 0, 1)); sc, cc = np.sin(c), np.cos(c)
    p0, l0 = math.radians(lat0), math.radians(lon0)
    with np.errstate(invalid='ignore', divide='ignore'):
        lat = np.arcsin(np.clip(cc * math.sin(p0) + np.where(rho > 0, y * sc * math.cos(p0) / rho, 0), -1, 1))
        lon = l0 + np.arctan2(x * sc, rho * cc * math.cos(p0) - y * sc * math.sin(p0))
    lon = (np.degrees(lon) + 180) % 360 - 180
    return np.degrees(lat), lon, inside, rho

def merc_px(lat, lon, z):
    n = 256 * 2 ** z
    la = np.radians(np.clip(lat, -85.05, 85.05))
    return (lon + 180) / 360 * n, (1 - np.log(np.tan(la) + 1 / np.cos(la)) / math.pi) / 2 * n

def zstar(S, lat):  # niveau de tuile dont la résolution égale celle de l'écran au centre
    mpp = R / S
    return math.log2(2 * math.pi * R * math.cos(math.radians(lat)) / (256 * mpp))

# ---------- étendue de chaque niveau sur toute l'animation ----------
NF = NSEG
gu, gv = np.meshgrid(np.linspace(-W / 2, W / 2, 41), np.linspace(-H / 2, H / 2, 25))
ext = {}
for i in range(NF):
    S, la0, lo0, psi, tilt, anc = camera(i)
    zf = zstar(S, la0) + 0.5
    for L in {int(math.floor(zf)), int(math.floor(zf)) + 1}:
        if L < ZMIN or L > ZMAX: continue
        lat, lon, ins, _ = inv_ortho(S, la0, lo0, *view(gu, gv, psi, tilt, anc))
        if not ins.any(): continue
        X, Y = merc_px(lat[ins], lon[ins], L)
        e = ext.get(L, [1e18, 1e18, -1e18, -1e18])
        ext[L] = [min(e[0], X.min()), min(e[1], Y.min()), max(e[2], X.max()), max(e[3], Y.max())]

# ---------- téléchargement des tuiles et mosaïques ----------
mosaics = {}
def build(L):
    x0, y0, x1, y1 = ext[L]; n = 2 ** L
    tx0, ty0 = max(0, int(x0 // 256) - 1), max(0, int(y0 // 256) - 1)
    tx1, ty1 = min(n - 1, int(x1 // 256) + 1), min(n - 1, int(y1 // 256) + 1)
    url = IGN if L >= ZIGN else EOX; src = 'ign' if L >= ZIGN else 'eox'
    jobs = [(tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
    with cf.ThreadPoolExecutor(12) as ex:
        paths = list(ex.map(lambda t: fetch(url.format(z=L, x=t[0], y=t[1]), os.path.join(CACHE, f'{src}_{L}_{t[0]}_{t[1]}.jpg')), jobs))
    M = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
    for (tx, ty), p in zip(jobs, paths):
        try: im = np.asarray(Image.open(p).convert('RGB').resize((256, 256)))
        except Exception: continue
        M[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im
    print(f'niveau {L} ({src}) : {len(jobs)} tuiles', flush=True)
    return (M, tx0 * 256, ty0 * 256)

# texture globale équirectangulaire (globe) : 2 x 4096² via WMS EOX
def globe_tex():
    parts = []
    for i, bb in enumerate(['-180,-90,0,90', '0,-90,180,90']):
        p = fetch('https://tiles.maps.eox.at/wms?service=WMS&request=GetMap&version=1.1.1&layers=s2cloudless&styles='
                  f'&srs=EPSG:4326&bbox={bb}&width=4096&height=4096&format=image/jpeg', os.path.join(CACHE, f'globe_{i}.jpg'))
        parts.append(np.asarray(Image.open(p).convert('RGB')))
    return np.concatenate(parts, 1)


def bilinear(M, X, Y):
    h, w = M.shape[:2]
    X = np.clip(X, 0, w - 1.001); Y = np.clip(Y, 0, h - 1.001)
    x0 = X.astype(np.int32); y0 = Y.astype(np.int32); fx = (X - x0)[..., None]; fy = (Y - y0)[..., None]
    f = np.float32
    a = M[y0, x0].astype(f); b = M[y0, x0 + 1].astype(f); c = M[y0 + 1, x0].astype(f); d = M[y0 + 1, x0 + 1].astype(f)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def sample_level(L, lat, lon):
    if L not in mosaics: mosaics[L] = build(L)
    M, ox, oy = mosaics[L]
    X, Y = merc_px(lat, lon, L)
    return bilinear(M, X - ox, Y - oy)

def sample_globe(lat, lon):
    h, w = GLOBE.shape[:2]
    return bilinear(GLOBE, (lon + 180) / 360 * w - 0.5, (90 - lat) / 180 * h - 0.5)

def frame(j):
    S, la0, lo0, psi, tilt, anc = camera(j)
    lat, lon, ins, rho = inv_ortho(S, la0, lo0, *view(uu, vv, psi, tilt, anc))
    zf = zstar(S, la0) + 0.5
    L = int(math.floor(zf)); w = zf - L
    La, Lb = min(max(L, ZMIN), ZMAX), min(max(L + 1, ZMIN), ZMAX)
    for old in [k for k in mosaics if k < La]: del mosaics[old]
    col = sample_level(La, lat, lon)
    if Lb != La: col = col * (1 - w) + sample_level(Lb, lat, lon) * w
    return col, zf

NBLUR, NSUB = 10, 7                        # flou de vitesse progressif sur les 10 dernières images
for j in range(NF):
    sh = 0.55 * smooth((j - (NF - NBLUR - 1)) / NBLUR)   # obturateur : 0 → 0,55 image
    if sh > 0.02:
        img = sum(frame(j - sh * (k / (NSUB - 1)))[0] for k in range(NSUB)) / NSUB; zf = 0
    else:
        img, zf = frame(j)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f'{j + 1:04d}.jpg'), quality=94)
    if j % 20 == 0: print(f'image {j + 1}/{NF}  z={zf:.2f}', flush=True)
print('ok', NF)
