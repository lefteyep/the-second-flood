# quick look at the claw fighter: ck.png three views, ck2.png close
cd /root/w/t; [ "$1" = nur ] || { python3 falten.py TI_ClawFighter /root/w/outk /root/w/painted_k.pkl | tail -2; python3 breit.py /root/w/outk; python3 feinschliff.py TI_ClawFighter /root/w/outk /root/w/painted_k.pkl | tail -2; OUTD=/root/w/outk python3 tideglb.py TI_ClawFighter /root/w/m3/voll.glb 4096 0 | tail -1 | cut -c1-120; }
B="env NAME=TI_ClawFighter OUTD=/root/w/outk CX=0 POSE=/root/w/mvk/out/kralle.json:ready:0.3"
bash ck_bild.sh; $B ORTHO=1.5 WX=900 CZ=1.3 python3 pruef1.py ../m3/voll.glb ../ck2.png 0 -90,5 -45,25 > p2.log 2>&1; grep -i traceback p1.log p2.log
