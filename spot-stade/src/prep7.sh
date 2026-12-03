#!/bin/bash
# Version 7 : extrait les images du film IA (0–40 s), étirées à 41,75 s pour finir pile sur le drop.
set -e
cd "$(dirname "$0")"
mkdir -p frames7/v && rm -f frames7/v/*.jpg
ffmpeg -loglevel error -y -t 40 -i rushes/v7_film.mp4 \
  -vf "setpts=PTS*1.04375,fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.6" \
  -q:v 3 frames7/v/%04d.jpg
ls frames7/v | wc -l
