#!/bin/bash
# einbau_g.sh FIGDIR LEVELS TEX OUTDIR [GAME] : GLB, 32 movements, packed; copied into a private game as HE_Warlord
cd ~/g; mkdir -p $4; GLOW=1 FERN=8 RIG=game_gorrak OUTD=$1 python3 orcglb.py Gorrak $4/roh.glb $3 $2 | tail -1
echo '{"height":2.45,"muzzle":[0,1.45,0.6]}' > $4/roh.json
BANK=${BANK:-/root/w/bank2/gorrak.json} node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs /root/w/q9 $4/roh.glb $4/HE_Warlord.glb 2>&1 | tail -3
[ -n "$5" ] && cp $4/HE_Warlord.glb $4/HE_Warlord.json $5/game/assets/units/; ls -la $4
