# Baut Fähigkeits- und Kaufsymbole aus Teilen unserer gemalten Blätter: Gegenstand freistellen, gemalte Effekte darüber, gemeinsamer dunkler Grund.
# Aufruf: python3 symbole.py <Ordner mit Quellen> <Zielordner> [Namen ...]
import numpy as np,cv2,sys,os,functools
from scipy import ndimage as nd
from rezepte import R,GRUND
N=512;AUS=232
Q=sys.argv[1]+'/';Z=sys.argv[2]+'/'
@functools.lru_cache(40)
def lade(n):return cv2.imread(Q+n+'.png').astype(np.float32)
def frei(n,box,art):
    if art=='alpha':
        a=cv2.imread(Q+n+'.png',-1).astype(np.float32);x0,y0,x1,y1=box or (0,0,a.shape[1],a.shape[0]);return a[y0:y1,x0:x1,:3],a[y0:y1,x0:x1,3]/255
    a=lade(n);h,w,_=a.shape;box=box or (0,0,w,h);x0,y0,x1,y1=box;c=a[y0:y1,x0:x1]
    if art=='bild':return c,np.ones(c.shape[:2],np.float32)
    if art=='magenta':
        al=1-np.clip((np.minimum(c[...,0],c[...,2])-c[...,1]-40)/90,0,1);f=c.copy();lim=c[...,1]+12
        k=al<.98;f[...,0]=np.where(k,np.minimum(f[...,0],lim),f[...,0]);f[...,2]=np.where(k,np.minimum(f[...,2],lim+10),f[...,2]);return f,al
    # grauer Grund, je Zeile leicht verlaufend
    rand=np.concatenate([a[:12].reshape(-1,3),a[-12:].reshape(-1,3)]);g0=np.median(a[:12].reshape(-1,3),0);g1=np.median(a[-12:].reshape(-1,3),0)
    t=np.linspace(0,1,h)[y0:y1,None,None];bg=g0*(1-t)+g1*t
    d0=np.abs(c-bg).max(2);m=d0<16
    if m.sum()>400:
        yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(np.float32);B=np.stack([np.ones_like(xx),xx/500,yy/500],-1);i=np.flatnonzero(m)[::7];k,*_=np.linalg.lstsq(B.reshape(-1,3)[i],c.reshape(-1,3)[i],rcond=None);bg=B@k
    d=np.abs(c-bg).max(2);flach=(nd.uniform_filter(d,5)<9)&(d<13);lab,n_=nd.label(flach);s=np.bincount(lab.ravel());r=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1])
    g=np.array([k>0 and ((k in r and s[k]>50) or s[k]>260) for k in range(n_+1)]);hart=g[lab]
    st=nd.binary_dilation(hart,iterations=4)&~hart;al=np.ones(c.shape[:2],np.float32);al[hart]=0;al[st]=np.clip((d[st]-7)/28,0,1)
    f=np.clip((c-(1-al[...,None])*bg)/np.maximum(al[...,None],.2),0,255)
    v,k=nd.label(al>.4) # nur das groesste Stück und was fast so gross ist
    if k>1:
        s=np.bincount(v.ravel());s[0]=0;ok=s>=s.max()*(.02 if art=='alle' else .3);al=al*nd.binary_dilation(ok[v],iterations=3)
    return f,al
