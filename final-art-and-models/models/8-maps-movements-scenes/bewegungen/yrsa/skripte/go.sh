#!/bin/bash
# go.sh clip:fractions[:views[:W]] ... : rebuild, preview, sheets
cd /root/anim/yrsa && { [ -n "$NOBUILD" ] || python3 yrsa.py > log.txt 2>&1 || { tail -8 log.txt; exit 1; }; }; cd /root/src3 && FW=/root/src3 node /root/anim/write.mjs /root/anim/yrsa/yrsa-roh.glb game/_t/prev.glb /root/anim/yrsa/out/yrsa.json && node /root/anim/yrsa/sheet.mjs /root/anim/yrsa/s "$@"
