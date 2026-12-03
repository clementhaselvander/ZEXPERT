#!/bin/bash
# Version 8 : extrait les images du film place Stanislas (0–40 s), étirées à 41,75 s pour finir pile sur le drop.
set -e
cd "$(dirname "$0")"
mkdir -p frames8/v && rm -f frames8/v/*.jpg
ffmpeg -loglevel error -y -t 40 -i rushes/v8_place.mp4 \
  -vf "setpts=PTS*1.04375,fps=30,scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.08" \
  -q:v 3 frames8/v/%04d.jpg
ls frames8/v | wc -l
