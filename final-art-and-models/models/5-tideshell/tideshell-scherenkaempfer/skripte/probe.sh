cd /root/w/t   # quick look: front, back, close; no game file
one(){ python3 falten.py $1 /root/w/$2 /root/w/$3.pkl 2>&1 | tail -1; python3 feinschliff.py $1 /root/w/$2 /root/w/$3.pkl 2>&1 | tail -1; OUTD=/root/w/$2 python3 tideglb.py $1 /root/w/$4/voll.glb 4096 0 2>&1 | tail -1 | cut -c1-120; }
one TI_Soldier outs painted m1 & one TI_ClawFighter outk painted_k m3 & wait; one TI_Harpooner outh painted_h m2
bash bilder4.sh; grep -il traceback p?.log
