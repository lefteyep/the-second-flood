# alles.sh : near files of every figure with the present fur, mounted ones merged
for a in "axttraeger ax7" "ruferin ru5" "bogenschuetze bo5" "krieger ma2" "heldin he12" "reiter re10"; do set -- $a; python3 spiel.py $1_spiel glb neu/$2.glb 2048 2>&1 | grep "level 0\|Error\|turned"; done
python3 reiter_glb.py neu/oxo.glb neu/he12.glb neu/hox13.glb 1536 heldin_spiel | grep "level 0\|turned"; python3 reiter_glb.py neu/ox2.glb neu/re10.glb neu/rox12.glb 1536 reiter_spiel | grep "level 0"
