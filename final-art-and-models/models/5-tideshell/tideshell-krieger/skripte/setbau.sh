# setbau.sh : fig -> game file (levels by meshoptimizer, 31 movements) and full model
cd /root/w/t; export OUTD=/root/w/out
python3 tideglb.py TI_Soldier /root/w/m1/r1.glb 2048 1 2>&1 | tail -1 | cut -c1-120 & python3 tideglb.py TI_Soldier /root/w/m1/voll.glb 4096 0 2>&1 | tail -1 | cut -c1-120 & wait
cd /root/w/q8; node /mnt/project-files/footmen/modelle/orc-krieger/skripte/stufen.mjs /root/w/m1/r1.glb /root/w/m1/roh.glb 46000,20000,8000 3000; bash /root/w/t/runde2.sh x > /root/w/t/r.log 2>&1; tail -1 /root/w/t/r.log | cut -c1-100
