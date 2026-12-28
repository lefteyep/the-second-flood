# fertig.sh : from the export (OUTD) to the finished files: full model, battle levels, 34 movements, packed, into a private game copy (GAMEDIR)
export V=1.1 OUTD=${OUTD:-/root/w/out3}; G=${GAMEDIR:-/root/w/q8}; B=/mnt/project-files/footmen/modelle/bewegungen; BK=$B/duenenfang-aufrecht/fertig/rauk.json; W=/root/w/ein; cd "$(dirname "$0")"; mkdir -p $W
python3 kiefer.py $BK $W/bank.json | tail -c 1500; BK=$W/bank.json
python3 rglb.py Rauk $W/voll_in.glb 4096 0 2>&1 | grep -E "levels|Error" & GAME=1 python3 rglb.py Rauk $W/in.glb 2048 1,2,3,4 2>&1 | grep -E "levels|Error" & wait
BANK=$BK node $B/fusssoldat/skripte/einbau.mjs $G $W/in.glb $W/DU_Rauk.glb | tail -2; BANK=$BK node $B/fusssoldat/skripte/einbau.mjs $G $W/voll_in.glb $W/DU_Rauk_voll_4096.glb | tail -2
python3 - $W/DU_Rauk.json $W/DU_Rauk_voll_4096.json <<'P'
import json,sys
for f in sys.argv[1:]: j=json.load(open(f)); j['height']=2.62; json.dump(j,open(f,'w'),indent=1)
P
