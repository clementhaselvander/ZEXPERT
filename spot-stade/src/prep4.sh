#!/bin/bash
# Version 4 : extrait les images des plans vidéo insérés dans l'animation.
set -e
cd "$(dirname "$0")"
R=rushes
mkdir -p frames4/intro frames4/marche
rm -f frames4/intro/*.jpg frames4/marche/*.jpg
# Plan d'ouverture : la rue Héré et l'Arc (vraie vidéo), plein écran
ffmpeg -loglevel error -y -ss 16 -i $R/w4_arc_here.mp4 -t 1.875 \
  -vf "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,eq=contrast=1.08:saturation=1.2,unsharp=5:5:0.7" \
  -q:v 3 frames4/intro/%04d.jpg
# Stanislas qui traverse la place (IA), cadré pour la phrase « de A à Z »
ffmpeg -loglevel error -y -i $R/02_marche_place.mp4 \
  -vf "setpts=PTS/1.6,fps=30,scale=-2:700:flags=lanczos,crop=1000:700,eq=contrast=1.06:saturation=1.15" \
  -t 7.6 -q:v 3 frames4/marche/%04d.jpg
cp $R/photos/statue_pointe.jpg frames4/pointe.jpg
ls frames4/intro | wc -l; ls frames4/marche | wc -l
