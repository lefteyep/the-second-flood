"""python3 paare.py NAME TITEL out.jpg : model and painting next to each other, view by view"""
import sys,json; from PIL import Image,ImageDraw,ImageFont
n,ti,out=sys.argv[1:4]; K=json.load(open(f'bl/{n}-kameras.json'))['ansichten']; a=Image.open(f'bl/neu/{n}.png').convert('RGB'); b=Image.open(f'bl/{n}-gemalt-b.png').convert('RGB'); F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s); L=dict(vorn='von vorn',hinten='von hinten',links='von links',rechts='von rechts')
P=[]
for k in K:
    x0,y0,x1,y1=k['kasten']; bx=(max(x0-6,0),max(y0-10,0),min(x1+6,a.width),min(y1+10,a.height)); u,v=a.crop(bx),b.crop(bx); w=Image.new('RGB',(u.width*2+16,u.height+44),(128,)*3); w.paste(u,(0,44)); w.paste(v,(u.width+16,44)); d=ImageDraw.Draw(w)
    for x,t in((u.width/2,'Modell'),(u.width*1.5+16,'Gemälde')): d.text((x,22),t,(255,255,255) if t=='Modell' else (255,214,140),F(22),anchor='mm')
    P.append((w,L[k['name']]))
W=max(P[0][0].width+P[1][0].width,P[2][0].width+P[3][0].width)+90; h=P[0][0].height+40; im=Image.new('RGB',(W,h*2+50),(100,)*3); d=ImageDraw.Draw(im); d.text((W/2,26),ti,(255,255,255),F(28),anchor='mm')
for r in range(2):
    q=P[r*2:r*2+2]; gap=(W-sum(p[0].width for p in q))/3; x=gap
    for w,l in q: im.paste(w,(int(x),50+r*h+30)); d.text((x+w.width/2,50+r*h+15),l,(230,230,230),F(20),anchor='mm'); x+=w.width+gap
im.save(out,quality=91); print(im.size)
