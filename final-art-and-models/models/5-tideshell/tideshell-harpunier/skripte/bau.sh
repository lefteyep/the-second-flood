# bau.sh NAME DIR OUTD BANK.json STANDIN MUZZLE : fig + textures -> game file (4 levels + shadow, movements), full model, private game copy (stands in for STANDIN there)
N=$1; M=$2; export OUTD=$3; mkdir -p $M; cd /root/w/t
python3 tideglb.py $N $M/r1.glb 2048 0 2>&1 | tail -1 | cut -c1-120 & python3 tideglb.py $N $M/voll.glb 4096 0 2>&1 | tail -1 | cut -c1-120 & wait
cd /root/w/q8; OHNE0=1 node /mnt/project-files/footmen/modelle/methode/stufen.mjs $M/r1.glb $M/roh.glb 96000,46000,20000,8000 3000 2>&1 | tail -1; rm -f $M/roh.json
BANK=$4 node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs /root/w/q8 $M/roh.glb $M/$N.glb 2>&1 | tail -2
python3 - $M/$N.json "$6" <<'P'
import json,sys; f=sys.argv[1]; J=json.load(open(f)); J={**J,'height':1.92,'muzzle':json.loads(sys.argv[2])}; json.dump(J,open(f,'w'),indent=1); print({k:J[k] for k in J if k!='clips'})
P
for e in glb json; do cp $M/$N.$e game/assets/units/$5.$e; done
