# neben.sh file.glb out.jpg sheet.png H Z : model front, left side, back under the painted sheet
f=$1;o=$2; i=0; for a in -90 0 90 -50; do H=$4 Z=$5 RES=800 python3 zglb.py $f /tmp/n$i$$.jpg ${C:-x:0} 0 $a,4 >/dev/null 2>&1 & i=$((i+1)); [ $i = 2 ] && wait; done; wait
python3 -c "
from PIL import Image
s=Image.open('$3').convert('RGB'); I=[Image.open('/tmp/n%d$$.jpg'%i) for i in range(4)]; h=int(s.height*3200/s.width); o=Image.new('RGB',(3200,800+h)); o.paste(s.resize((3200,h)),(0,0)); [o.paste(x,(k*800,h)) for k,x in enumerate(I)]; o.resize((2000,int((800+h)/1.6))).save('$o',quality=92)"
