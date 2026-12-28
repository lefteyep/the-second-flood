#!/bin/bash
# satz_o.sh : fine set, light set, full model of the ogre; the fine one goes into the private game
cd ~/o; export GLOW=1 RIG=game_oger OUTD=${OUTD:-/root/w/outo} BANK=/root/o/bew/out/oger.json; mkdir -p ~/w/of ~/w/ol ~/w/ov
[ -n "$NURBEW" ] || { python3 orcglb.py Oger ~/w/of/basis.glb 2048 1 | tail -1; python3 orcglb.py Oger ~/w/ov/roh.glb 4096 0 | tail -1
cd ~/qo; node tools/stufen2.mjs ~/w/of/basis.glb ~/w/of/roh.glb 62000,26000,11000 4500; OHNE0=1 node tools/stufen2.mjs ~/w/of/basis.glb ~/w/ol/roh.glb 62000,26000,11000 4500; }
for v in of ol ov; do echo '{"height":2.95,"muzzle":[0,1.3,0.75]}' > ~/w/$v/roh.json; node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs ~/qo ~/w/$v/roh.glb ~/w/$v/OR_Ogre.glb 2>&1 | tail -1; done
cp ~/w/of/OR_Ogre.* ~/qo/game/assets/units/; ls -la ~/w/of ~/w/ol ~/w/ov
