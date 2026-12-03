#!/bin/bash
# Version 10 (45 s) : comme la v9, mais les 8 premières secondes sont le zoom IA Terre → France → Nancy → place Stanislas.
# (base v9) : remonte le film place Stanislas, avec les 3 plans de la statue enchaînés à la fin,
# étiré à 36,53 s (fin du film sur la mesure 14). Musique : musique9.wav (prep9.sh).
set -e
cd "$(dirname "$0")"
mkdir -p frames10/v && rm -f frames10/v/*.jpg
SEG="8:12.5 18:21 26:30 13:18 21:26 30:35"   # grilles, opéra, arc | statue x3 (le zoom remplace la vue aérienne 0–8 s)
F=""; L=""; i=0
for s in $SEG; do a=${s%:*}; b=${s#*:}
  F="$F[0:v]trim=$a:$b,setpts=PTS-STARTPTS,fps=30,setsar=1[s$i];"; L="$L[s$i]"; i=$((i+1)); done
ffmpeg -loglevel error -y -i rushes/v8_place.mp4 -i ../hf/zoom_terre_place.mp4 -filter_complex \
  "[1:v]trim=0:8,setpts=PTS-STARTPTS,fps=30,scale=1920:1080:flags=lanczos,setsar=1[z];${F}[z]${L}concat=n=$((i+1)):v=1:a=0,setpts=PTS*1.0589,fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.08[v]" \
  -map "[v]" -q:v 3 frames10/v/%04d.jpg
ls frames10/v | wc -l
