#!/bin/bash
# v7 : remplace le plan pochette/camembert (temps v7 18.1–26.0, images 544–780 de frames7/v)
# par les seules images propres du film (pochette fermée, source 17.5–19.15) :
#  ralenti puis image figée, avec un zoom avant lent sur tout le plan
set -e
cd "$(dirname "$0")"
F=frames7/v
[ -d frames7/orig ] || { mkdir -p frames7/orig; for i in $(seq 544 780); do cp $F/$(printf %04d $i).jpg frames7/orig/; done; }
T=$(mktemp -d)
G="eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.6"
# 237 images d'un seul plan : ralenti (~0,58x) puis arrêt sur la dernière image propre, zoom avant lent continu
ffmpeg -loglevel error -y -ss 17.5 -t 1.65 -i rushes/v7_film.mp4 -vf "setpts=PTS*1.717,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop_duration=6,scale=3840:2160:flags=lanczos,zoompan=z='1+0.16*(on/236)*(2-on/236)':x='iw/2-(iw/zoom/2)':y='ih*0.45-(ih/zoom*0.45)':d=1:s=1920x1080:fps=30,$G" -frames:v 237 -q:v 3 -start_number 544 $T/%04d.jpg
ls $T | wc -l
cp $T/0*.jpg $F/
rm -rf $T
echo ok
