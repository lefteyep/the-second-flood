# Zuschnitte der Konzeptbilder für Menü und Porträts -> game/assets/ui/art
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
from scipy import ndimage as ni
R='/root/fw/ref/'; O='/root/fw/game/assets/ui/art/'
def save(im,n,q=82): im.convert('RGB' if im.mode!='RGBA' else 'RGBA').save(O+n+'.webp',quality=q,method=6)
k=Image.open(R+'01-schluesselbild.jpg').convert('RGB'); k=k.resize((2048,1152),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2)); save(k,'titel',80)
v=Image.open(R+'10-volkswahl.jpg').convert('RGB'); print(v.size)
s=v.width/2000
hu=v.crop((0,0,int(975*s),int(1000*s))).resize((1053,1080),Image.LANCZOS); or_=v.crop((int(1035*s),0,v.width,int(1000*s))).resize((1042,1080),Image.LANCZOS)
save(hu,'volk_Human',80); save(or_,'volk_Orc',80)
h=Image.open(R+'05-helden.jpg').convert('RGB'); s=h.width/2000
def P(im,cx,cy,r,n,bg):
    c=im.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))).resize((320,320),Image.LANCZOS)
    save(c.filter(ImageFilter.UnsharpMask(1.2,50,2)),n,86)
# Freistellen: Grund ist fast einfarbig grau
a=np.asarray(h).astype(np.float32); 
sat=a.max(2)-a.min(2); lum=a.mean(2)
bgl=ni.gaussian_filter(lum,40)
cand=(sat<9)&(lum>150)&(lum<205)
g=ni.gaussian_gradient_magnitude(lum,1.0)<5
cand&=g
lab,n=ni.label(cand); 
seed=set(np.unique(lab[:40,:]))-{0}
sizes=ni.sum(cand,lab,range(n+1)); 
keep=[i for i in range(1,n+1) if i in seed or sizes[i]>2500]
bg=np.isin(lab,keep); bg=ni.binary_dilation(bg,iterations=2)
al=1-ni.gaussian_filter(bg.astype(np.float32),1.3); al=np.clip((al-.30)/.6,0,1)
gr=np.array([178.,178.,178.])
loc=np.median(a[(bg)],0); gr=loc
for x0,y0,x1,y1 in [(262,75,345,205),(498,240,562,470),(1852,140,1935,345),(1558,205,1660,372),(1590,430,1650,600)]:
    q=(slice(int(y0*s),int(y1*s)),slice(int(x0*s),int(x1*s))); d=np.abs(a[q]-gr).max(2); al[q]=np.minimum(al[q],np.clip((d-14)/60,0,1))
al3=np.maximum(al,.25)[...,None]; rgb=np.clip((a-(1-al3)*gr)/al3,0,255)
# (Mitte x, oben y, Breite, Hoehe, Kopf (x,y,r), Ausschluss-Rechtecke)  im 2000er-Mass
H={'HE_Captain':(140,90,300,420,(147,180,72),[(268,0,900,900)]),
'HE_StormMage':(400,55,330,462,(415,270,88),[(0,0,240,900),(0,325,262,900),(560,0,900,900)]),
'HE_WarPriest':(752,160,392,470,(755,262,88),[(0,0,563,900),(0,345,572,900),(957,0,2000,900)]),
'HE_Warlord':(1178,90,470,560,(1178,195,100),[(0,0,943,900),(1362,425,2000,900),(1415,0,2000,900)]),
'HE_BladeDancer':(1530,195,392,480,(1530,268,78),[(0,0,1360,900),(0,0,1418,400),(1676,0,2000,585),(1735,0,2000,900)]),
'HE_Shaman':(1838,140,330,440,(1828,300,98),[(0,0,1674,900),(0,545,1715,900),(0,575,1760,900)])}
def region(x0,y0,w,h,ex,lim=1200):
    X0,Y0,W_,H_=[int(round(q*s)) for q in (x0,y0,w,h)]
    out=np.zeros((H_,W_,4),np.float32); A=al.copy()
    for e in ex: A[int(e[1]*s):int(e[3]*s),max(0,int(e[0]*s)):int(e[2]*s)]=0
    ys,xs=max(0,Y0),max(0,X0); ye,xe=min(A.shape[0],Y0+H_),min(A.shape[1],X0+W_)
    m=A[ys:ye,xs:xe]; lab,n=ni.label(m>.4)
    if n:
        sz=ni.sum(m>.4,lab,range(n+1)); main=int(np.argmax(sz)); ok=lab==main
        m=m*(ni.binary_dilation(ok,iterations=3)|((sz[lab]<lim)&(lab>0)&(sz[lab]>30)))
    out[ys-Y0:ye-Y0,xs-X0:xe-X0,:3]=rgb[ys:ye,xs:xe]; out[ys-Y0:ye-Y0,xs-X0:xe-X0,3]=m*255
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')
def backdrop(sz,c0,c1):
    y,x=np.mgrid[0:sz,0:sz]/sz; d=np.clip(np.hypot(x-.42,y-.35)/.85,0,1)[...,None]
    rng=np.random.default_rng(3); nz=ni.gaussian_filter(rng.normal(size=(sz,sz)),14); nz/=abs(nz).max()
    b=(np.array(c0)*(1-d)+np.array(c1)*d)*(1+nz[...,None]*.35); return Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
BG={'Human':((92,122,168),(10,16,32)),'Orc':((150,62,30),(20,7,5))}
def shade(im):
    a=np.asarray(im).astype(np.float32); h=a.shape[0]; y=np.linspace(0,1,h)[:,None]
    a[...,:3]*=np.clip(1.12-.45*y,0,2)[...,None]; return Image.fromarray(np.clip(a,0,255).astype(np.uint8),im.mode)
for i,(n,(cx,yt,w,hh,(fx,fy,fr),ex)) in enumerate(H.items()):
    c=region(cx-w/2,yt,w,hh,ex,7000 if n=="HE_StormMage" else 1200); c=c.resize((int(560*w/hh) if False else 480,int(480*hh/w)),Image.LANCZOS); save(shade(c),'held_'+n,84)
    race='Human' if i<3 else 'Orc'
    q=region(fx-fr,fy-fr,2*fr,2*fr,ex).resize((288,288),Image.LANCZOS)
    b=backdrop(288,*BG[race]); b.alpha_composite(q); save(ImageEnhance.Contrast(b.convert('RGB')).enhance(1.08).filter(ImageFilter.UnsharpMask(1.2,60,2)),'portrait_'+n,88)
# die beiden grossen Portraits der Volkswahl sind schaerfer
def big(cx,cy,r,n):
    t=v.width/2000; c=v.crop(tuple(int(z*t) for z in (cx-r,cy-r,cx+r,cy+r))).resize((288,288),Image.LANCZOS); save(c.filter(ImageFilter.UnsharpMask(1,50,2)),n,88)
big(690,270,215,'portrait_HE_Captain'); big(1330,290,262,'portrait_HE_Warlord')
