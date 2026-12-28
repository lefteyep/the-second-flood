cd /root/v/s; export OMP_NUM_THREADS=2 FELL=${FELL-1} SPP=8; what=${1:-a}
if [ $what = a ]; then (Z=1.7 timeout 110 python3 cmp.py /tmp/f.jpg fb 2>&1 | grep -i error)& (Z=3.2 CROP=560,60,300,260 timeout 110 python3 cmp.py /tmp/s.jpg s 2>&1 | grep -i error)& wait
else export OHNE=net,skirt,wraps,body,cape; (Z=7 CROP=165,70,120,125 timeout 110 python3 cmp.py /tmp/hf.jpg f 2>&1 | grep -i error)& (Z=7 CROP=575,80,140,120 timeout 110 python3 cmp.py /tmp/hs.jpg s 2>&1 | grep -i error)& wait; fi
