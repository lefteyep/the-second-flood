#!/bin/bash
# go.sh OUTDIR clip:... : rebuild all, write preview, sheets
cd /root/anim && python3 clips.py && mkdir -p /root/src3/game/_t && cd /root/src3 && FW=/root/src3 node /root/anim/write.mjs ${SRC:-/mnt/project-files/footmen/modelle/bewegungen/fusssoldat/spiel/HU_Footman.glb} game/_t/prev.glb /root/anim/out/footman.json 1 && node /root/anim/sheet.mjs "$@"
