from PIL import Image,ImageDraw,ImageFont
import glob,numpy as np
E='/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/'
L=[('salz','23-salz-held-real-2','Skull hyena hero',.243),('hyk','24-hyaene-krieger-b-real','Hyena warrior',.245),('wolf','25-wolf-klinge-real','Blade wolf',.246),('werf','27-speerwerfer-real','Tusk thrower',.236),('rufer','26-salz-rufer-real','Salt caller',.25)]
f=ImageFont.truetype((glob.glob('/usr/share/fonts/**/*Sans*Regular.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*ans*.ttf',recursive=True))[0],34)
def fit(p):       # figure cut out to its own size on an even ground
    a=np.asarray(p).astype(int); bg=np.median(a[:, :6].reshape(-1,3),0); m=np.abs(a-bg).sum(2)>70; y=np.where(m.sum(1)>6)[0]; x=np.where(m.sum(0)>6)[0]; p=p.crop((max(x[0]-6,0),max(y[0]-6,0),min(x[-1]+6,p.width),min(y[-1]+6,p.height))); r=min(612/p.width,670/p.height); p=p.resize((int(p.width*r),int(p.height*r)),3); c=Image.new('RGB',(632,700),tuple(int(v) for v in bg)); c.paste(p,((632-p.width)//2,690-p.height)); return c
W=640;o=Image.new('RGB',(5*W+90,1480),(58,60,64)); d=ImageDraw.Draw(o)
for k,(b,s,t,q) in enumerate(L):
    x=90+k*W; p=Image.open(E+s+'.png').convert('RGB'); o.paste(fit(p.crop((0,0,int(p.width*q),p.height))),(x,60)); o.paste(fit(Image.open(f'/tmp/u_{b}.jpg')),(x,768)); d.text((x+10,10),t,font=f,fill='white')
for y,t in((410,'Painting'),(1120,'3D model')):
    q=Image.new('RGB',(300,50),(58,60,64)); ImageDraw.Draw(q).text((60,4),t,font=f,fill='white'); o.paste(q.rotate(90,expand=True),(20,y-150))
o.save('/root/dune/uebersicht.jpg',quality=92)
