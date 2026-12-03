#!/bin/bash
# Version 9 (45 s) : remonte le film place Stanislas, avec les 3 plans de la statue enchaînés à la fin,
# étiré à 36,53 s (fin du film sur la mesure 14), puis prépare la musique de 45 s depuis le début.
set -e
cd "$(dirname "$0")"
mkdir -p frames9/v && rm -f frames9/v/*.jpg
SEG="0:8 8:12.5 18:21 26:30 13:18 21:26 30:35"   # vue aérienne, grilles, opéra, arc | statue x3
F=""; L=""; i=0
for s in $SEG; do a=${s%:*}; b=${s#*:}
  F="$F[0:v]trim=$a:$b,setpts=PTS-STARTPTS[s$i];"; L="$L[s$i]"; i=$((i+1)); done
ffmpeg -loglevel error -y -i rushes/v8_place.mp4 -filter_complex \
  "${F}${L}concat=n=$i:v=1:a=0,setpts=PTS*1.0589,fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.08[v]" \
  -map "[v]" -q:v 3 frames9/v/%04d.jpg
ls frames9/v | wc -l
# musique : les 45 premières secondes de musique5.wav (Gangsta's Paradise depuis le début), fondu final
ffmpeg -loglevel error -y -i musique5.wav -t 45 -af "afade=t=out:st=43.3:d=1.7" musique9.wav
