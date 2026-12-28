#!/bin/bash
# pose_h.sh aus Name ziel "posen" br px
cd ~/w/kr; timeout 560 /tmp/bv/bin/python schau.py $3 $1/netz.npz ~/w/kr/$1/T_$2 "$4" ${7:-8} 1.45 ${5:-2.9} 3.5 ${6:-130} 2>&1 | grep -i error
