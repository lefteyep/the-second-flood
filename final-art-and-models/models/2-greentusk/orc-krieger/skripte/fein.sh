V=1.45 N=2 python3 orc.py cape cape2 > /root/w/f1.log 2>&1
V=1.1 N=2 python3 orc.py body arms iron cloth claws fur hair > /root/w/f2.log 2>&1
(BLATT=14 python3 flat_orc.py /root/w/bl > /root/w/s1.log 2>&1 & BLATT=23 python3 flat_orc2.py /root/w/bl > /root/w/s2.log 2>&1; wait)
echo done > /root/w/fein.done
