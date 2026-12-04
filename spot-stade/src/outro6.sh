#!/bin/bash
# Version 6 + signature HVD Web (57,8 s) : le spot v6 complet (54,8 s), puis la signature de 3 s,
# fondu de 0,4 s (dernière image tenue pendant le fondu) ; la musique continue sous la signature.
# Musique : les 57,8 premières secondes du morceau fourni (même traitement que musique5.wav), à placer dans rushes/gangstas_paradise.mp4.
set -e
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -i rushes/gangstas_paradise.mp4 -vn -t 57.8 -af "afade=t=out:st=56.0:d=1.8,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 musique6s.wav
ffmpeg -loglevel error -y -i ../MAQUETTE-v6-match-du-credit.mp4 -i rushes/hvd_outro.mp4 -i musique6s.wav -filter_complex "
 [0:v]fps=30,settb=1/30,tpad=stop_mode=clone:stop_duration=0.4,setsar=1[a];
 [1:v]fps=30,scale=1920:1080,settb=1/30,setsar=1[b];
 [a][b]xfade=transition=fade:duration=0.4:offset=54.8,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 256k -shortest ../MAQUETTE-v6-signature-57s.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../MAQUETTE-v6-signature-57s.mp4
