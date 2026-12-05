#!/bin/bash
# Version 13 (« Nancy en vrai », 46,96 s) : fond vidéo calé sur Gangsta's Paradise depuis le début (92 bpm, mesure 2,6087 s).
#   0 – 10,43    4 plans réels de Nancy (rushes/nancy/, vidéos téléphone), 1 mesure chacun
#   10,43 – 37,17  l'histoire de la v1 recalée sur les mesures (descente, place, arc, grilles, gros plan)
#   37,17 – 41,75  la statue qui pointe (film place Stanislas, v8_place 21,4 s)
#   41,75 – 46,96  le drop : la statue fait « appelle-moi » (v8_place 30,0 s), dernière image tenue
set -e
cd "$(dirname "$0")"
R=rushes; M=2.608696
F="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.6,setsar=1"
FN="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,eq=contrast=1.06:saturation=1.12,unsharp=7:7:0.9,setsar=1"   # vidéos téléphone (848×478) : plus d'accentuation
FV="fps=30,eq=contrast=1.04:saturation=1.08,setsar=1"
seg(){ echo "trim=end_frame=$1,setpts=PTS-STARTPTS"; }   # en images (frontières exactes sur les mesures)
ffmpeg -y -loglevel error \
  -ss 34.0 -i $R/nancy/place_arc.mp4 -ss 7.0 -i $R/nancy/carriere.mp4 -ss 1.0 -i $R/nancy/hotel_de_ville.mp4 -ss 2.0 -i $R/nancy/palais_gouvernement.mp4 \
  -i $R/01_descend.mp4 -i $R/02_marche_place.mp4 -i $R/03_marche_arc.mp4 -i $R/04_grilles.mp4 -i $R/05_gros_plan.mp4 \
  -ss 21.4 -i $R/v8_place.mp4 -ss 30.0 -i $R/v8_place.mp4 \
  -filter_complex "
  [0:v]$FN,$(seg 78)[n0]; [1:v]$FN,$(seg 79)[n1]; [2:v]$FN,$(seg 78)[n2]; [3:v]$FN,$(seg 78)[n3];
  [4:v]setpts=(PTS-STARTPTS)/1.35,$F,$(seg 157)[a];
  [5:v]setpts=(PTS-STARTPTS)/1.8,$F,$(seg 156)[b];
  [6:v]setpts=(PTS-STARTPTS)/1.9,$F,$(seg 157)[c];
  [7:v]setpts=(PTS-STARTPTS)/2.85,$F,$(seg 156)[d];
  [8:v]setpts=(PTS-STARTPTS)/1.36,$F,$(seg 176)[e];
  [9:v]$FV,$(seg 137)[p];
  [10:v]$FV,trim=0:4.95,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.4,$(seg 157)[q];
  [n0][n1][n2][n3][a][b][c][d][e][p][q]concat=n=11:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p fond13.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 fond13.mp4
