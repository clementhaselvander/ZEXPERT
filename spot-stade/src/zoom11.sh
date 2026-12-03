#!/bin/bash
# Version 11 : zoom d'ouverture (~8,8 s) monté à partir des 2 générations Higgsfield.
#   A  nouveau zoom (v2) 0–2,6 s   : la Terre entière qui s'approche → l'Europe
#   B  ancien zoom      2,0–4,9 s  : la France → la campagne → les nuages
#   C  nouveau zoom     5,4–7,9 s  : sortie des nuages → la campagne → la grande ville, place au centre
#   C2 nouveau zoom     7,9–8,7 s  : zoom numérique accéléré sur la place
#   D  ancien zoom      7,0–8,04 s : la descente finale sur la place (= première image du film)
# Les deux zooms (24 i/s) sont d'abord interpolés à 30 i/s (minterpolate), pour éviter les saccades.
set -e
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/zexpert_zoom11; mkdir -p "$T"
for f in zoom_terre_place zoom_terre_place_v2; do
  [ -f "$T/${f}_30.mp4" ] || ffmpeg -loglevel error -y -i ../hf/$f.mp4 \
    -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -c:v libx264 -crf 14 -preset fast "$T/${f}_30.mp4"
done
OLD="$T/zoom_terre_place_30.mp4"; NEW="$T/zoom_terre_place_v2_30.mp4"
X=0.35   # durée des fondus enchaînés
ffmpeg -loglevel error -y -i "$NEW" -i "$OLD" -filter_complex "
 [0:v]trim=0:2.6,setpts=PTS-STARTPTS,settb=1/30[a];
 [1:v]trim=2.0:4.9,setpts=PTS-STARTPTS,settb=1/30[b];
 [0:v]trim=5.4:7.9,setpts=PTS-STARTPTS,settb=1/30[c];
 [0:v]trim=7.9:8.7,setpts=PTS-STARTPTS,zoompan=z='1+1.6*pow(on/24,2)':x='940-iw/zoom/2':y='595-ih/zoom/2':d=1:s=1920x1080:fps=30,settb=1/30[c2];
 [c][c2]concat=n=2:v=1:a=0,settb=1/30[cc];
 [1:v]trim=7.0:8.04,setpts=PTS-STARTPTS,settb=1/30[d];
 [a][b]xfade=transition=fade:duration=$X:offset=$(echo "2.6-$X"|bc)[ab];
 [ab][cc]xfade=transition=fade:duration=$X:offset=$(echo "2.6+2.9-2*$X"|bc)[abc];
 [abc][d]xfade=transition=fade:duration=0.3:offset=$(echo "2.6+2.9+3.3-2*$X-0.3"|bc),format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -crf 14 -preset slow -r 30 ../hf/zoom11_intro.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 ../hf/zoom11_intro.mp4
