# Version 2 : monte le fond vidéo du spot stade, calé sur le tempo (128 bpm).
# Mélange vrais plans de la place (WhatsApp), photos de la statue animées
# (travellings/zooms) et plans IA de la statue qui s'anime.
# Usage : python3 fond2.py   -> fond2.mp4
import subprocess, os, json
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'rushes')
TMP = os.path.join(HERE, 'tmp2'); os.makedirs(TMP, exist_ok=True)
FPS = 30
W, H = 1920, 1080
B = 60 / 128                      # un temps

# (type, source, paramètres, durée en temps)
PLAN = [
  ('clip',  'w4_arc_here.mp4',    dict(ss=1.0,  speed=1.0), 2),   # lampadaire doré, terrasses
  ('clip',  'w4_arc_here.mp4',    dict(ss=16.0, speed=1.0), 2),   # rue Héré, foule
  ('clip',  'w1_hotel_ville.mp4', dict(ss=0.5,  speed=1.0), 2),   # hôtel de ville, drapeaux
  ('clip',  'w5_carriere.mp4',    dict(ss=7.0,  speed=1.0), 2),   # place de la Carrière
  ('photo', 'photos/statue_piedestal.jpg', dict(a=(0, 600, 960, 1140), b=(230, 120, 730, 401.25)), 5),
  ('photo', 'photos/statue_pointe.jpg',    dict(a=(0, 0, 960, 540),    b=(0, 60, 760, 487.5)), 6),
  ('clip',  '01_descend.mp4',     dict(ss=0.0,  speed=1.5), 7),
  ('clip',  '02_marche_place.mp4',dict(ss=0.0,  speed=1.8), 8),
  ('clip',  '03_marche_arc.mp4',  dict(ss=0.0,  speed=2.0), 7),
  ('clip',  '04_grilles.mp4',     dict(ss=0.0,  speed=3.0), 7),
  ('photo', 'photos/statue_gros_plan.jpg', dict(a=(0, 0, 1920, 1080),  b=(100, 60, 1500, 847.5)), 7),
  ('end',   'w4_arc_here.mp4',    dict(ss=33.0), 10),
]

SCALE = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
         f"fps={FPS},eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.7,setsar=1")

def ease(x):  # ease in-out doux
    return x * x * (3 - 2 * x)

def clip(i, src, p, dur):
    out = os.path.join(TMP, f'{i:02d}.mp4')
    sp = p.get('speed', 1.0)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(p['ss']), '-i', os.path.join(R, src),
        '-vf', f"setpts=PTS/{sp},{SCALE}", '-t', f'{dur:.4f}', '-an',
        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    return out

def photo(i, src, p, dur):
    out = os.path.join(TMP, f'{i:02d}.mp4')
    im = Image.open(os.path.join(R, src)).convert('RGB')
    n = round(dur * FPS)
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.5',
        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    a, b = p['a'], p['b']
    for k in range(n):
        e = ease(k / max(1, n - 1))
        box = tuple(a[j] + (b[j] - a[j]) * e for j in range(4))
        fr = im.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    return out

def end(i, src, p, dur):
    out = os.path.join(TMP, f'{i:02d}.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(p['ss']), '-i', os.path.join(R, src),
        '-vf', f"setpts=PTS/0.6,{SCALE},boxblur=18:2,eq=brightness=-0.10", '-t', f'{dur:.4f}', '-an',
        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
    return out

parts, t, cuts = [], 0.0, []
for i, (kind, src, p, beats) in enumerate(PLAN):
    dur = beats * B
    parts.append({'clip': clip, 'photo': photo, 'end': end}[kind](i, src, p, dur))
    t += dur; cuts.append(round(t, 4))

lst = os.path.join(TMP, 'list.txt')
open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS), os.path.join(HERE, 'fond2.mp4')], check=True)
json.dump({'cuts': cuts[:-1], 'dur': cuts[-1]}, open(os.path.join(HERE, 'cuts2.json'), 'w'))
print('coupes', cuts)
