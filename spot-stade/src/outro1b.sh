#!/bin/bash
# Version 1 (30 s) remise à jour : overlay1b.html (+10 banques, site + QR code sur l'écran final) sur fond.mp4,
# musique Gangsta's Paradise (le drop tombe à 20 s, sur « Le meilleur taux, c'est notre but ! »),
# puis la signature HVD Web (3 s, fondu 0,4 s), la musique continue dessous. Durée : 33,2 s.
set -e
cd "$(dirname "$0")"
# le morceau démarre à 21,75 s : son drop (41,75 s) arrive à 20,0 s dans le spot
ffmpeg -loglevel error -y -ss 21.75 -i rushes/gangstas_paradise.mp4 -vn -t 33.2 \
  -af "afade=t=in:d=0.3,afade=t=out:st=31.4:d=1.8,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 musique1b.wav
OVERLAY=overlay1b.html node render.js ../MAQUETTE-v1-30s-sans-signature.mp4 musique1b.wav
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v1-30s-sans-signature.mp4)
ffmpeg -loglevel error -y -i ../MAQUETTE-v1-30s-sans-signature.mp4 -i rushes/hvd_outro.mp4 -i musique1b.wav -filter_complex "
 [0:v]fps=30,settb=1/30,tpad=stop_mode=clone:stop_duration=0.4,setsar=1[a];
 [1:v]fps=30,scale=1920:1080,settb=1/30,setsar=1[b];
 [a][b]xfade=transition=fade:duration=0.4:offset=$D,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest ../MAQUETTE-v1-30s-signature.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v1-30s-signature.mp4