def setze(im,al,gr,pos,win,spiegel):
    if spiegel:im=im[:,::-1];al=al[:,::-1]
    h,w=al.shape;s=gr*N/max(h,w);M=cv2.getRotationMatrix2D((w/2,h/2),win,s);M[0,2]+=pos[0]*N-w/2;M[1,2]+=pos[1]*N-h/2
    if s<.7:k=.42/s;im=cv2.GaussianBlur(im,(0,0),k);al=cv2.GaussianBlur(al,(0,0),k)
    kw=dict(flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    p=cv2.warpAffine(im*al[...,None],M,(N,N),**kw);q=cv2.warpAffine(al,M,(N,N),**kw).clip(0,1);return p/np.maximum(q[...,None],.02),q
def kurve(im,st):# mehr Tiefe und Mitten, ohne Schwarz abzuschneiden
    l=im@np.array([.11,.59,.3],np.float32)/255;l2=np.clip(l,0,1)**.86;l2=l2+(l2-.36)*st*4*l2*(1-l2);k=np.clip(l2,0.008,1)/np.maximum(l,.012);o=im*k[...,None];g=o@np.array([.11,.59,.3],np.float32);return np.clip(g[...,None]+(o-g[...,None])*1.12,0,255)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/N
def grund(farbe,seed):
    c=np.array(GRUND[farbe],np.float32)[::-1];rs=np.random.default_rng(seed);t=sum(cv2.resize(rs.normal(0,1,(k,k)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*w for k,w in((4,.5),(9,.4),(22,.2),(60,.09)))
    g=.2+.62*np.exp(-(((xx-.42)/.42)**2+((yy-.4)/.42)**2));g*=1+.26*t;return np.clip(c*g[...,None],0,255)
def baue(name):
    farbe,ebenen=R[name];FREI=farbe is None;maske=None;farbe=farbe or 'neutral';im=grund(farbe,abs(hash(name))%9999 if False else sum(map(ord,name)))
    for e in ebenen:
        a=dict(gr=.9,pos=(.5,.5),win=0,sp=0,st=1.,farbe=None,hell=1.,kon=.5,art='grau',schein=None,sch=.75);a.update(e)
        if 'fx' in a:
            s=lade(a['fx']);x0,y0,x1,y1=a.get('box',(0,0,s.shape[1],s.shape[0]));c=s[y0:y1,x0:x1]
            c=np.clip(c-8,0,255)
            if a['farbe']:
                l=c.max(2)/255;f=np.array(a['farbe'],np.float32)[::-1];c=np.clip(f*(l**.9)[...,None]*1.15+255*(np.clip(l-.72,0,1)/.28)[...,None]*.75,0,255)
            p,q=setze(c,np.ones(c.shape[:2],np.float32),a['gr'],a['pos'],a['win'],a['sp']);p=np.clip(p*q[...,None],0,255)*a['st']
            im=255-(255-im)*(255-np.clip(p,0,255))/255
            if a.get('glut',1):w=cv2.GaussianBlur(cv2.resize(p,(128,128),interpolation=cv2.INTER_AREA),(0,0),7);im=im+cv2.resize(w,(N,N))*.45
            continue
        c,al=frei(a['q'],a.get('box'),a['art'])
        if a.get('oval'):
            hh,ww=al.shape;Y,X=np.mgrid[0:hh,0:ww].astype(np.float32);al=al*np.clip((1-np.hypot((X/ww-.5)/.5,(Y/hh-.52)/.5)**3)*9,0,1)
        p,q=setze(c,al,a['gr'],a['pos'],a['win'],a['sp']);p=kurve(p,a['kon'])*a['hell']
        if a['farbe']:
            l=p@np.array([.11,.59,.3],np.float32);f=np.array(a['farbe'],np.float32)[::-1];p=p*.35+.65*np.clip(l[...,None]*f/140,0,255)
        if a['art']=='bild':
            r=.16;m=np.clip(np.minimum.reduce([xx,yy,1-xx,1-yy])/r+.25,0,1);im=im*(1-q[...,None])+p*q[...,None];im*=(.45+.55*m)[...,None];continue
        sh=cv2.GaussianBlur(np.roll(q,(14,10),(0,1)),(0,0),13);im=im*(1-a['sch']*sh[...,None]*.85)
        if a['schein']:w=cv2.GaussianBlur(q,(0,0),20)*(1-q);im=im+np.array(a['schein'],np.float32)[::-1]*w[...,None]*.62
        # gemeinsames Licht: links oben hell, rechts unten schmale Kante
        b=cv2.GaussianBlur(q,(0,0),3.2);li=np.clip((b-np.roll(b,(5,5),(0,1)))*2.2,0,1)*q;re=np.clip((b-np.roll(b,(-4,-5),(0,1)))*2,0,1)*q
        rf=np.array(a['schein'] or GRUND[farbe],np.float32)[::-1];rf=rf/rf.max()*235
        p=p*(1.12-.3*(xx*.5+yy*.5))[...,None];p=p+(np.array([225,238,245])-p)*li[...,None]*.38;p=p+(rf-p)*re[...,None]*.45
        q=q[...,None];im=im*(1-q)+p*q;maske=q if maske is None else np.maximum(maske,q);roh=p
    if FREI:
        o=np.dstack([np.clip(roh,0,255),maske*255]).astype(np.uint8);o=cv2.resize(o,(256,256),interpolation=cv2.INTER_AREA);cv2.imwrite(Z+name+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,90]);return
    v=np.clip(1.12-1.1*np.maximum(np.hypot(xx-.5,yy-.5)-.42,0)/.3,.3,1.);im=im*v[...,None]
    im=np.clip(im,0,255).astype(np.uint8);o=cv2.resize(im,(AUS,AUS),interpolation=cv2.INTER_AREA).astype(np.float32);o+=(o-cv2.GaussianBlur(o,(0,0),.9))*.45
    cv2.imwrite(Z+name+'.webp',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
if __name__=='__main__':
    os.makedirs(Z,exist_ok=True)
    for n in (sys.argv[3:] or R):baue(n)
