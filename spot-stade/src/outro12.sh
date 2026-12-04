#!/bin/bash
# Version 12 + signature HVD Web (48 s) : le spot v12 complet (45 s), puis la signature de 3 s.
# Fondu de 0,4 s (la dernière image du spot est tenue pendant le fondu) ; la musique continue sous la signature
# (les 48 premières secondes de musique5.wav, fondu final) ; le son propre de la signature n'est pas utilisé.
set -e
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -i musique5.wav -t 48 -af "afade=t=out:st=46.3:d=1.7" musique12s.wav
ffmpeg -loglevel error -y -i ../MAQUETTE-v12-transition-place-45s.mp4 -i rushes/hvd_outro.mp4 -i musique12s.wav -filter_complex "
 [0:v]fps=30,settb=1/30,tpad=stop_mode=clone:stop_duration=0.4,setsar=1[a];
 [1:v]fps=30,scale=1920:1080,settb=1/30,setsar=1[b];
 [a][b]xfade=transition=fade:duration=0.4:offset=45,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest ../MAQUETTE-v12-signature-48s.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v12-signature-48s.mp4
