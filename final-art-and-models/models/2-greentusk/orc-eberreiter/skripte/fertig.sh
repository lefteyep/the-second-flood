# fertig.sh NAME ID [spiel] : game file with movements
cd /root/w/o; mkdir -p fertig; rm -f $1.fdone; (if [ -z "$NUR" ]; then rm -f aus/$2.glb; python3 spiel_o.py $1 spiel > s_$1.log 2>&1; fi; BANK=/root/w/anim/out/$1.json node /root/w/anim/einbau.mjs /root/w/spiel /root/w/o/aus/$2.glb /root/w/o/fertig/$2.glb >> s_$1.log 2>&1; touch $1.fdone) &
