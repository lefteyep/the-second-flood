# fertig_t.sh NAME ID BANK : woven cloth, game file with movements
cd /root/w/t; rm -f $1.tdone aus/$2.glb; python3 spiel_t.py $1 spiel > s_$1.log 2>&1; BANK=/root/w/anim/out/$3.json node /root/w/anim/einbau.mjs /root/w/spiel /root/w/t/aus/$2.glb /root/w/t/fertig/$2.glb >> s_$1.log 2>&1; touch $1.tdone
