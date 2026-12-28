# schau.sh glb out.jpg sheet.png "Name" clip:t H Z : painting above, 3D model below (sheet-like views, soft grey)
f=$1; i=0; for a in "-90,4" "0,4" "90,4" "-50,6"; do H=$6 Z=$7 RES=900 python3 zglb.py $f /tmp/k$i$$.jpg $5 0 $a >/dev/null 2>&1 & i=$((i+1)); [ $i = 2 ] && wait; done; H=.95 Z=$8 RES=900 python3 zglb.py $f /tmp/k4$$.jpg $5 0 -55,6 >/dev/null 2>&1 & wait
python3 - "$2" "$3" "$4" $$ <<'P'
import sys; from PIL import Image,ImageDraw,ImageFont
o,s,n,p=sys.argv[1:]; s=Image.open(s).convert('RGB'); I=[Image.open(f'/tmp/k{i}{p}.jpg') for i in range(5)]; W=2600; h=int(s.height*W/s.width); w=W//4; g=I[0].getpixel((5,5)); H=70+h+70+w+0; c=Image.new('RGB',(W,H),(60,62,66)); c.paste(s.resize((W,h)),(0,70)); [c.paste(x.resize((w,w)),(k*w,140+h)) for k,x in enumerate(I[:4])]; d=ImageDraw.Draw(c); F=ImageFont.load_default(46); d.text((24,8),'Painting: '+n,font=F,fill='white'); d.text((24,h+78),'3D model',font=F,fill='white'); c.save(o,quality=90); I[4].save(o.replace('.jpg','-face.jpg'),quality=92)
P
