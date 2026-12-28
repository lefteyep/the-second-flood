# ktest.sh Name module base : quick look at a new head shape, front, side, game camera
cd /root/dune; [ -n "$KURZ" ] || { for k in C O N; do cp out/T_$1_${k}_roh.png out/T_$1_$k.png; done; python3 fellfarbe.py $1 cache/fell_$4.npz | tail -2; python3 alter.py $1 cache/fell_$4.npz >/dev/null; python3 gesicht.py $1 cache/fell_$4.npz $2 | tail -1; }; python3 kopfform.py $1 $2 && python3 zotteln.py $1 cache/fell_$4.npz $2 >/tmp/zo_$3.log 2>&1; GAME=$2 python3 glb.py $1 glb/$3_2k.glb 2048 0 >/tmp/gl_$3.log 2>&1; tail -1 /tmp/zo_$3.log
v(){ H=$1 Z=$2 RES=600 python3 zglb.py glb/$3_2k.glb /tmp/kt_$3_$4.jpg rest:0 0 $5 >/dev/null 2>&1; }
v 1.0 1.88 $3 1 -30,0 & v 1.0 1.88 $3 2 -90,0 & wait; v 2.6 1.1 $3 3 -70,50 & v 2.6 1.1 $3 4 -90,0 & wait
python3 -c "
from PIL import Image
o=Image.new('RGB',(2400,600));[o.paste(Image.open('/tmp/kt_$3_%d.jpg'%(i+1)),(i*600,0)) for i in range(4)];o.save('/tmp/kt_$3.jpg')"
