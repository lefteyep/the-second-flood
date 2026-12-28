#!/bin/bash
# pw.sh aus Name ziel "posen" neigung zmitte breite hoehe px
cd ~/w/kr; timeout 110 /tmp/bv/bin/python schau.py $3 $1/netz.npz ~/w/kr/$1/T_$2 "$4" ${5:-0} ${6:-1.75} ${7:-5.2} ${8:-3.9} ${9:-330} 2>&1 | grep -i error
