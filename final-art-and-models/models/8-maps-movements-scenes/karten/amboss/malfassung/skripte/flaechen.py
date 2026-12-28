"""Gemalte Flaechen der Amboss-Karte. python3 flaechen.py <zielordner>
bahn_c/bahn_n: Ambossbahn 33 x 33 m, geschmiedete Platten mit Schlagdellen; arm_c/arm_n: Brueckenbelag aus genieteten Eisenbohlen 8 x 16 m;
eisen_c/eisen_n: kachelbares Zundereisen; holz_c/holz_n: kachelbares altes Holz. *_n: R,G = Normale, B = Rauheit"""
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
Z=sys.argv[1]; M='/mnt/project-files/footmen/bilder/v3/material/'; R=np.random.default_rng(5)
lad=lambda n:cv2.cvtColor(cv2.imread(M+n+'.png')[:,:,:3],cv2.COLOR_BGR2RGB).astype(np.float32)/255
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def rausch(n,k,oct=5,rau=.5,w=None):
    w=w or n; o=np.zeros((n,w),np.float32); s=0
    for i in range(oct):
        m=max(2,int(k*2**i)); g=R.random((m+1,m+1)).astype(np.float32); g[-1]=g[0]; g[:,-1]=g[:,0]; x=np.linspace(0,m,w,endpoint=False); y=np.linspace(0,m,n,endpoint=False); o+=cv2.remap(g,*[a.astype(np.float32) for a in np.meshgrid(x,y)],cv2.INTER_CUBIC)*rau**i; s+=rau**i
    return o/s
def zellen(n,w,px,rund=1):
    """Schlagdellen als Punktewolke, 0 am Grat .. 1 in der Mitte"""
    a=int(n*w/px**2); P=R.random((a,2))*[n,w]; h=2; y,x=np.mgrid[0:n:h,0:w:h]; d,_=cKDTree(P).query(np.stack([y.ravel(),x.ravel()],1),2,workers=4); e=np.clip((d[:,1]-d[:,0])/px*1.3,0,1).reshape(y.shape).astype(np.float32); return cv2.resize(e,(w,n),interpolation=cv2.INTER_LINEAR)
def normal(h,px_m,st=1.):
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*px_m*st; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*px_m*st; l=np.sqrt(gx*gx+gy*gy+1); return -gx/l,gy/l
def platten(n,w,reihen,breite,seed,warp):
    """unregelmaessige Platten in versetzten Reihen: Abstand zur Fuge in px, Nummer, je Platte Zufall"""
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:w].astype(np.float32); a,b=rausch(n,5,4,w=w),rausch(n,5,4,w=w); x=x+(a-.5)*warp; y=y+(b-.5)*warp; ys=[0]
    while ys[-1]<n: ys.append(ys[-1]+r.uniform(*reihen))
    ys[-1]=n if ys[-1]-n<reihen[0]*.6 else ys[-1]; D=np.zeros((n,w),np.float32); I=np.zeros((n,w),np.int32); k=0
    for y0,y1 in zip(ys[:-1],ys[1:]):
        xs=[-r.uniform(0,breite[1])]
        while xs[-1]<w: xs.append(xs[-1]+r.uniform(*breite))
        s=(y>=y0)&(y<y1); s=(y>=(y0 if y0 else -99))&(y<(y1 if y1<n else n+99)); sl=slice(max(0,int(y0-warp)),min(n,int(y1+warp)+1)); S,X,Y=s[sl],x[sl],y[sl]; j=np.clip(np.searchsorted(xs,X)-1,0,len(xs)-2); xa=np.array(xs,np.float32); d=np.minimum(np.minimum(X-xa[j],xa[j+1]-X),np.minimum(Y-y0 if y0 else X*0+99,y1-Y if y1<n else X*0+99)); D[sl]=np.where(S,d,D[sl]); I[sl]=np.where(S,k+j,I[sl]); k+=len(xs)
    return D,I,k
def risse(n,w,zahl,lang,dick,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,w),np.uint8)
    for _ in range(zahl):
        p=np.array([r.uniform(0,w),r.uniform(0,n)]); a=r.uniform(0,6.28); L=r.uniform(.4,1)*lang; g=0
        while g<L:
            s=r.uniform(8,26); a+=r.normal(0,.42); q=p+s*np.array([np.cos(a),np.sin(a)]); cv2.line(o,tuple(int(v*8) for v in p),tuple(int(v*8) for v in q),255,max(1,int(dick*(1-g/L)+.6)),cv2.LINE_AA,3); p=q; g+=s
            if r.random()<.10: a+=r.choice([-1,1])*.9
    return blur(o.astype(np.float32)/255,.7)
