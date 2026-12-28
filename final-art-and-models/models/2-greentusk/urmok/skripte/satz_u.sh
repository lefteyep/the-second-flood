#!/bin/bash
# satz_s.sh [LV0] : fine set, light set, full model of Urmok; fine one into the private game
cd ~/g; cp ~/w/um/game_u.py .; . ~/w/um/run.sh; export PYTHONPATH=/root/g:$PYTHONPATH RIG=game_u GLOW=1.1 OUTD=/root/w/outu BANK=/root/w/um/bew/out/urmok.json; mkdir -p ~/w/ufein ~/w/uleicht ~/w/uvoll; L=${LV0:-0}
python3 orcglb.py Urmok ~/w/ufein/basis.glb 2048 $L | tail -1 & python3 orcglb.py Urmok ~/w/uvoll/roh.glb 4096 0 | tail -1 & wait
cd ~/w/q9; OHNE0=1 node ~/g/stufen2.mjs ~/w/ufein/basis.glb ~/w/ufein/roh.glb 151000,64000,28000,12000 5000 & (cd ~/w/q9; OHNE0=1 node ~/g/stufen2.mjs ~/w/ufein/basis.glb ~/w/uleicht/roh.glb 64000,28000,12000 5000) & wait
for v in ufein uleicht uvoll; do (echo '{"height":2.33,"muzzle":[0,1.5,0.9]}' > ~/w/$v/roh.json; node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs ~/w/q9 ~/w/$v/roh.glb ~/w/$v/HE_Shaman.glb 2>&1 | grep KB) & done; wait
cp ~/w/ufein/HE_Shaman.* ~/w/q9/game/assets/units/; ls -la ~/w/ufein ~/w/uleicht ~/w/uvoll | grep HE_
