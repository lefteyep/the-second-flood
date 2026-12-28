"""python vergl.py sheet.png c.png game.png out.jpg 'NAME' x0,y0,x1,y1 : labelled comparison: painted sheet on top, model below at the same size, game light at the bottom"""
import sys; from PIL import Image,ImageDraw,ImageFont
sh,c,g,out,name,box=sys.argv[1:7]; W=1900; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); H=48
s0=Image.open(sh).convert('RGB'); q=[int(v) for v in box.split(',')]; a=Image.new('RGB',(q[2]-q[0],q[3]-q[1]),s0.getpixel((4,4))); a.paste(s0.crop((max(q[0],0),q[1],q[2],q[3])),(max(-q[0],0),0)); a=a.resize((W,a.height*W//a.width),3); b=Image.open(c).convert('RGB'); b=b.resize((W,b.height*W//b.width),3); g=Image.open(g).convert('RGB'); g=g.resize((W,g.height*W//g.width),3)
if len(sys.argv)>7: y0,y1=[float(v) for v in sys.argv[7].split(',')]; g=g.crop((0,int(y0*g.height),W,int(y1*g.height)))
m=Image.new('RGB',(W,a.height+b.height+g.height+3*H),(24,26,28)); d=ImageDraw.Draw(m); y=0
for t,i in((f'Painting: {name}',a),('3D model',b),('3D model in the game',g)): d.text((20,y+7),t,font=f,fill=(235,230,215)); m.paste(i,(0,y+H)); y+=H+i.height
m.save(out,quality=90); print(m.size)
