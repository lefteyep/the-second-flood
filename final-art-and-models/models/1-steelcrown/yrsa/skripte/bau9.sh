# bau9.sh : the finished figure (f8, unchanged) with the new cloak and braid movements -> f9
set -e; cd /home/claude/y; M=/home/claude/ymo; mkdir -p f9/szene; cp f8/HE_Captain-roh.json f9/
BANK=$M/neu/yrsa.json node $M/einbau.mjs /home/claude/g20 $PWD/f8/HE_Captain-roh.glb $PWD/f9/HE_Captain.glb 2>&1 | tail -2
SPIEL=/home/claude/g20 node /mnt/project-files/footmen/szenen/skripte/voll-bau.mjs f8/voll-roh.glb f9/HE_Captain.glb f9/szene/HE_Captain.glb 2>&1 | tail -1
cp f9/HE_Captain.{glb,json} /home/claude/g20/game/assets/units/
