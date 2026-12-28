#!/bin/bash
# nebw.sh <aus> <Name> <ziel> [pose]
cd ~/w/kr; RAHMEN=${R:-160,6.2,3.8,1.75} SPALTEN=790-1215,0-765,1225-1590 /tmp/bv/bin/python neb.py $1 $2 /tmp/ab/bl/7.png 1004 480 1405 655 .0063 $3 "3D MODEL" $4
