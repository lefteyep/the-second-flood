# Große Fassung von ../../menue/einheit/helden.py für 4K: gleiche Masken und Töne, Feinheiten aus der verdoppelten Vorlage (/tmp/s2, sr.py).
# Aufruf: helden_gross.py <volk> <Zielordner>. held_ 800x1120, portrait_ 448x448, volk_ 2106x2160
import numpy as np,cv2,os,sys
from scipy import ndimage as nd
from PIL import Image,ImageFilter,ImageEnhance
H='/mnt/project-files/footmen/bilder/v6/menue/einheit/';sys.path.insert(0,H);Z=sys.argv[2]+'/';GR='/tmp/s2/';D=H+'../';E=D+'ergebnis/';F=H+'fertig/';S=H+'../../../v5/elfen/'
from angleichen import angleichen
# Volk: Heldenbild, Volksbild, Dateiname Volk, [(Name, Gesicht x, y, Ausschnitt)]
V={'steelcrown':(E+'steelcrown-helden-c.png',E+'steelcrown-volk.png','Human',[('HE_Captain',254,245,330),('HE_StormMage',773,215,330),('HE_WarPriest',1278,205,330)]),
'greentusk':(E+'greentusk-helden-d.png',E+'greentusk-volk-b.png','Orc',[('HE_Warlord',273,320,380),('HE_BladeDancer',715,365,330),('HE_Shaman',1252,415,370)]),
'silentwing':(S+'oberflaeche/drei-helden.png',S+'volkswahl-silentwing.png','Elf',[('HE_Warden',284,185,340),('HE_MothSeer',775,205,370),('HE_Huntress',1264,200,330)]),
'nightsworn':(E+'nightsworn-helden-b.png',E+'nightsworn-volk-b.png','Undead',[('HE_GraveKing',262,235,380),('HE_Mourner',773,225,350),('HE_Gaoler',1288,250,370)]),
'tideshell':(E+'tideshell-helden.png',E+'tideshell-volk-b.png','Tideshell',[('HE_Iva',406,240,430),('TS_ShieldSoldier',1110,250,360)]),
'bronzehorn':(E+'bronzehorn-helden.png',E+'bronzehorn-volk.png','Bronzehorn',[('HE_Tarek',258,215,370),('HE_Nara',783,240,330),('BH_MaskWarrior',1284,270,370)]),
'dunefang':(E+'dunefang-helden-b.png',E+'dunefang-volk-c.png','Dunefang',[('HE_Rauk',272,260,380),('HE_Hekka',797,270,380),('DF_HyenaWarrior',1282,265,370)])}
HAAR={'steelcrown':[(140,85,360,300)]}
for v in ('tideshell','bronzehorn','dunefang'): # dunkles Haar und Fell: Bereich um den Kopf
    HAAR[v]=[(max(0,x-q*52//100),max(0,y-q//2),x+q*(25 if n=='HE_Nara' else 52)//100,y+q*(40 if n in('HE_Iva','HE_Tarek','HE_Nara') else 24)//100) for n,x,y,q in V[v][3] if n!='TS_ShieldSoldier' and n!='HE_Shaman']
# Einzelne Heldenbilder 29 bis 36 (Hochformat): helden_gross.py haldor|bram|batur|varga <Ziel>, Vergrößerung /tmp/s2/h-<name>.png
G=os.path.dirname(os.path.abspath(__file__))+'/../ergebnis/';RASSE={'haldor':'tideshell','bram':'tideshell','batur':'bronzehorn','varga':'dunefang'}
V.update({'haldor':(G+'29-hero-haldor-b.png','','',[('HE_Haldor',528,505,430)]),'bram':(G+'37-hero-bram-armour-b.png','','',[('HE_Anchor',608,440,430)]),
'batur':(G+'31-hero-batur.png','','',[('HE_Batur',516,520,430)]),'varga':(G+'32-hero-varga.png','','',[('HE_Varga',516,430,480)])})
HAAR.update({'haldor':[(290,360,720,860)],'varga':[(320,110,720,620)],'batur':[(90,560,920,1000)]})
ZF=np.array([4,6,8,10.5,17,30.5,50.5,69,86,95,97.])
def lauf(volk):
    hb,vb,vn,helden=V[volk]
    a=cv2.imread(hb).astype(np.float32);h,w,_=a.shape
    roh=np.median(np.concatenate([a[:20].reshape(-1,3),a[:,:6].reshape(-1,3)]),0)
    # sanfter Verlauf des Grunds: quadratisch an sichere Grundpunkte angepasst
    m=np.abs(a-roh).max(2)<14;m=nd.binary_erosion(m,iterations=4);lab,_=nd.label(m);z=np.bincount(lab.ravel());z[0]=0;m=lab==z.argmax()
    y,x=np.mgrid[0:h,0:w].astype(np.float32);x=x/w-.5;y=y/h-.5
    B=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],-1);i=np.flatnonzero(m)[::23]
    c,*_=np.linalg.lstsq(B.reshape(-1,6)[i],a.reshape(-1,3)[i],rcond=None);bg=B@c
    d=np.abs(a-bg).max(2);flat=(nd.uniform_filter(d,5)<7)&(d<10)
    lab,n=nd.label(flat);rand=set(lab[0])|set(lab[:,0])|set(lab[:,-1]);siz=np.bincount(lab.ravel())
    g=np.array([k>0 and ((k in rand and siz[k]>60) or siz[k]>(130 if volk in('silentwing','greentusk') else 400)) for k in range(n+1)]);hart=g[lab]
    st=nd.binary_dilation(hart,iterations=5)&~hart
    al=np.ones((h,w),np.float32);al[hart]=0;al[st]=np.clip((d[st]-6)/26,0,1)
    for (hx0,hy0,hx1,hy1) in HAAR.get(volk,[]): # lose Haare: Grund zwischen den Strähnen entfernen
        z=np.zeros((h,w),bool);z[hy0:hy1,hx0:hx1]=True;z&=nd.binary_dilation(hart,iterations=30 if volk=='steelcrown' else 9 if volk in RASSE else 46)
        al[z]=np.minimum(al[z],np.clip((d[z]-10)/34,0,1))
    f=np.clip((a-(1-al[...,None])*bg)/np.maximum(al[...,None],.15),0,255)
    rgba=np.dstack([f[...,::-1],al*255]).astype(np.uint8)
    # Farbe der Figur über den Rand hinaus fortsetzen, sonst entsteht ein grauer Saum
    w0=(al>.92).astype(np.float32);roh2=f.copy();voll=roh2*w0[...,None];gew=w0.copy()
    for sg in (2,5,14,40):
        gf=cv2.GaussianBlur(roh2*w0[...,None],(0,0),sg);gg=cv2.GaussianBlur(w0,(0,0),sg);leer=(gew<.5)&(gg>.02);voll[leer]=(gf/np.maximum(gg,1e-4)[...,None])[leer];gew[leer]=1
    voll[gew<.5]=roh2[gew<.5]
    n=angleichen(voll.clip(0,255).astype(np.uint8),st=.5,maske=al>.6,ziel=ZF)
    if volk=='silentwing': # sehr blasse Haut
        l=cv2.cvtColor(n.astype(np.float32)/255,cv2.COLOR_BGR2LAB);l[...,1:]*=1-.2*np.clip(l[...,2]/8,0,1)[...,None];n=(np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR),0,1)*255).astype(np.uint8)
    # gemeinsames Randlicht von rechts hinten: schmale helle Kante, nie weiss
    q=cv2.GaussianBlur(al,(0,0),2.2);kante=np.clip((q-np.roll(q,(2,-4),(0,1)))*3.2,0,1)*np.clip((al-.9)*10,0,1)*np.clip(1.25-np.mgrid[0:h,0:w][0]/h,0,1)
    n=n+(np.array([205,226,238])-n)*kante[...,None]*.2;rgba[...,:3]=n[...,::-1].clip(0,255).astype(np.uint8)
    # doppelte Größe: Töne von oben, feine Zeichnung aus der verdoppelten Vorlage
    gr=cv2.imread(GR+f'h-{volk}.png').astype(np.float32);W2,H2=w*2,h*2;up=lambda q,i=cv2.INTER_CUBIC:cv2.resize(q,(W2,H2),interpolation=i)
    fein=gr-up(a);wt=up(np.clip((cv2.erode(al,np.ones((3,3)))-.5)*2,0,1));rgb=np.clip(up(rgba[...,:3].astype(np.float32))+fein[...,::-1]*wt[...,None]*1.25,0,255)
    ag=np.clip((up(al)-.5)*1.5+.5,0,1);gross=np.dstack([rgb,ag*255]).astype(np.uint8)
    v,_=nd.label(al>.5);sl=nd.find_objects(v);s=np.bincount(v.ravel());s[0]=0
    top=sorted(np.argsort(-s)[:len(helden)],key=lambda k:sl[k-1][1].start)
    # gemeinsamer Grund: Volksfarbe, weiches Licht links oben, unten dunkel
    z=np.asarray(Image.open(F+f'{RASSE.get(volk,volk)}.png').convert('RGB').resize((64,64),Image.BOX)).astype(np.float32);c=z[4:30].reshape(-1,3).mean(0);l=c@np.array([.3,.59,.11],np.float32);c=l+(c-l)*1.35;c*=74/l
    yy,xx=np.mgrid[0:330,0:330].astype(np.float32)/330;g=.42+.75*np.exp(-(((xx-.24)/.55)**2+((yy-.2)/.55)**2));k=np.random.default_rng(3).normal(0,1,(330,330)).astype(np.float32);k=cv2.GaussianBlur(k,(0,0),16);g*=1+.1*k/k.std()
    hint=Image.fromarray(np.clip(c*g[...,None]+np.array([6,7,10]),0,255).astype(np.uint8))
    out=[]
    for k,(name,fx,fy,q) in zip(top,helden):
        mk=nd.binary_dilation(v==k,iterations=3);t=gross.copy();t[...,3]=np.where(cv2.resize(mk.astype(np.uint8),(W2,H2),interpolation=cv2.INTER_NEAREST)>0,t[...,3],0)
        X,Y=sl[k-1][1],sl[k-1][0];im=Image.fromarray(t)
        half=im.crop(tuple(2*k for k in (max(0,X.start-2),max(0,Y.start-6),min(w,X.stop+2),Y.stop)));f2=min(800/half.width,1120/half.height)
        half=half.resize((round(half.width*f2),round(half.height*f2)),Image.LANCZOS)
        L=Image.new('RGBA',(800,1120));L.paste(half,((800-half.width)//2,1120-half.height));L.save(Z+f'held_{name}.webp',quality=86,method=6)
        sp=mk[:,max(0,fx-q//5):fx+q//5].any(1);oben=max(0,int(np.argmax(sp)));unten=fy+q*.42;q=int(max(q*.94,(unten-oben)/.9));y0=int(oben-.09*q)
        c=im.crop(tuple(2*k for k in (fx-q//2,y0,fx-q//2+q,y0+q)));
        if name=='HE_Varga':c.paste((0,0,0,0),(0,0,c.width*8//100,c.height*7//10)) # Widerhaken des Speers
        b=hint.resize((2*q,2*q)).convert('RGBA');b.alpha_composite(c)
        b.convert('RGB').resize((448,448),Image.LANCZOS).save(Z+f'portrait_{name}.webp',quality=88,method=6);out.append((name,s[k],X.start,X.stop,Y.start,Y.stop))
    print(volk,bg[0,0].round(),bg[-1,-1].round(),out,flush=True)
if __name__=='__main__':lauf(sys.argv[1])
