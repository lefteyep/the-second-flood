# runde.sh FIGDIR NAME LEVELS : glb, movements, private game, two photos
cd /root/w/o; mkdir -p /root/w/m1; OUTD=/root/w/$1 python3 orcglb.py OrcWarrior /root/w/m1/roh.glb 2048 $3 | tail -1; bash einbau.sh /root/w/m1/roh.glb /root/w/q6 2>&1 | grep KB | tail -1; cd /root/w/q6; (node tools/orcs.mjs /root/w/$2-spiel.png spiel & node tools/orcs.mjs /root/w/$2-paar.png paar 1400 1000 & wait)
