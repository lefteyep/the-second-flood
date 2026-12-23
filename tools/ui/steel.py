# Stahlfläche (kachelbar) und Rahmenecke für die Tafeln
import numpy as np; from scipy import ndimage as ni; from PIL import Image, ImageDraw, ImageFilter
O='/root/fw/game/assets/ui/'
r=np.random.default_rng(7); n=512; w=lambda a,s:ni.gaussian_filter(a,s,mode='wrap')
def nz(s): a=w(r.normal(size=(n,n)),s); return (a-a.mean())/a.std()
h=nz(26)*.5+nz(9)*.33+nz(3)*.12+w(r.normal(size=(n,n)),(0.4,9))*.5   # Hammerschlag + Bürstung
for _ in range(46): # Kratzer
    x,y=r.integers(0,n,2); L=r.integers(20,120); a=r.uniform(-.5,.5); t=np.arange(L); h[(y+(t*np.sin(a)).astype(int))%n,(x+(t*np.cos(a)).astype(int))%n]-=r.uniform(.3,1)
gy,gx=np.gradient(h); l=-(gx*.6+gy*.8); l/=l.std(); v=.5+l*.07+nz(40)*.035
c=np.stack([v*37,v*43,v*56],-1)*1.0+np.array([4,5,8]); Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(O+'stahl.webp',quality=80,method=6)
# 9-Teile-Rahmen: dunkler Falz, Goldleiste mit Fase, Eckbeschlag. 192 px, Rand 48
S=4; N=192*S; im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); H=np.zeros((N,N))
def rect(i,wd,cut): # Rahmenlinie mit abgeschrägten Ecken
    m=Image.new('L',(N,N),0); q=ImageDraw.Draw(m)
    def poly(k): k*=S; c=cut*S; e=N-1-k; return [(k+c,k),(e-c,k),(e,k+c),(e,e-c),(e-c,e),(k+c,e),(k,e-c),(k,k+c)]
    q.polygon(poly(i),fill=255); q.polygon([(x,y) for x,y in poly(i+wd)],fill=0); return np.asarray(m)/255.
line=rect(4,3.2,9); inner=rect(10.5,1.1,7); dark=rect(0,14,9)
corner=np.zeros((N,N))
m=Image.new('L',(N,N),0); q=ImageDraw.Draw(m)
for fx in (0,1):
    for fy in (0,1):
        f=lambda pts:[(((x*S) if not fx else N-1-x*S),((y*S) if not fy else N-1-y*S)) for x,y in pts]
        q.polygon(f([(4,13),(13,4),(40,4),(36,9),(24,10),(20,15),(15,20),(10,24),(9,36),(4,40)]),fill=255)
        q.ellipse(tuple(sorted(f([(11,11),(17.5,17.5)])[i][0] for i in (0,1)))[:1]+tuple(sorted(f([(11,11),(17.5,17.5)])[i][1] for i in (0,1)))[:1]+tuple(sorted(f([(11,11),(17.5,17.5)])[i][0] for i in (0,1)))[1:]+tuple(sorted(f([(11,11),(17.5,17.5)])[i][1] for i in (0,1)))[1:],fill=255)
corner=np.asarray(m)/255.
gold=np.maximum(line,np.maximum(corner,inner*.55)); hh=ni.gaussian_filter(np.maximum(line,corner),2.2*S/2); gy,gx=np.gradient(hh); li=-(gx*.55+gy*.85); li/=np.abs(li).max()
base=np.array([176,134,66.]); g=np.clip(base*(1+li[...,None]*1.15)*(0.86+.14*ni.zoom(r.normal(size=(24,24)),N/24,order=1)[...,None]),0,255)
g=np.where(li[...,None]>.45,g*.7+np.array([255,232,170])*.3,g)
A=np.clip(np.maximum(gold,dark*.62),0,1); C=g*gold[...,None]+np.array([6,8,13])*(1-gold[...,None])
o=Image.fromarray(np.dstack([C,A*255]).clip(0,255).astype(np.uint8),'RGBA').resize((192,192),Image.LANCZOS); o.save(O+'rahmen.webp',quality=92,method=6)
b=Image.new('RGBA',(400,300),(40,46,60,255)); b2=o.resize((192,192)); b.alpha_composite(b2,(20,20)); b.save('/root/fw/shots/ui/rahmen.png')
