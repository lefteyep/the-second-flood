# runde.sh TAG LEVELS : glb, movements, private game (stands in for the Berserker there), photos
set -e; cd /root/w/t; mkdir -p /root/w/m1; OUTD=/root/w/out python3 tideglb.py TI_Soldier /root/w/m1/roh.glb 2048 ${2:-1,3,5} 2>&1 | tail -1
rm -f /root/w/m1/roh.json; cd /root/w/q8; BANK=/root/w/mv/out/tide.json node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs /root/w/q8 /root/w/m1/roh.glb /root/w/m1/TI_Soldier.glb 2>&1 | tail -2
python3 - <<'P'
import json; f='/root/w/m1/TI_Soldier.json'; J=json.load(open(f)); J={'height':1.92,'muzzle':[0.0,1.3,0.9],**J}; json.dump(J,open(f,'w'),indent=1); print({k:J[k] for k in J if k not in('clips',)})
P
for e in glb json; do cp /root/w/m1/TI_Soldier.$e game/assets/units/OR_Berserker.$e; done
