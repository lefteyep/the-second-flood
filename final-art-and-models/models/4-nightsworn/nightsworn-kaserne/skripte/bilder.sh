cd ~/ns; for s in 1:.08 2:.10 3:.13 ruine:.06; do python3 -W ignore voll.py ${s%%:*} ${s##*:} voll/kaserne-${s%%:*}.glb 2>&1 | grep -E "Dreiecke|Error"; done; ls -la voll
export SPP=20 ZIEL=.06
python3 -W ignore rend.py 1 spiel out/f1.png fein 2>&1 | grep -E "Zeit|Error"
python3 -W ignore rend.py 2 spiel out/f2.png fein 2>&1 | grep -E "Zeit|Error"
python3 -W ignore rend.py 3 spiel,vorn,hinten50 out/f3a.png fein 2>&1 | grep -E "Zeit|Error"
python3 -W ignore rend.py ruine spiel out/f3b.png fein 2>&1 | grep -E "Zeit|Error"; echo FERTIG
