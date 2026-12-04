#!/bin/bash
# Version 11 du zoom (mix) : 1er zoom IA (espace → France → nuages) puis vraies images satellites
# (sortie des nuages → Lorraine → Nancy, grande ville → place Stanislas vue du ciel). Durée 7,0 s à 30 i/s.
set -e
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/zexpert_zoom11; mkdir -p "$T"
AI="$T/zoom_terre_place_30.mp4"
[ -f "$AI" ] || ffmpeg -loglevel error -y -i ../hf/zoom_terre_place.mp4 \
  -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -c:v libx264 -crf 14 -preset fast "$AI"
ffmpeg -loglevel error -y -i "$AI" -i ../hf/zoom_sat.mp4 -filter_complex "
 [0:v]trim=0.6:4.9,setpts=PTS-STARTPTS,fps=30,settb=1/30[a];
 [1:v]trim=4.9:8.1,setpts=PTS-STARTPTS,fps=30,eq=brightness=0.03:gamma=1.12:saturation=1.12,settb=1/30[b];
 [a][b]xfade=transition=fade:duration=0.5:offset=3.8,format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -crf 14 -preset slow ../hf/zoom_mix.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../hf/zoom_mix.mp4
