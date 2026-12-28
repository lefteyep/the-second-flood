cd /root/w/t; rm -f voll.tdone; for n in $1; do rm -f aus/DU_*_vollx; python3 spiel_t.py $n voll > v_$n.log 2>&1; done; touch voll.tdone
