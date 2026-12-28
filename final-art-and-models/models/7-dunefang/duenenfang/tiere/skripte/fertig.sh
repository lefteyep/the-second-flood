# fertig.sh NAME ID BANK : game file with movements
cd /root/w/t; rm -f aus/$2.glb; python3 spiel.py $1 spiel > s_$1.log 2>&1; grep "levels\|Error" s_$1.log; BANK=/root/w/anim/out/$3.json node /root/w/anim/einbau.mjs /root/w/spiel /root/w/t/aus/$2.glb /root/w/t/fertig/$2.glb | grep KB
