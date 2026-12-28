"""python verg.py <ortho.jpg> <out.jpg> <title:picture[:x0,y0,x1,y1]> ... : painting over model on the left, game pictures on the right, labelled"""
import sys; from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); o=Image.open(sys.argv[1]).convert('RGB'); H=o.height//2; h=900; w=round(o.width*h/H); L=[]
for a in sys.argv[3:]:
    t,f,*c=a.split(':'); i=Image.open(f).convert('RGB'); i=i.crop([int(v) for v in c[0].split(',')]) if c else i; L.append((t,i))
r=sum(i.height/i.width for _,i in L); W2=int((1820-20*(len(L)-1))/r); m=Image.new('RGB',(w+20+W2,1820),(24,24,26)); d=ImageDraw.Draw(m)
def lab(x,y,t): b=d.textbbox((x,y),t,font=F); d.rectangle((b[0]-8,b[1]-6,b[2]+8,b[3]+8),fill=(0,0,0)); d.text((x,y),t,font=F,fill=(235,232,225))
m.paste(o.crop((0,0,o.width,H)).resize((w,h),3),(0,0)); m.paste(o.crop((0,H,o.width,2*H)).resize((w,h),3),(0,920)); lab(14,12,'Painting'); lab(14,932,'3D model'); y=0
for t,i in L: i=i.resize((W2,round(W2*i.height/i.width)),3); m.paste(i,(w+20,y)); lab(w+34,y+12,t); y+=i.height+20
m.save(sys.argv[2],quality=90); print(m.size)
