"""vergleich.py out.jpg painting model.png modelcrop(x0,y0,x1,y1) game.png gamecrop"""
import sys; from PIL import Image,ImageDraw,ImageFont
o_,pa,m,mc,g,gc=sys.argv[1:]; W=1500; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); bg=(38,37,36)
def fit(im,h): return im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
p=Image.open(pa).convert('RGBA'); q=Image.new('RGBA',p.size,bg+(255,)); q.alpha_composite(p); p=fit(q.convert('RGB'),900); c=lambda s:tuple(map(int,s.split(',')))
m=fit(Image.open(m).convert('RGB').crop(c(mc)),900); g=Image.open(g).convert('RGB').crop(c(gc)); g=g.resize((W,round(g.height*W/g.width)),Image.LANCZOS)
o=Image.new('RGB',(W,60+900+60+900+60+g.height),bg); d=ImageDraw.Draw(o); y=0
for t,i in(('Painting',p),('3D model, close up in the game',m),('3D model from the normal game camera',g)): d.text((24,y+10),t,font=f,fill=(236,228,214)); o.paste(i,((W-i.width)//2,y+60)); y+=60+i.height
o.save(o_,quality=90)
