#!/bin/bash
# nah.sh aus Name ziel "pose@w,.." neigung px ; ganze Figur groß
cd ~/w/kr; timeout 560 /tmp/bv/bin/python schau.py $3 $1/netz.npz ~/w/kr/$1/T_$2 "$4" ${5:-0} 1.6 2.4 3.3 ${6:-900} 2>&1 | grep -i error
