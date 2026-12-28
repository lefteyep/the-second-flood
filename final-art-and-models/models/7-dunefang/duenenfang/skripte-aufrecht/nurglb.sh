#!/bin/bash
# nurglb.sh Name game_module base bank.json levels : like fertig.sh, without painting the fur again
set -e; cd /root/dune; export GAME=$2 FW=/root/njs; (python3 glb.py $1 glb/$3_4k.glb 4096 0 | cut -c1-160) & (python3 glb.py $1 glb/$3_2k.glb 2048 0 | cut -c1-160) & wait
cd /root/njs; W=/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/write.mjs; OHNE0=1 node stufen.mjs /root/dune/glb/$3_2k.glb /root/dune/glb/$3_set.glb $5 3000
node $W /root/dune/glb/$3_set.glb /root/dune/glb/$3.glb $4 & node $W /root/dune/glb/$3_4k.glb /root/dune/glb/$3_voll.glb $4 & wait
