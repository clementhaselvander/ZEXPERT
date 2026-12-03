#!/bin/bash
# Version 5 : images des plans vidéo (accroche calée sur la musique, 92 bpm, mesure = 2,6087 s)
set -e
cd "$(dirname "$0")"
R=rushes; B=2.6087
F="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30"
mkdir -p frames5/h1 frames5/h2 frames5/h3 frames5/drop
rm -f frames5/*/*.jpg
ffmpeg -loglevel error -y -ss 16 -i $R/w4_arc_here.mp4 -t $B -vf "$F,eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.7" -q:v 3 frames5/h1/%04d.jpg
ffmpeg -loglevel error -y -ss 1 -i $R/w3_facade.mp4 -t $B -vf "$F,eq=saturation=0.2:brightness=-0.08:contrast=1.15,unsharp=5:5:0.7" -q:v 3 frames5/h2/%04d.jpg
ffmpeg -loglevel error -y -i $R/01_descend.mp4 -vf "setpts=PTS/1.4,$F,eq=contrast=1.08:saturation=1.1" -t $B -q:v 3 frames5/h3/%04d.jpg
if [ -f hf/statue_pointe_hf.mp4 ]; then
  ffmpeg -loglevel error -y -i hf/statue_pointe_hf.mp4 -vf "$F,eq=contrast=1.05:saturation=1.1" -q:v 2 frames5/drop/%04d.jpg
fi
for d in h1 h2 h3 drop; do echo "$d $(ls frames5/$d | wc -l)"; done
