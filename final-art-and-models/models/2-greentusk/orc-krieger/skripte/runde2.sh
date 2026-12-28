# runde2.sh FIGDIR NAME LEVELS FAR
cd /root/w/o; mkdir -p /root/w/set-$2; OUTD=/root/w/$1 FAR=$4 python3 orcglb.py OrcWarrior /root/w/set-$2/roh.glb 2048 $3 | tail -1 | cut -c1-250; bash einbau.sh /root/w/set-$2/roh.glb /root/w/q6 2>&1 | tail -2 | cut -c1-300; cd /root/w/q6; (node tools/orcs.mjs /root/w/$2-spiel.png spiel & node tools/orcs.mjs /root/w/$2-paar.png paar 1400 1000 & wait)
