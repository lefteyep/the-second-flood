# v4.sh glb out clip:t H Z headZ : four views at once
i=0; for a in "-82,5" "-35,6" "90,30"; do H=$4 Z=$5 RES=900 python3 /root/dune/zglb.py $1 /tmp/w$i$$.jpg $3 0 $a >/dev/null 2>&1 & i=$((i+1)); [ $i = 2 ] && wait; done; H=.95 Z=$6 RES=900 python3 /root/dune/zglb.py $1 /tmp/w3$$.jpg $3 0 -60,5 >/dev/null 2>&1; wait
python3 -c "
from PIL import Image
o=Image.new('RGB',(1800,1800)); [o.paste(Image.open('/tmp/w%d$$.jpg'%k),(k%2*900,k//2*900)) for k in range(4)]; o.save('$2',quality=90)"
