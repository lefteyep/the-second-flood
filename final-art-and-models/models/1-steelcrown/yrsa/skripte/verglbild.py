"""the two comparison pictures (face, whole figure) for the project folder"""
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
def bild(L,h,out):
    L=[(t,m.convert('RGB').resize((int(m.width*h/m.height),h),3)) for t,m in L]; X=Image.new('RGB',(sum(m.width for _,m in L)+10*(len(L)-1),h+56),(35,35,38)); d=ImageDraw.Draw(X); x=0
    for t,m in L: X.paste(m,(x,56)); d.text((x+12,10),t,font=f,fill=(235,235,235)); x+=m.width+10
    X.save(out,quality=92)
b=Image.open('b8.jpg'); g=Image.open('ton8-gesicht.jpg'); s=Image.open('k5/s5.jpg'); t=Image.open('ton8.jpg'); z=Image.open('z8/c.jpg').crop((1206,207,1656,927)); K=Image.open('/mnt/project-files/footmen/bilder/v3/yrsa-koepfe-b.png').convert('RGB'); Z='/mnt/project-files/footmen/modelle/yrsa/bilder/'
k=.427/.418; Kf=K.resize((int(K.width*k),int(K.height*k)),3); c=lambda i:s.crop((660*i,760,660*i+650,1510)); u=lambda i:g.crop((1077*i,0,1077*i+1057,1220)); q=lambda x,w=325:Kf.crop((int(x*k)-w,0,int(x*k)+w,750))
bild([('Painting',q(317,322)),('3D model',c(0)),('3D model, clay',u(1)),('Painting',q(850)),('3D model',c(1)),('3D model, clay',u(3))],750,Z+'runde8-gesicht.jpg')
bild([('Painting',b.crop((0,0,626,1220))),('3D model',b.crop((640,0,1266,1220))),('3D model, clay',t.crop((646,0,1272,1220))),('In the game, close',z)],1220,Z+'runde8-figur.jpg')
