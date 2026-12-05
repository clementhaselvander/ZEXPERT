#!/bin/bash
# Version 5 en 50 s : clip5b.html (46,96 s : phrase « 01 » réduite de 4 à 2 mesures, carte finale -1 mesure) + signature HVD Web (3 s) = 49,96 s.
# La musique démarre 2 mesures plus tard dans le morceau (5,217 s) : le terrain et le drop restent calés sur la musique.
set -e
cd "$(dirname "$0")"
MES=$(python3 -c "print(4*60/92)")
ffmpeg -loglevel error -y -ss $(python3 -c "print(2*$MES)") -i rushes/gangstas_paradise.mp4 -vn -t 49.957 \
  -af "afade=t=in:d=0.08,afade=t=out:st=48.2:d=1.75,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 musique5b.wav
CLIP=clip5b.html node render4.js ../MAQUETTE-v5-50s-sans-signature.mp4 musique5b.wav
ffmpeg -loglevel error -y -i ../MAQUETTE-v5-50s-sans-signature.mp4 -i rushes/hvd_outro.mp4 -i musique5b.wav -filter_complex "
 [0:v]fps=30,settb=1/30,tpad=stop_mode=clone:stop_duration=0.4,setsar=1[a];
 [1:v]fps=30,scale=1920:1080,settb=1/30,setsar=1[b];
 [a][b]xfade=transition=fade:duration=0.4:offset=46.957,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest ../MAQUETTE-v5-50s-signature.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v5-50s-signature.mp4
