import batur as M; from PIL import Image,ImageDraw,ImageFont
s=Image.open(M.SHEET).convert('RGB'); a=Image.open('/tmp/cmp/a2.png').convert('RGB'); n=Image.open('/tmp/cmp/n2.png').convert('RGB'); print(M.CX,M.ROW,s.size)
def cr(cx,cy,w,x0=0,x1=9999):
    G=(110,110,110); q=Image.new('RGB',(w,w),s.getpixel((900,8))); X=int(cx-w/2);Y=int(cy-w/2); a_,b_=max(x0,X,0),min(x1,X+w,s.width); q.paste(s.crop((a_,max(Y,0),b_,min(Y+w,s.height))),(a_-X,max(Y,0)-Y)); return q.resize((900,900),3)
B=[cr(M.CX[0],M.ROW-800,690,0,462),cr(M.CX[1]+11,M.ROW-800,690,464,838),cr(M.CX[0]-90,M.ROW-400,330),cr(M.CX[1]-45,M.ROW-560,270)]
S=620; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); g=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
o=Image.new('RGB',(S*3+20,70+4*(S+44)),(28,26,24)); d=ImageDraw.Draw(o)
for i,t in enumerate(('PAINTING','3D BEFORE','3D NOW')): d.text((i*(S+10)+16,16),t,font=f,fill=(240,225,200))
for k,t in enumerate(('Horns, bedroll, collar and braid from the front','From the side: rolled wool end, closer to the back','Hip stakes and knitted coat','Forearm: veins and weathered skin')):
    y=70+k*(S+44); d.text((16,y+7),t,font=g,fill=(200,190,170))
    for i,q in enumerate((B[k],a.crop((900*k,0,900*k+900,900)),n.crop((900*k,0,900*k+900,900)))): o.paste(q.resize((S,S),1),(i*(S+10),y+40))
o.save('/tmp/cmp/v.jpg',quality=92); print(o.size)
