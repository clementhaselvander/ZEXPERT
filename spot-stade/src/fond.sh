#!/bin/bash
# Monte le fond vidéo du spot (1920x1080, 30 i/s, ~30 s) à partir des rushes IA.
set -e
cd "$(dirname "$0")"
R=rushes
# Mise au format 16:9 + léger étalonnage chaud et contrasté (rendu « stade »)
F="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.6,setsar=1"
ffmpeg -y -loglevel error \
  -i $R/01_descend.mp4 -i $R/02_marche_place.mp4 -i $R/03_marche_arc.mp4 -i $R/04_grilles.mp4 -i $R/05_gros_plan.mp4 \
  -filter_complex "
  [0:v]trim=0:7,setpts=(PTS-STARTPTS)/1.5,$F,trim=0:4.6,setpts=PTS-STARTPTS[a];
  [1:v]trim=0:10,setpts=(PTS-STARTPTS)/1.8,$F,trim=0:5.4,setpts=PTS-STARTPTS[b];
  [2:v]trim=0:10,setpts=(PTS-STARTPTS)/2,$F,trim=0:5,setpts=PTS-STARTPTS[c];
  [3:v]trim=0:15,setpts=(PTS-STARTPTS)/3,$F,trim=0:5,setpts=PTS-STARTPTS[d];
  [4:v]trim=0:8,setpts=(PTS-STARTPTS)/1.5,$F,trim=0:5,setpts=PTS-STARTPTS,split[e][e2];
  [e2]trim=start=4.9,setpts=PTS-STARTPTS,loop=loop=160:size=1:start=0,boxblur=24:2,eq=brightness=-0.12,trim=0:5.2,setpts=PTS-STARTPTS[f];
  [a][b][c][d][e][f]concat=n=6:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p fond.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 fond.mp4