def kachel_je(tile,I,k,skala,seed):
    """gemalte Kachel je Platte anders verschoben und gedreht, als Abweichung vom Mittel"""
    r=np.random.default_rng(seed); n,w=I.shape; y,x=np.mgrid[0:n,0:w].astype(np.float32); a=r.choice([0,1,2,3],k)*np.pi/2+r.normal(0,.12,k); ox,oy=r.random((2,k))*2048; c,s=np.cos(a).astype(np.float32)[I],np.sin(a).astype(np.float32)[I]; u=((x*c-y*s)*skala+ox.astype(np.float32)[I])%2048; v=((x*s+y*c)*skala+oy.astype(np.float32)[I])%2048; t=tile/tile.mean((0,1)); return cv2.remap(t,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def speichern(name,c,h,px_m,rau,st=1.):
    nx,ny=normal(h,px_m,st); cv2.imwrite(f'{Z}/{name}_c.webp',(np.clip(c,0,1)[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]); N=np.stack([nx*.5+.5,ny*.5+.5,np.clip(rau,0,1)],-1); cv2.imwrite(f'{Z}/{name}_n.webp',(np.clip(N,0,1)[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(name,c.shape,'hell %.3f'%c.mean())
schl,stahl,holz,erde=lad('schlacke-eisen'),lad('stahl'),lad('holz'),lad('ocker-erde')
misch=lambda a,b,t:a+(b-a)*t[...,None]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
STAUB=np.array([.50,.39,.29],np.float32); ROST=np.array([.40,.17,.065],np.float32); EISEN=np.array([.315,.29,.27],np.float32); RUSS=np.array([.075,.066,.062],np.float32)
def flaeche(n,w,px,reihen,breite,seed,dent,nieten=None,mitte=None,tief=.05,zu=0.):
    D,I,k=platten(n,w,reihen,breite,seed,px*.22); r=np.random.default_rng(seed+1); e=rausch(n,18,4,w=w); f=D+(e-.5)*px*.16+zu*px*.10*ss(.35,.6,rausch(n,9,4,w=w)); tief=tief*(1-.55*zu); fase=ss(0,px*.09,f); hoehe=r.normal(0,.018,k).astype(np.float32)[I]; kx,ky=r.normal(0,.010,(2,k)).astype(np.float32); y,x=np.mgrid[0:n,0:w].astype(np.float32); zahl=np.bincount(I.ravel(),minlength=k).clip(1); mx,my=[(np.bincount(I.ravel(),a.ravel(),k)/zahl).astype(np.float32)[I] for a in(x,y)]; hoehe+=(kx[I]*(x-mx)+ky[I]*(y-my))/px
    z1,z2=zellen(n,w,px*dent),zellen(n,w,px*dent*.38); gro=rausch(n,3,5,w=w); fein=rausch(n,60,4,w=w); ri=risse(n,w,int(n*w/px**2/26),px*3.4,3.2,seed+2)
    h=(fase-1)*tief+hoehe*fase-z1*.045*(.5+gro)-z2*.012+(fein-.5)*.010-ri*.03+(gro-.5)*.10
    kr=np.zeros((n,w),np.uint8)
    for _ in range(int(n*w/px**2*.9)):
        p=r.random(2)*[w,n]; a=r.normal(.6,.5)+r.choice([0,1.57]); l=px*r.uniform(.3,1.8); cv2.line(kr,tuple(int(v) for v in p),tuple(int(v) for v in p+l*np.array([np.cos(a),np.sin(a)])),int(r.integers(60,220)),1,cv2.LINE_AA)
    kr=kr.astype(np.float32)/255; h-=kr*.004
    if nieten is not None: ni=nieten(D,I); h=np.maximum(h,h*0+ni*.055-.02*(ni<=0)-(ni<=0)*9) if False else h+ni*.05
    A=kachel_je(schl,I,k,.55*2048/n if n>w else .8,seed+3); S=kachel_je(stahl,I,k,.5,seed+4); hell=r.normal(1,.13,k).astype(np.float32)[I][...,None]; ton=r.normal(0,.05,k).astype(np.float32)[I]
    c=EISEN*(.45+.55*A)*(.6+.4*S)*np.clip(hell,.7,1.3); c*=np.stack([1+ton,1+ton*0,1-ton],-1)
    kante=h-blur(h,px*.07); mulde=np.clip(-(h-blur(h,px*.30)),0,1); hoch=ss(.004,.022,kante)
    c=misch(c,c*2.0+np.array([.05,.045,.035]),hoch*.62)             # blank geriebene Grate
    c*=(1-.62*ss(.006,.05,mulde))[...,None]; c=misch(c,c*.35+ROST*.62,ss(.012,.05,mulde)*ss(.40,.62,gro)*.75); fu=1-ss(px*.012,px*.055,f); c=misch(c,RUSS,fu*(.88-.30*zu)); c=misch(c,ROST*.9,np.clip(ri*1.2,0,1)*.35); c=misch(c,RUSS*.8,ri*.7)
    st=ss(.50,.72,rausch(n,4,6,.58,w=w))*(.35+.65*(1-hoch)); c=misch(c,STAUB*(.75+.5*fein[...,None]),st*.42); c*=(1+kr*.55)[...,None]
    # gemaltes Licht: Pinselkontrast aus Neigung, warm auf, kalt ab
    nx,ny=normal(blur(h,px*.02),px); li=np.clip((-nx*.5+ny*.8)*1.6,-.5,.6); c*=(1+li*.55)[...,None]*(1+np.stack([li,li*.6,li*0],-1)*.10); c*=(.82+.36*gro)[...,None]
    rau=.80-.26*hoch-.10*S[...,0].clip(0,1.4)*.5+.12*st; return c,h,rau,dict(D=D,I=I,gro=gro,hoch=hoch,x=x/px,y=y/px)
if __name__=='__main__':
    n=2048; px=n/33; Y,X=np.abs(np.mgrid[0:n,0:n].astype(np.float32)/px-16.5); zu=1-ss(10.5,12.6,np.maximum(np.maximum(X,Y),(X+Y)*.7071));
    def nib(D,I):
        o=np.zeros((n,n),np.float32); r=np.random.default_rng(4); m=((D>px*.24)&(D<px*.29)).astype(np.uint8); y,x=np.nonzero(m); P=np.stack([x,y],1); r.shuffle(P); out=[]; G=np.zeros((n,n),np.uint8)
        for p in P[:90000]:
            if not G[p[1],p[0]]: out.append(p); cv2.circle(G,(int(p[0]),int(p[1])),int(px*1.05),1,-1)
        for p in out:
            if I[p[1],p[0]]%3: continue
            cv2.circle(o,(int(p[0]),int(p[1])),int(px*.085),1,-1,cv2.LINE_AA)
        return np.sqrt(blur(o,px*.02))
    c,h,rau,q=flaeche(n,n,px,(px*2.4,px*4.6),(px*3.2,px*6.6),11,.85,nieten=nib,zu=zu); x,y=q['x']-16.5,q['y']-16.5
    o=np.maximum(np.maximum(abs(x),abs(y)),(abs(x)+abs(y))*.7071)+(rausch(n,10,5)-.5)*1.5; inn=1-ss(11.6,12.5,o) # hier schlaegt der Hammer: blanker, tiefer, voller Dellen
    z=zellen(n,n,px*1.15); c*=(.60+.36*ss(8,16.5,np.hypot(x,y)+(q['gro']-.5)*5))[...,None]; h2=h-inn*(.05+.040*z*(.4+q['gro'])); g=ss(.0,.25,z); c=misch(c,c*(.80+.42*(1-z)[...,None]),inn); c=misch(c,c*1.08+.006,inn*.6); rand=np.exp(-((o-12.05)/.35)**2); c*=(1-.38*rand)[...,None]
    c*=(1-.20*ss(13,16.5,np.maximum(abs(x),abs(y))))[...,None]; g=c@np.array([.3,.59,.11],np.float32); np.save(f'{Z}/bahn_h.npy',cv2.resize(h2.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)); speichern('bahn',misch(c,np.repeat(g[...,None],3,2)*[.97,1,1.05],.62+0*g)*.78,h2,px,rau-.06*inn,.6)
    # Brueckenbelag: Bohlen quer, Nieten an den Enden
    n,w=2048,820; px=n/31.; 
    def ni(D,I):
        o=np.zeros((n,w),np.float32); r=np.random.default_rng(3); m=((D>px*.15)&(D<px*.21)).astype(np.uint8); y,x=np.nonzero(m); P=np.stack([x,y],1); r.shuffle(P); out=[]; G=np.zeros((n,w),np.uint8)
        for p in P[:60000]:
            if not G[p[1],p[0]]: out.append(p); cv2.circle(G,(int(p[0]),int(p[1])),int(px*.62),1,-1)
        for p in out: cv2.circle(o,(int(p[0]),int(p[1])),int(px*.062),1,-1,cv2.LINE_AA)
        return np.sqrt(blur(o,px*.018))
    c,h,rau,q=flaeche(n,w,px,(px*1.0,px*1.8),(px*3.0,px*6.4),23,.8,ni,tief=.06); d=lambda a:np.ascontiguousarray(np.swapaxes(a,0,1)); speichern('arm',d(c)*.82,d(h),px,d(rau),.7) # u laeuft laengs der Bruecke
    # Kacheln: Normale aus der gemalten Helligkeit
    for name,t,g,s,f in(('eisen',schl,1024,2.2,1.),('holz',holz,1024,2.6,1.)):
        t=cv2.resize(t,(g,g),interpolation=cv2.INTER_AREA); l=t@np.array([.3,.59,.11],np.float32); W=lambda a,s:blur(np.tile(a,(3,3)) if a.ndim==2 else np.tile(a,(3,3,1)),s)[g:2*g,g:2*g]; h=(W(l,1.2)-W(l,40))*.09; big=np.tile(h,(3,3)); nx,ny=[a[g:2*g,g:2*g] for a in normal(big,g/5.,s)]
        c=t/W(t,120)*t.mean((0,1)); cv2.imwrite(f'{Z}/{name}_c.webp',(np.clip(c,0,1)[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]); N=np.stack([nx*.5+.5,ny*.5+.5,np.clip(.85-(l-l.mean())*1.6,.3,1)],-1); cv2.imwrite(f'{Z}/{name}_n.webp',(N[:,:,::-1].clip(0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(name,c.mean((0,1)))
