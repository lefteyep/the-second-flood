#!/bin/bash
# satz_g3.sh : fine set, light set, full model; fine one into the test game
cd ~/g; export GLOW=1 RIG=game_gorrak OUTD=${OUTD:-/root/w/outg} BANK=/root/w/bank2/gorrak.json; mkdir -p ~/w/fein ~/w/leicht ~/w/voll
python3 orcglb.py Gorrak ~/w/fein/basis.glb 2048 1 | tail -2; python3 orcglb.py Gorrak ~/w/voll/roh.glb 4096 0 | tail -1
cd ~/qo; OHNE0=1 node ~/g/stufen2.mjs ~/w/fein/basis.glb ~/w/fein/roh.glb 154000,64000,28000,12000 5000 & (cd ~/qo; OHNE0=1 node ~/g/stufen2.mjs ~/w/fein/basis.glb ~/w/leicht/roh.glb 64000,28000,12000 5000) & wait
for v in fein leicht voll; do echo '{"height":2.45,"muzzle":[0,1.45,0.6]}' > ~/w/$v/roh.json; node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs ~/qo ~/w/$v/roh.glb ~/w/$v/HE_Warlord.glb 2>&1 | tail -1; done
cp ~/w/fein/HE_Warlord.* ~/q29/game/assets/units/; ls -la ~/w/fein ~/w/leicht ~/w/voll | grep Warlord
