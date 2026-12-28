#!/bin/bash
# go.sh out.png "clip:times" ...  views V, size
O=$1; shift; cd /root/src3 && FW=/root/src3 node /root/anim/write.mjs ${DOLL:-/root/anim/knight/doll.glb} game/_t/tier.glb /root/anim/knight/out/knight.json | tail -1; V=${V:-60.12,320.35:230}; A=""; N=""; for a in "$@"; do A="$A $a:$V"; N="$N ${a%%:*}"; done; node /root/anim/tier/sheet.mjs /tmp/w $A && python3 /tmp/mw.py $O $N
