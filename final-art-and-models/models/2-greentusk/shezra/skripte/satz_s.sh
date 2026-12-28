#!/bin/bash
# satz_s.sh [LV0] : fine set, light set, full model of Shezra; fine one into the private game
export RINGE=/root/w/sh/ringe.json; cd ~/g; cp ~/w/sh/game_shezra.py .; . ~/w/sh/run.sh; export PYTHONPATH=/root/g:$PYTHONPATH RIG=game_shezra OUTD=/root/w/outs BANK=/root/w/sh/bew/out/shezra.json; mkdir -p ~/w/sfein ~/w/sleicht ~/w/svoll; L=${LV0:-0}
python3 orcglb.py Shezra ~/w/sfein/basis.glb 2048 $L | tail -1 & python3 orcglb.py Shezra ~/w/svoll/roh.glb 4096 0 | tail -1 & wait
cd ~/w/q9; OHNE0=1 node ~/g/stufen2.mjs ~/w/sfein/basis.glb ~/w/sfein/roh.glb 151000,64000,28000,12000 5000 & (cd ~/w/q9; OHNE0=1 node ~/g/stufen2.mjs ~/w/sfein/basis.glb ~/w/sleicht/roh.glb 64000,28000,12000 5000) & wait
for v in sfein sleicht svoll; do (echo '{"height":2.45,"muzzle":[0,1.35,0.7]}' > ~/w/$v/roh.json; node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs ~/w/q9 ~/w/$v/roh.glb ~/w/$v/HE_BladeDancer.glb 2>&1 | grep KB) & done; wait
cp ~/w/sfein/HE_BladeDancer.* ~/w/q9/game/assets/units/; ls -la ~/w/sfein ~/w/sleicht ~/w/svoll | grep HE_
