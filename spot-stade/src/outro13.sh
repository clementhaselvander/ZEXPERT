#!/bin/bash
# Version 13 « Nancy en vrai » : fond13.mp4 (fond13.sh) + overlay13.html, Gangsta's Paradise DEPUIS LE DÉBUT
# (drop à 41,75 s sur « Appelle Vincent ! »), puis la signature HVD Web (3 s, fondu 0,4 s). Durée : 49,96 s.
set -e
cd "$(dirname "$0")"
[ -f fond13.mp4 ] || ./fond13.sh
ffmpeg -loglevel error -y -i rushes/gangstas_paradise.mp4 -vn -t 49.957 \
  -af "afade=t=out:st=48.2:d=1.75,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 musique13.wav
OVERLAY=overlay13.html FOND=fond13.mp4 node render.js ../MAQUETTE-v13-nancy-47s-sans-signature.mp4 musique13.wav
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v13-nancy-47s-sans-signature.mp4)
ffmpeg -loglevel error -y -i ../MAQUETTE-v13-nancy-47s-sans-signature.mp4 -i rushes/hvd_outro.mp4 -i musique13.wav -filter_complex "
 [0:v]fps=30,settb=1/30,tpad=stop_mode=clone:stop_duration=0.4,setsar=1[a];
 [1:v]fps=30,scale=1920:1080,settb=1/30,setsar=1[b];
 [a][b]xfade=transition=fade:duration=0.4:offset=$D,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest ../MAQUETTE-v13-nancy-50s-signature.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v13-nancy-50s-signature.mp4
