#!/bin/bash
# Version 12 (45 s) : la v11 avec une nouvelle transition vers la place Stanislas.
#   0 – 4,3 s     1er zoom IA (espace → France → nuages), vitesse d'origine (pas d'étirement)
#   3,8 – 7,83 s  plongeon satellite (zoom_plonge.py) : la vue tourne dans l'axe hôtel de ville → statue → arc,
#                 ralentit au-dessus de Nancy puis accélère, bascule de 30°, flou de vitesse, couleurs réchauffées
#   7,83 s        coupe sur le temps fort (début de mesure) vers le plan drone, statue au même endroit à l'écran
#   7,83 – 8,47   plan drone (source 1,0 s, vitesse d'origine), puis le montage de la v11 inchangé
set -e
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/zexpert_v12; mkdir -p "$T/sat"
[ -d "$T/plonge" ] && [ "$(ls $T/plonge | wc -l)" = 121 ] || python3 zoom_plonge.py "$T/plonge" "${TUILES:-$T/tuiles}"
rm -f "$T"/sat/*.jpg
ffmpeg -loglevel error -y -i "$T/plonge/%04d.jpg" -vf eq=brightness=0.03:gamma=1.12:saturation=1.12 -q:v 2 "$T/sat/%04d.jpg"
ffmpeg -loglevel error -y -ss 1.0 -i rushes/v8_place.mp4 -frames:v 1 "$T/drone1.png"
python3 grade_plonge.py "$T/sat" "$T/drone1.png"
mkdir -p "${TMPDIR:-/tmp}/zexpert_zoom11"; AI="${TMPDIR:-/tmp}/zexpert_zoom11/zoom_terre_place_30.mp4"
[ -f "$AI" ] || ffmpeg -loglevel error -y -i ../hf/zoom_terre_place.mp4 \
  -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -c:v libx264 -crf 14 -preset fast "$AI"
# 1) le reste du montage, identique à la v11 (images 255 et suivantes)
mkdir -p frames12/v && rm -f frames12/v/*.jpg
bash prep11.sh >/dev/null && cp frames11/v/*.jpg frames12/v/
# 2) intro : zoom IA + plongeon (fondu 0,5 s à 3,8 s), 235 images
ffmpeg -loglevel error -y -i "$AI" -framerate 30 -i "$T/sat/%04d.jpg" -filter_complex "
 [0:v]trim=0.6:4.9,setpts=PTS-STARTPTS,fps=30,scale=1920:1080:flags=lanczos,setsar=1,settb=1/30[a];
 [1:v]setpts=PTS-STARTPTS,fps=30,setsar=1,settb=1/30[b];
 [a][b]xfade=transition=fade:duration=0.5:offset=3.8,eq=contrast=1.04:saturation=1.08[v]" \
 -map "[v]" -frames:v 235 -q:v 3 frames12/v/%04d.jpg
# 3) plan drone, 19 images (7,83 → 8,47 s)
ffmpeg -loglevel error -y -ss 1.0 -i rushes/v8_place.mp4 -vf "eq=contrast=1.04:saturation=1.08" -frames:v 19 -q:v 3 -start_number 236 frames12/v/%04d.jpg
ls frames12/v | wc -l
