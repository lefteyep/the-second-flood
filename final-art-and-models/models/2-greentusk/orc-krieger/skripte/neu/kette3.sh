cd /root/w/o; export ORCBANK=/root/w/bank2/orc.json
OUTD=/root/w/f17 SIZE=4096 TRIS=470000 python3 game_orc.py > /root/w/f17.log 2>&1 && bash /root/w/probe.sh f17 > /root/w/probe17.log 2>&1
echo done >> /root/w/probe17.log
