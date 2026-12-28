#!/bin/bash
# go.sh OUTDIR clip:... : rebuild, preview, sheets
cd /root/anim/orc && python3 orc.py > log.txt || { tail -5 log.txt; exit 1; }; cd /root/src3 && FW=/root/src3 node /root/anim/write.mjs /root/anim/orc/OR_Warrior_roh.glb game/_t/prev.glb /root/anim/orc/out/orc.json 1 && sed -i "s#/LOD\[12\]/#/LOD[02]/#g" game/dev/blatt.html && node /root/anim/sheet.mjs "$@"
