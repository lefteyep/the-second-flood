#!/bin/bash
# unfilm.sh : undead-moves.mp4, two figures at a time
F=/root/anim/film/un; mkdir -p $F
one(){ a=$1; mkdir -p $F/$a; cd /root/src3; FW=/root/src3 node /root/anim/write.mjs /root/anim/un/doll_$a.glb game/_t/t_$a.glb /root/anim/un/out/$a.json >/dev/null; sed "s#_t/tier.glb#_t/t_$a.glb#" game/dev/blatt5.html > game/dev/blatt5_$a.html; node /root/anim/un/unschau.mjs $F/$a $a || return 1
V=$(python3 -c "
import json;print(','.join(f\"drawtext=text='{t}':x=40:y=640:fontsize=34:fontcolor=white:shadowcolor=black:shadowx=2:shadowy=2:enable='between(n,{a},{b})'\" for a,b,t in json.load(open('$F/$a/lab.json'))))")
ffmpeg -y -loglevel error -framerate 30 -i $F/$a/%04d.jpg -vf "$V" -c:v libx264 -crf 19 -pix_fmt yuv420p $F/$a.mp4; }
for a in ${@:-guard ghoul henker nekro}; do one $a & done; wait
: > $F/l.txt; for a in guard ghoul henker nekro; do echo "file '$F/$a.mp4'" >> $F/l.txt; done; ffmpeg -y -loglevel error -f concat -safe 0 -i $F/l.txt -c copy -movflags +faststart $F/undead-moves.mp4; ls -la $F/*.mp4
