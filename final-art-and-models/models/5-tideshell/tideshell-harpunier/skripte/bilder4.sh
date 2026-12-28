cd /root/w/t
NAME=TI_Harpooner OUTD=/root/w/outh ORTHO=2.4 WX=634 CX=0 CZ=1.05 POSE=/root/w/mvh/x/out/harp.json:idle:0.3 python3 pruef.py ../m2/voll.glb ../ch.png 0 -90,0 0,0 90,0 > p1.log 2>&1 &
NAME=TI_Soldier OUTD=/root/w/outs ORTHO=2.4 WX=634 CX=0 CZ=1.05 python3 pruef2.py ../m1/voll.glb ../s1.png 0 -90,0 0,0 90,0 > p2.log 2>&1; wait
sed 's/pruef.py/pruef1.py/g' ck_bild.sh | bash > p3.log 2>&1; echo 1 > a4.b
