# viel.sh file.glb out.jpg clip:t : front, back and head close up
f=$1;o=$2;c=$3; HZ=${HZ:-1.5}; H=2.5 Z=1.1 RES=900 python3 zglb.py $f /tmp/v1$$.jpg $c 0 -40,8 >/dev/null 2>&1 & 
H=2.5 Z=1.1 RES=900 python3 zglb.py $f /tmp/v2$$.jpg $c 0 145,8 >/dev/null 2>&1 & H=1.0 Z=$HZ RES=900 python3 zglb.py $f /tmp/v3$$.jpg $c 0 -45,8 >/dev/null 2>&1 & wait
python3 -c "
from PIL import Image
I=[Image.open('/tmp/v%d$$.jpg'%i) for i in (1,2,3)];o=Image.new('RGB',(2700,900));[o.paste(i,(k*900,0)) for k,i in enumerate(I)];o.save('$o',quality=90)"
