"""Bodenflaechen: jeder Stein einzeln (Hoehe, Neigung, Kante, Riss, Fugenfuellung). Aufruf: ground.py disc|arm|land [px]"""
import sys,numpy as np,cv2,os
from scipy.spatial import cKDTree
from nz import *
OUT=os.environ.get('OUT','/root/w/out/')
def voro(X,Y,pts):
    d,i=cKDTree(pts).query(np.stack([X.ravel(),Y.ravel()],1),k=2,workers=-1); i=i.reshape(X.shape+(2,)); d=d.astype(np.float32).reshape(X.shape+(2,))
    q=np.linalg.norm(pts[i[...,0]]-pts[i[...,1]],axis=-1).astype(np.float32)+1e-6
    return i[...,0].astype(np.int32),(d[...,1]**2-d[...,0]**2)/(2*q)
def jit(x0,x1,y0,y1,step,seed,j=.36,asp=1.):
    r=np.random.default_rng(seed); ys=np.arange(y0,y1,step); P=[]
    for k,y in enumerate(ys):
        xs=np.arange(x0+(k%2)*step*asp/2,x1,step*asp); P.append(np.stack([xs+r.normal(0,j*step*.6,len(xs)),y+r.normal(0,j*step*.6,len(xs))],1))
    return np.concatenate(P)
def rnd(l,s,n=8192): return np.random.default_rng(s).random(n,np.float32)[l%n]
def rings(R,A,rows,size,seed,off=0):
    """Ringe aus Blocksteinen. rows=Radien; size=Laenge am Bogen"""
    lab=np.full(R.shape,-1,np.int32); D=np.zeros(R.shape,np.float32); r=np.random.default_rng(seed)
    for k in range(len(rows)-1):
        a,b=rows[k],rows[k+1]; m=(R>=a)&(R<b); n=max(6,int(2*np.pi*(a+b)/2/(size[k] if np.ndim(size) else size)))
        e=np.sort((np.arange(n)+r.uniform(-.24,.24,n))/n*2*np.pi)+r.random()*.3; t=(A[m]-e[0])%(2*np.pi); e=np.append(e-e[0],2*np.pi)
        j=np.searchsorted(e,t,side='right')-1; dj=np.minimum(t-e[j],e[np.minimum(j+1,n)]-t)*R[m]
        lab[m]=off+k*200+j; D[m]=np.minimum(dj,np.minimum(R[m]-a,b-R[m]))
    return lab,D
def stones(lab,D,X,Y,res,seed,gap=.018,edge=.085,hvar=.014,tilt=.012,crack=.35,cs=.45):
    """Hoehe der Steine in m (Oberkante um 0), Maske"""
    S=X.shape; W=[S[1]*res,S[0]*res]; c=lambda m:(W[1]/m,W[0]/m)
    n1=fbm(S,c(.5),4,seed); n2=fbm(S,c(.12),4,seed+1); big=fbm(S,c(3),3,seed+2)
    d=D-gap*(1+.5*n1)+n1*.014+n2*.007
    # gebrochene Kanten
    chip=np.maximum(0,grid(S,c(.38),seed+3)-.42)*(.16 if gap>.012 else .05); d2=d-chip
    # Risse nur in einigen Steinen
    pts=jit(X.min()-1,X.max()+1,Y.min()-1,Y.max()+1,cs*1.5,seed+4,.5); wx=X+n1*.07+n2*.02; wy=Y+grid(S,c(.4),seed+5)*.07
    cl,cd=voro(wx,wy,pts.astype(np.float32)); has=(rnd(lab,seed+6)<crack)&(rnd(cl,seed+7)<.75); cr=np.where(has,1-sm(.004,.016,cd),0)*sm(-.4,.3,n1+.35)
    m=sm(0,.02,d); e=np.clip(d2/edge,0,1); prof=1-(1-e)**2.6
    ang=rnd(lab,seed+8)*6.283; sl=tilt*rnd(lab,seed+9)
    ly=np.sin(X*np.cos(ang)*2.2+Y*np.sin(ang)*2.2+ang*3)*sl
    tief=.30+.70*sm(.25,.6,big*.6+n1*.6)   # Fugen flach, nur stellenweise tief ausgewaschen
    h=(rnd(lab,seed+10)-.6)*hvar*2+ly-(1-prof)*.030*tief+n1*.0045+n2*.0022-cr*.018
    pit=np.maximum(0,grid(S,c(.06),seed+11)-.62)*.012; h-=pit
    # hintere Bruchstuecke leicht versetzt
    h+=np.where(has,(rnd(cl,seed+12)-.5)*.012,0)*m
    fill=-.034*tief+n1*.005+n2*.003+big*.003
    return np.where(m>0,h*m+fill*(1-m),fill),m,cr,dict(n1=n1,n2=n2,big=big,d=d,cl=cl,has=has)
def pal(t,cols):
    t=np.clip(t,0,.9999)*(len(cols)-1); i=t.astype(int); f=(t-i)[...,None]; C=np.stack([hexc(c) for c in cols]); return C[i]*(1-f)+C[np.minimum(i+1,len(cols)-1)]*f
def mix(a,b,t): return a+(np.asarray(b,np.float32)-a)*t[...,None]
PLATTEN=1.   # Unterschied zwischen ganzen Platten (0 = alle gleich)
ERDE=False
RUHE,DUNKEL=.34,.72   # Boden ruhiger (0..1) und dunkler als die Figuren
def finish(name,H,C,Rgh,res,extra=None,ns=.8):
    """Malerische Kanten aus der Kruemmung, dann Karten speichern"""
    H=np.asarray(H,np.float32); f=lambda m:cv2.GaussianBlur(H,(0,0),m/res)
    k1=(H-f(.022))/.0065; k2=(H-f(.10))/.014; k3=(H-f(.45))/.03
    C=C*(1+np.clip(k1,-1,.6)*.11+np.clip(k2,-1.1,.6)*.15+np.clip(k3,-1,.6)*.09)[...,None]
    hi=np.clip(k1-.12,0,1)*np.clip(k2+.4,0,1); C=mix(C,hexc('d9c9ad'),np.clip(hi*.16,0,.2)); sat=C.mean(-1,keepdims=True); g=np.clip(H*0+1,0,1); soft=cv2.GaussianBlur(cv2.resize(C.astype(np.float32),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),.55/res/4); soft=cv2.resize(soft,(C.shape[1],C.shape[0])); glow=extra[...,0:1] if name=='disc' else 0*C[...,:1]; blau=(C[...,2:3]>C[...,0:1]*1.12); C=np.where(glow>.4,C*.95,(lambda q:q+(q.mean(-1,keepdims=True)*np.array([1.,1.,1.02],np.float32)-q)*(.20 if name!='land' else .18*(1-extra[...,0:1])*(0. if ERDE else 1.)))((C+(soft-C)*RUHE)*DUNKEL)); C=np.clip(C,0.02,.95)
    gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3,scale=.125)/res*ns; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3,scale=.125)/res*ns  # Bild-y nach unten
    n=np.stack([-gx,gy,np.ones_like(H)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    ao=np.clip(1+np.minimum(k2,0)*.45+np.minimum(k3,0)*.2,.15,1)
    # Vorrat fuer Schichten im Spiel: R Kantenabrieb, G Schmutz in Fugen, B Hoehe (0,5 = mittlere Umgebung, +-8 cm)
    m=np.stack([np.clip((k1-.15)*.8,0,1)*np.clip(k2+.5,0,1),np.clip(-k2*.6-k1*.25,0,1),np.clip(.5+(H-f(1.5))/.16,0,1)],-1).astype(np.float32); m=cv2.resize(m,(2048,2048*H.shape[0]//H.shape[1]),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+'T_'+name+'_M.png',(m[...,::-1]*255+.5).astype(np.uint8))
    o=OUT+'T_'+name; w=lambda p,a:cv2.imwrite(p,(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1] if a.ndim==3 else (np.clip(a,0,1)*255+.5).astype(np.uint8))
    w(o+'_C.png',C); w(o+'_N.png',n*.5+.5); w(o+'_ORM.png',np.stack([ao,np.clip(Rgh,0,1),np.zeros_like(H)],-1)); np.save(o+'_H.npy',H.astype(np.float32))
    if extra is not None: w(o+'_E.png',extra)
def moss(C,H,m,q,res,X,Y,seed,amt=0.):
    """Moos in Fugen und flaechigen Flecken"""
    S=H.shape; W=[S[1]*res,S[0]*res]; c=lambda k:(W[1]/k,W[0]/k)
    a=fbm(S,c(3.2),4,seed); b=fbm(S,c(.35),4,seed+1); f=grid(S,c(.035),seed+2)
    M=np.where(m<.5,sm(-.55,.15,a+b*.35+amt),sm(.32,.75,a+b*.5+amt-np.clip(q['d'],0,.35)*1.9))
    M=np.clip(M,0,1); H=H+M*(.012+.010*np.clip(b,-1,1)+f*.005)
    g=pal(.45+b*.35+f*.25,['#2b2d1a','#3f4226','#55552f','#6d683c']); return mix(C,g,M*.78),H,M
STONE=['#565350','#6b645d','#7b7167','#8b7f71','#77736d']
def stonecol(lab,q,seed,warm=0.,cols=STONE):
    t=rnd(lab,seed)*.8+.1; C=pal(t+q['n1']*.12+q['big']*.12,cols); C*= (1+(rnd(lab,seed+1)-.5)*.17+q['n2']*.07+q['n1']*.06)[...,None]
    C=mix(C,hexc('8d6f52'),np.clip(q['big']*.35+q['n1']*.18+warm,0,.4)); C=mix(C,hexc('5d6670'),np.clip(-q['big']*.3-.05,0,.12))
    k=rnd(lab,seed+2); hell=(k>.84)*(.55+.45*rnd(lab,seed+3)); warmP=((k>.62)&(k<=.84))*(.5+.5*rnd(lab,seed+3)); nass=nasse(lab,q,seed)
    C=C*(1+PLATTEN*((rnd(lab,seed+4)-.5)*.42+hell*.42))[...,None]; C=mix(C,hexc('a98a64'),hell*.28*PLATTEN); C=mix(C,hexc('8a6242'),warmP*.42*PLATTEN)
    return C*(1-nass*.28*PLATTEN)[...,None]
def nasse(lab,q,seed):
    """feuchte Platten, bevorzugt in Senken und in Gruppen"""
    return (rnd(lab,seed+2)<.13+.16*np.clip(-q['big']*2,0,1))*sm(-.7,.1,q['n1']+.25)
def dirt(q): return pal(.45+q['n1']*.3+q['n2']*.3+q['big']*.15,['#3a3128','#4d4236','#625545','#786a56'])
def malspur(lab,X,Y,seed,dreh=.5):
    """gemalte Oberflaeche je Stein: anderer Ausschnitt, andere Lage (aus malspur.py)"""
    import platten; ppm=min(170,1/res_von(X)); Z=platten.spur('pflasterstein',4.,ppm,.45,.115); n=Z.shape[0]; z0=np.load(OUT0+'malspur.npy').astype(np.float32); z0=np.maximum(z0-.10,0)*.55; z0=cv2.resize(z0,None,fx=ppm/100,fy=ppm/100,interpolation=cv2.INTER_AREA); Z=Z+np.pad(z0,((0,max(0,n-z0.shape[0])),(0,max(0,n-z0.shape[1])),(0,0)),'wrap')[:n,:n]; l=lab%8192; a=(rnd(l,seed)-.5)*2*dreh+np.pi*(rnd(l,seed+1)<.5); return platten.leg(Z,X,Y,ppm,a,rnd(l,seed+2)*n,rnd(l,seed+3)*n)
def res_von(X): return abs(float(X[0,1]-X[0,0])) or abs(float(X[0,9]-X[0,0]))/9
def striche(S,res,seed,dichte):
    """kurze Pinselstriche quer ueber Steine und Fugen, -1..1, dazu helle Abriebstellen"""
    r=np.random.default_rng(seed); n=int(S[0]*S[1]*res*res*dichte); out=np.zeros(S,np.float32); g=fbm(S,(S[0]*res/2.2,S[1]*res/2.2),2,seed+1)
    for v,anteil in((1,.55),(-1,.45)):
        for st in(.35,.6,1.):
            B=np.zeros(S,np.uint8); m=int(n*anteil/3); x=r.uniform(0,S[1],m); y=r.uniform(0,S[0],m); d=g[y.astype(int),x.astype(int)]; a=-.55+d*1.5+r.normal(0,.38,m)+(r.random(m)<.18)*1.5; l=r.gamma(3.,.052,m)/res/2; w=np.clip(np.round(r.uniform(.010,.030,m)/res),1,5).astype(int); b=r.uniform(-.25,.25,m)*l; dx,dy=np.cos(a)*l,np.sin(a)*l
            P=np.round(np.stack([np.stack([x-dx,y-dy],-1),np.stack([x-dy/np.maximum(l,1e-3)*b,y+dx/np.maximum(l,1e-3)*b],-1),np.stack([x+dx,y+dy],-1)],1)*8).astype(np.int32)
            for k in np.unique(w): cv2.polylines(B,list(P[w==k]),False,255,int(k),cv2.LINE_AA,3)
            out+=v*st*B.astype(np.float32)/255
    return np.clip(out,-1,1)
def gemalt(C,H,lab,D,ms,q,X,Y,res,seed,kraft=1.,kante=1.):
    """Malspuren, helle Bruchkante zum Licht hin, dunkle Fuge mit Schmutz daneben"""
    Z=malspur(lab,X,Y,seed); S=X.shape; k=fbm(S,(S[0]*res/.35,S[1]*res/.35),3,seed+5); C=C*np.exp(Z*kraft*(.6+.4*ms)[...,None]); Z0=malspur(lab*0+3,X,Y,seed+9,.0); T=striche(S,res,seed+11,26. if res<.012 else 15.); ab=sm(-.35,.55,k+.4*fbm(S,(S[0]*res/1.6,S[1]*res/1.6),3,seed+13)); C=C*np.exp(Z0*.8*min(1.,kraft*.8)+(np.maximum(T,0)*(.16+.26*ab)-np.maximum(-T,0)*.17)[...,None]*np.array([.94,1.,1.10],np.float32))
    d=cv2.GaussianBlur(np.minimum(D,.12).astype(np.float32),(0,0),max(1,.012/res)); gx=cv2.Sobel(d,cv2.CV_32F,1,0); gy=cv2.Sobel(d,cv2.CV_32F,0,1); g=np.hypot(gx,gy)+1e-6; zu=(gx*.6+gy*.8)/g   # >0: Kante liegt oben links am Stein
    b=sm(.008,.016,D)*sm(.045,.022,D)*ms; hell=b*np.clip(zu*.8+.25,0,1)*sm(-.35,.35,k); dunkel=b*np.clip(-zu*.8+.1,0,1); C=C*(1+.24*kante*hell-.12*kante*dunkel)[...,None]
    sch=sm(.16,.0,D)*sm(-.2,.5,q['n1']+k*.5)*ms; C=mix(C,hexc('3a342c'),sch*.14); return C,H+Z.mean(-1)*.010*ms
OUT0='/root/w/out/'
def disc(N):
    """Sonnenuhr: ruhige Ringe aus Platten, acht eingelegte Stundenmarken (lang unter den Bruecken, kurz dazwischen), schmaler Metallring"""
    L=33.; res=L/N; a=(np.arange(N,dtype=np.float32)+.5)*res-L/2; X,Y=np.meshgrid(a,-a); S=X.shape; c=lambda m:(L/m,L/m)
    wx=fbm(S,c(1.1),3,5)*.05; wy=fbm(S,c(1.1),3,6)*.05; R0=np.hypot(X,Y); A0=np.arctan2(Y,X); x=X+wx; y=Y+wy; R=np.hypot(x,y); A=np.arctan2(y,x)%(2*np.pi)
    g=[3.0,3.7,4.65,5.65,6.65,7.7,8.75,9.8,10.85,11.9,13.05,13.35,14.5,17.]; rows=[3.0]; zr=np.random.default_rng(17)
    while rows[-1]<16.4: rows.append(rows[-1]+zr.choice([.62,.85,1.1,1.35],p=[.2,.3,.3,.2])*zr.uniform(.92,1.08))   # ungleich breite Ringe aus grossen Platten
    rows=[q for q in rows if q<16.2]+[17.]
    lab,D=rings(R,A,rows,[(b_-a_)*zr.uniform(1.15,1.75) for a_,b_ in zip(rows[:-1],rows[1:])],11,0)
    # ein Teil der grossen Platten ist laengs geteilt: kleinere Flicksteine dazwischen
    lk,Dk=rings(R,A,[3.0]+[x_ for a_,b_ in zip(rows[:-1],rows[1:]) for x_ in((a_+b_)/2,b_)],[(b_-a_)*zr.uniform(.6,.9) for a_,b_ in zip(rows[:-1],rows[1:]) for _ in(0,1)],12,4000)
    fl=rnd(lab,77)<.20; lab=np.where(fl,lk,lab); D=np.where(fl,np.minimum(D,Dk),D)
    H,ms,cr,q=stones(lab,D,X,Y,res,31,gap=.010,edge=.055,hvar=.013,tilt=.013,crack=.42,cs=1.0)
    # Einschlaege: Risssterne vermeiden, stattdessen lange krumme Sprungzuege quer ueber mehrere Platten
    sp=np.zeros(S,np.float32)
    for k_,(sx,sy,ex,ey) in enumerate([(-9.5,-3,-4.6,-7.4),(5.2,6.6,10.6,3.1),(-3.8,9.6,-9.8,7.0),(4.4,-5.2,9.8,-8.6),(-11.5,2.2,-6.6,4.6)]):
        rr=np.random.default_rng(900+k_); m_=60; t_=np.linspace(0,1,m_)[:,None]; w_=np.cumsum(rr.normal(0,.10,(m_,2)),0); w_-=t_*w_[-1]; P_=np.array([sx,sy])*(1-t_)+np.array([ex,ey])*t_+w_; B_=np.zeros(S,np.uint8)
        px=lambda q_:np.round(np.stack([(q_[:,0]+L/2)/res,(L/2-q_[:,1])/res],-1)*8).astype(np.int32); cv2.polylines(B_,[px(P_)],False,255,max(2,int(.030/res)),cv2.LINE_AA,3)
        for z_ in rr.integers(8,m_-8,6):
            d_=rr.normal(0,1,2); d_/=np.linalg.norm(d_); T_=P_[z_]+np.cumsum(rr.normal(0,.05,(14,2))+d_*.075,0); cv2.polylines(B_,[px(np.concatenate([P_[z_:z_+1],T_]))],False,210,max(1,int(.016/res)),cv2.LINE_AA,3)
        sp=np.maximum(sp,B_.astype(np.float32)/255)
    H-=sp*.022; H-=cv2.GaussianBlur(sp,(0,0),.12/res)*.03; cr=np.maximum(cr,sp)
    weit=fbm(S,c(9),3,43); C=pal(.5+weit*.30+(rnd(lab,41)-.5)*.20,['#5f5a55','#776d63','#8a7c6a','#a08c70']); C=C*(1+(rnd(lab,42)-.5)*.26)[...,None]; C=C*(1-cr*.45)[...,None]; C=C*ms[...,None]+(1-ms)[...,None]*mix(C*.78,dirt(q)*.62,sm(.22,.55,q['big']*.6+q['n1']*.5)*.8); C,H=gemalt(C,H,lab,D,ms,q,X,Y,res,45,1.35); H+=.035*sm(13.32,13.38,R)
    # Stundenmarken: Keile aus hellem Metall, Spitze zur Mitte
    # Acht Stundenstuecke liegen entlang des Randes, ungleich lang, abgenutzt, teils gebrochen: nichts zeigt zur Mitte (keine Strahlen, keine Speichen)
    d=np.full(S,-1.,np.float32); v=np.full(S,9.,np.float32); rc=12.45; hw=.17
    for i,(ver,teile) in enumerate([(.03,[(-.55,.62),(.72,.38)]),(-.05,[(0,1.15)]),(.06,[(-.35,.45)]),(-.02,[(-.8,.34),(.1,.42),(.95,.22)]),(.04,[(.1,.92)]),(-.07,[(.4,.30)]),(.05,[(-.3,.75),(.82,.26)]),(-.03,[(0,.50)])]):
        ph=(A0-i*np.pi/4-ver+np.pi)%(2*np.pi)-np.pi
        for j_,(so,hl) in enumerate(teile):
            l_=ph*rc-so; q_=R0-rc-(.05*((i+j_)%3-1)); d=np.maximum(d,np.minimum(hl-np.abs(l_+.35*q_*((-1)**(i+j_))),hw-np.abs(q_)))
    d=np.where(d>-.3,d-.05*sm(.2,1.1,fbm(S,c(.35),4,96)),d); v=hw-d; mk=sm(-.004,.012,d+q['n2']*.004); nut=sm(-.035,-.02,d)*(1-mk)
    ring=np.full(S,-1.,np.float32); mr=sm(-.004,.008,ring+q['n2']*.003)*sm(-.75,-.35,fbm(S,c(.9),4,92)); nut=np.maximum(nut,sm(-.028,-.015,ring)*(1-mr)*.8); met=np.maximum(mk,mr); met_=met[...,None]
    grat=(np.abs(d-.05)<.010)*mk*-1.   # eingeritzte Linie neben der Kante
    ab=fbm(S,c(.5),4,94); kr=np.abs(grid(S,(33/.02,33/.4),95)); H=np.where(met>.02,H*(1-met)+met*(.004+ab*.0025+grat*.004-np.where(d<.03,.003,0)),H)-nut*.022
    mc=pal(.5+ab*.55+q['n2']*.2,['#6e5836','#92774a','#b0935f','#cbb07c']); mc=mc*(1+(kr-.4)*.14)[...,None]; mc=mix(mc,hexc('4b3a22'),np.maximum(sm(.15,.6,-ab+q['n1']*.5)*.6,-grat*.65)); mc=mc*np.exp(malspur(lab*0+7,X,Y,61)*1.1)*(1+.35*sm(.03,.012,d)*mk)[...,None]
    C=C*(1-met_)+mc*met_; C=mix(C,hexc('2a2621'),nut*.75)
    ed=sm(14.3,15.6,R)*.55; C2,H2,M=moss(C,H,ms,q,res,X,Y,51,-.55+ed); M=M*(1-met); C=mix(C,C2,1-met); H=H*met+H2*(1-met)
    C=mix(C,dirt(q)*1.05,np.clip(sm(.05,.5,q['big']+q['n1']*.45)*.22*(1-M)*(1-met*.8),0,1)*sm(4.3,7,R)); nass=nasse(lab,q,41)*ms*(1-M)*(1-met); E=np.stack([met,np.zeros(S,np.float32),nass],-1)
    finish('disc',H,C,.86-.1*ms+.1*M-.36*met-.24*nass,res,E); print(name_mean(C))
def name_mean(C): return '#%02x%02x%02x'%tuple((C.reshape(-1,3).mean(0)*255).astype(int))
def arm(N):
    Lx,Ly=31.,12.4; res=Lx/N; M_=int(Ly/res); x=(np.arange(N,dtype=np.float32)+.5)*res+15.; y=Ly/2-(np.arange(M_,dtype=np.float32)+.5)*res; X,Y=np.meshgrid(x,y); S=X.shape; c=lambda m:(Ly/m,Lx/m)
    xx=X+fbm(S,c(.9),3,105)*.05; yy=Y+fbm(S,c(.9),3,106)*.05; v=np.abs(yy)
    # Kopfsteine Mitte, Laufplatten, Randsteine
    rb=6.4/14; zi=np.floor((yy+3.2)/rb).astype(int); u=xx/.66+rnd(zi+50,122); si=np.floor(u); ja=lambda k:(rnd(((k.astype(int)*57+zi*131)%8192),123)-.5)*.4; f=u-si; l0=ja(si); l1=ja(si+1); si=np.where(f<l0,si-1,np.where(f>=1+l1,si+1,si)); f=u-si; l0=ja(si); l1=ja(si+1); l=((si.astype(int)*13+zi*401)%4900).astype(np.int32); D=np.minimum(np.minimum(f-l0,1+l1-f)*.66,np.minimum((yy+3.2)%rb,rb-(yy+3.2)%rb))
    def row(a,b,size,off,seed):
        nonlocal l,D
        for sd in (1,-1):
            m=(v>=a)&(v<b)&(yy*sd>0); r=np.random.default_rng(seed+sd); e=np.cumsum(r.uniform(.72,1.28,200)*size)+10; j=np.searchsorted(e,xx[m]); dj=np.minimum(xx[m]-np.append(0,e)[j],e[j]-xx[m]); l[m]=off+(sd>0)*200+j; D[m]=np.minimum(dj,np.minimum(v[m]-a,b-v[m]))
    m=v<3.2; D=np.where(m,np.minimum(D,3.2-v),D); m=v<.0
    row(3.2,3.62,.75,5000,3); row(3.62,4.17,.60,5400,4); row(4.17,4.72,.62,5800,7); row(4.72,5.5,.8,6200,5); row(5.5,6.4,.8,6800,6)
    # Querbaender
    qb=np.abs((xx-15)%7.5-3.75)<.45; mm=qb&(v<3.2); u=(yy+3.2)/.5333; l=np.where(mm,(7400+np.floor(u)+20*np.floor((xx-15)/7.5)).astype(int),l).astype(np.int32); D=np.where(mm,np.minimum(.45-np.abs((xx-15)%7.5-3.75),np.minimum(u%1,1-u%1)*.5333),np.where(v<3.2,np.minimum(D,np.maximum(np.abs((xx-15)%7.5-3.75)-.45,0)),D))
    H,ms,cr,q=stones(l,D,X,Y,res,131,gap=.002,edge=.024,hvar=.005,tilt=.006,crack=.05,cs=.9); C=pal(.5+q['big']*.3+(rnd(l,141)-.5)*.20,['#6b655d','#7b7166','#8a7c6a','#98866d'])*(1+(rnd(l,142)-.5)*.11)[...,None]; C=C*ms[...,None]+(1-ms)[...,None]*mix(C*.78,dirt(q)*.62,sm(.22,.55,q['big']*.6+q['n1']*.5)*.8); C,H=gemalt(C,H,l,D,ms,q,X,Y,res,145,1.35)
    H+=.03*sm(3.2,3.24,v)*(1-sm(3.6,3.64,v))+.05*sm(4.70,4.76,v); C,H,M=moss(C,H,ms,q,res,X,Y,151,-.40+sm(3.8,4.7,v)*.45)
    finish('arm',H,C,.86-.08*ms+.1*M,res); print(name_mean(C))
LANDL=84.   # Kantenlaenge eines Viertels; Spielfeld endet bei 80
KASERNEN=[(68,68),(54,68),(68,54)]
def hoehe(x,y):
    """Huegel der Ecke, gleiche Formel wie heightAt in shared/map.js"""
    dx=np.abs(x)-62.; dz=np.abs(y)-62.; d=np.sqrt(dx*dx+dz*dz); d=np.where((dx>0)&(dz>0),0,d); t=np.clip(1-(d-24.)/12.,0,1); return 2.5*t*t*(3-2*t)
def wege(X,Y):
    """Abstand zum Rand der gepflasterten Flaeche, innen positiv: Bruecke zum Hof, Hof mit drei Kasernenplaetzen, Randwege, Weg zur zweiten Brueckenstellung"""
    R=np.hypot(X,Y); t=(X+Y)/2**.5; v=np.abs(Y-X)/2**.5; ecke=lambda q,r:r-np.hypot(np.maximum(q[0]+r,0),np.maximum(q[1]+r,0))-np.minimum(np.maximum(q[0],q[1])+r,0)
    dia=5.6+np.clip(48.5-t,0,3)*.7-v; dia=np.minimum(dia,88-t); hof=ecke((np.abs(X-63.5)-15.5,np.abs(Y-63.5)-15.5),6.);
    a=np.minimum(4.6-np.abs(Y-72),70-X); b=np.minimum(4.6-np.abs(X-72),70-Y); c=np.minimum(5.0+np.clip(48.5-Y,0,3)*.6-X,76.6-Y); e=np.minimum(5.0+np.clip(48.5-X,0,3)*.6-Y,76.6-X)
    k=3.; q=np.stack([dia,hof,a,b,c,e]); m=q.max(0); return m+np.log(np.exp((q-m)/k*2.2).sum(0))*k/2.2*.5
VOLK={'menschen':dict(stein=['#5c6268','#696f75','#777c82','#868a8e'],gras=['#535b46','#6a745c','#828c75','#98a18c','#adb5a5'],boden=['#423c34','#575046','#6b6356','#7d7566'],reif=1.,warm=-.12),
 'orcs':dict(stein=['#55504b','#625b54','#6d655c','#776d62'],gras=['#8a5f3d','#a0714a','#b18358','#bd946a','#c6a27a'],boden=['#5a4030','#77543a','#8f6846','#a17a55'],reif=0.,warm=-.05,platte=(.65,.70,.32),duerr=1.),
 'elfen':dict(stein=['#59564a','#666253','#726c5c','#7f7867'],gras=['#3c3d26','#4a4a30','#5b5838','#6d6644'],boden=['#3a3022','#4a3d2a','#5d4c34','#6f5b40'],reif=0.,moos=1.,laub=1.,warm=-.05,platte=(.575,.52,.40)),
 'see':dict(stein=['#807e76','#94928a','#a8a59b','#b9b5a9'],gras=['#4d534f','#5e625b','#74746a','#8a877a'],boden=['#3c403d','#50544d','#66675d','#7d7a6d'],reif=0.,warm=-.05,ohnerand=1,form=1.35,gold=1),
 'bronzehorn':dict(stein=['#4a4c50','#575a5e','#65676a','#747371'],gras=['#5c5428','#7d6f34','#a08a45','#b9a35a'],boden=['#3a3024','#4d3f2c','#63523a','#7b6849'],reif=0.,warm=-.02,ohnerand=1,form=.74,inseln=1),
 'duene':dict(stein=['#86694a','#987955','#aa8a63','#bb9b72'],gras=['#8a6236','#a97c46','#c79a5c','#dcb679'],boden=['#7a5530','#94693c','#ae824d','#c69a62'],reif=0.,warm=-.05,ohnerand=1,platte=(.95,1.05,.75),sand=1),
 'untote':dict(stein=['#5b5d64','#66686e','#707278','#7b7c81'],gras=['#4b4c50','#595b60','#686a70','#77797f','#86888d'],boden=['#38383b','#47474b','#57575b','#69696d'],reif=0.,warm=-.02,platte=(.525,.58,.26))}
def stufen_(t,cols,grenzen,weich):
    """Wenige grosse Tonflaechen mit gemaltem, schmalem Uebergang statt gleichmaessiger Koernung"""
    o=np.broadcast_to(hexc(cols[0]),t.shape+(3,)).astype(np.float32).copy()
    for c_,g in zip(cols[1:],grenzen): o=mix(o,hexc(c_),sm(g-weich,g+weich,t))
    return o
EXTRA={}
def beete():
    """Rechteckige Beete der Untoten in den beiden Zwickeln zwischen den Wegen; gleiche Regel wie in arena-modul.js"""
    L=[]
    for i in range(6):
        for j in range(3):
            x0=7.+9.6*i; y0=47.4+6.6*j; e=np.array([[x0,y0],[x0+7.6,y0],[x0,y0+4.6],[x0+7.6,y0+4.6]]); d=wege(e[:,0].reshape(2,2),e[:,1].reshape(2,2))
            if d.max()<-1. and np.hypot(e[:,0],e[:,1]).min()>49.: L+=[(x0,x0+7.6,y0,y0+4.6),(y0,y0+4.6,x0,x0+7.6)]
    return L
def grosse_formen(volk,gp,X,Y,R,pd,res,S,c,naht,w1,w2):
    L_=LANDL; EXTRA.clear()
    l=gp.mean(-1,keepdims=True); weit=cv2.resize(cv2.GaussianBlur(cv2.resize(l[...,0],None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),.5/res/8),S[::-1])[...,None]; korn=np.clip(l/np.maximum(weit,.02),.5,1.6)
    g1=fbm(S,c(11),3,811)*naht; g2=fbm(S,c(3.4),4,812)*naht; g3=fbm(S,c(1.1),3,813)*naht
    if volk=='menschen':
        t=g1*1.1+g2*.55+g3*.16; o=stufen_(t,['#5a6750','#6f7d63','#8a977f','#a9b4a2'],[-.36,.0,.34],.06)
        o=o*(1+(korn-1)*.42); erde=sm(-1.5,-.35,pd+g2*.9+g3*.5)*(pd<.1); o=mix(o,hexc('6a5f4c')*(1+(korn-1)[...,0:1]*.5),erde*.72)   # ausgetretener Rand am Weg
        wo=lambda x,y:np.sin(x*.31+1.7*np.sin(y*.23+1))*.5+np.sin(y*.37+1.5*np.sin(x*.19+4))*.5
        f=lambda a,b,rx,ry:1-np.hypot((X-a)/rx,(Y-b)/ry); k_=np.minimum(-wege(X,Y)-2.1+wo(X*2.6,Y*2.6)*1.25,3.2*np.maximum(np.maximum(f(39,59.5,12,7),f(59.5,39,7,12)),np.maximum(f(15,61,8,6),f(61,15,6,8)))+wo(X*1.7,Y*1.7)*.55); k_=np.where(R>47.5,k_,-1)
        reihe=.5+.5*np.sin((X*.35+Y)*2*np.pi/.62+g3*5+w1*2); hk=stufen_(reihe*.5+g2*.7+(korn[...,0]-1)*.9,['#5d6246','#83875d','#b0ae7e'],[.10,.42],.14); o=mix(o,hk,sm(-.35,.75,k_+g3*.45+(korn[...,0]-1)*.5)); return np.clip(o,0,1),None,None
    if volk=='elfen':   # Moosteppiche in drei Toenen, dazwischen dunkle Walderde, auf der das Laub liegt
        t=g1*1.1+g2*.6+g3*.2; o=stufen_(t,['#33281b','#4a3a24','#4d4f2a','#666a35','#83813f'],[-.40,-.10,.10,.42],.05)*(1+(korn-1)*.55); return np.clip(o,0,1),None,None
    if volk=='see':     # Watt: nasser Sand mit Wellenrippeln, Tangflecken, Gezeitenbecken
        t=g1*1.0+g2*.55+g3*.18; o=stufen_(t,['#474c48','#62655c','#7d7b6e','#999482'],[-.38,-.02,.36],.08)*(1+(korn-1)*.5); ph=(X*.55+Y*.84+g1*.9+g2*.11)*2*np.pi/.52; kamm=sm(-.45,.35,g2+g1*.6)*(pd<.3); w=(np.abs(np.sin(ph/2+g3*.35))**.7-.55)*kamm; o=o*(1+.17*w)[...,None]
        ta=sm(.10,.34,fbm(S,c(5),4,861)*naht+g3*.35)*(pd<-.4); fa=np.clip(grid(S,(L_/.10,L_/.10),863)*.7+grid(S,(L_/.32,L_/.32),864)*.8,-1,1); o=mix(o,stufen_(fa*.5+g3*.6+(korn[...,0]-1),['#2c3322','#434c2c','#5f6639'],[-.15,.35],.15),ta*sm(-.75,.1,fa+g3*.8)*.9)
        b=fbm(S,c(7.5),3,862)*naht*1.1+g2*.16+g3*.05-.30-.9*sm(-4.2,-1.0,pd+g3*.5)-2.*sm(49.6,47.5,R); tief=sm(-.02,.30,b); wa=sm(-.012,.006,b); o=mix(o,hexc('23373a')*(.8+.4*korn),wa*(.42+.46*tief)); o=o*(1-.34*sm(-.16,-.01,b)*(1-wa))[...,None]
        EXTRA['h']=w*.016+ta*.02*np.maximum(fa,0)-sm(-.10,.12,b)*.09; EXTRA['w']=np.clip(.46*sm(-.20,-.01,b)*(1-wa)+wa*(.62+.3*tief),0,1); return np.clip(o,0,1),None,None
    if volk=='bronzehorn':   # Steppe: goldenes, vom Wind gelegtes Gras, dunkle Heide, ausgetretene Erde
        t=g1*1.05+g2*.6+g3*.2; o=stufen_(t,['#5f552c','#7f6f38','#a08848','#bd9f58'],[-.42,-.06,.34],.13); st_=np.clip(grid(S,(L_/.42,L_/.10),871)*.9+grid(S,(L_/.20,L_/.06),873)*.6,-1,1); o=o*(1+(korn-1)*.65)*(1+.16*st_)[...,None]
        he=sm(.16,.34,fbm(S,c(6),4,872)*naht+g3*.3); o=mix(o,stufen_(g3+(korn[...,0]-1),['#4a3a28','#604a32','#775c3c'],[-.12,.25],.12),he*.7); er=sm(-1.5,.3,pd+g2*2.2+g1*1.6+g3*.8-.6)*(pd<.2); o=mix(o,hexc('6b5538')*(1+(korn-1)[...,0:1]*.6),er*.6); EXTRA['h']=st_*.008+he*.03; return np.clip(o,0,1),None,None
    if volk=='duene':   # Sand: grosse Duenenruecken mit scharfem Kamm, darauf feine Rippeln quer zum Wind
        q_=(X*.80+Y*.60+g1*3.4+g2*.8)/8.5; f=q_-np.floor(q_); ruecken=np.where(f<.74,f/.74,(1-f)/.26); ruecken=ruecken*ruecken*(3-2*ruecken)*naht; t=g1*.55+g2*.35+(ruecken-.5)*1.0; o=stufen_(t,['#7c5a34','#946f42','#ae8953','#c5a26e'],[-.42,.0,.42],.12)*(1+(korn-1)*.16); lee=(f>=.74)*sm(.0,.5,ruecken)*naht; o=o*(1-.20*lee)[...,None]
        ph=(X*.86+Y*.51+g2*.10+g1*.75)*2*np.pi/.55+g3*.45; w=np.sin(ph)*.5+.25*np.sin(2*ph+.9); ri=(1-lee*.85)*(.45+.55*sm(-.4,.3,g2+g1*.4)); o=o*(1+.13*w*ri)[...,None]; ge=sm(.36,.52,fbm(S,c(5),4,881)*naht)*sm(-.6,-1.4,pd); o=mix(o,hexc('8a6a48')*(.8+.5*(korn-.6)),ge*.6); EXTRA['h']=ruecken*.10+w*ri*.013*(1-ge); return np.clip(o,0,1),None,None
    if volk=='untote':  # Aschegrund mit hellen Kieswegen, darin rechteckige Beete aus dunkler Erde (Steinrand kommt als Netz dazu)
        t=g1*1.0+g2*.6+g3*.2; o=stufen_(t+fbm(S,c(4.5),3,815)*naht*.5,['#54555a','#6d6e74','#8b8c91'],[-.30,.24],.10)*(1+(korn-1)*.26); b=np.full(S,-9.,np.float32)
        for x0,x1,y0,y1 in beete(): b=np.maximum(b,np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)))
        e=stufen_(g2+g3*.7,['#29272a','#363338','#454148'],[-.15,.25],.08)*(1+(korn-1)*.9)*(1+.10*np.sin(np.where(Y>X,Y,X)*2*np.pi/.8+w1*3))[...,None]; o=mix(o,e,sm(-.02,.06,b)); return np.clip(o,0,1),None,None
    # Orcs: Ockerflaechen, Schlackefelder aus schwarzen Schollen, Glutrisse. Wege bleiben frei
    t=g1*1.0+g2*.6+g3*.2; o=stufen_(t,['#6b452c','#8f5f3a','#b07c4c','#c99a68'],[-.36,.0,.40],.08)*(1+(korn-1)*.55)
    frei=sm(-1.0,-3.0,pd)*sm(46.2,48.5,R); s1=fbm(S,c(9),3,821)*naht; esse=np.exp(-(((X-82)/11)**2+((Y-62)/14)**2)); s_=s1*1.15+g3*.30+w1*.25+esse*.55-.20; sf=sm(-.035,.035,s_)*frei; sf=np.where(frei>.02,sf,0)
    vl,vd=voro(X+w1*.25,Y+w2*.25,jit(-2,LANDL+2,-2,LANDL+2,.95,822,.5).astype(np.float32)); ton=rnd(vl,823); sch=stufen_(ton+(korn[...,0]-1)*.5,['#2a2524','#3a3431','#4d443f'],[.35,.75],.12)*(1+(korn-1)*.6)
    hitze=sm(.10,.55,s_+g2*.25)*sf; ri=(1-sm(.0,.055,vd))*sf
    # lange Risse durch den Ocker, vom Schlackefeld weg duenner
    f1=fbm(S,c(24),4,834)*naht+g3*.03; gx=np.abs(np.gradient(f1,axis=1))+np.abs(np.gradient(f1,axis=0)); ab=np.abs(f1)/np.maximum(gx/res,.02); br=np.clip(-.05+.26*sm(-.25,.35,g1+g2*.5)+g3*.10,.001,.20); lang=(1-sm(br*.55,br,ab))*frei; saum=(1-sm(br,br+.75,ab+g3*.35))*frei
    o=mix(o,hexc('3a2a22')*(1+(korn-1)[...,0:1]*.6),np.clip(saum*.80,0,1)); o=mix(o,hexc('5a3a28'),(1-sm(.0,.10,np.abs(s_+.05)))*frei*.6*(1-sf)); o=mix(o,sch,sf); o=o*(1-.55*np.maximum(ri,lang))[...,None]
    glut=np.maximum(ri*np.clip(hitze*1.15,0,1),lang*(.55+.45*sm(-.3,.3,g2))); halo=cv2.resize(cv2.GaussianBlur(cv2.resize(glut.astype(np.float32),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),.55/res/8),S[::-1])
    gl=np.stack([0*glut,np.clip(halo*2.2,0,1),glut],-1); cv2.imwrite(OUT+'T_land_orcs_GL.png',(cv2.resize(gl.astype(np.float32),(3072,3072),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
    return np.clip(o,0,1),(sf,vd,lang,ton),sf
def land(N,volk='menschen'):
    # x,y 0..84, viermal gedreht ; Rand der Schlucht bei r=45, Bruecke auf der Diagonalen
    global ERDE; p=VOLK[volk]; ERDE=bool(p.get('duerr')); L=LANDL; res=L/N; x=(np.arange(N,dtype=np.float32)+.5)*res; y=L-(np.arange(N,dtype=np.float32)+.5)*res; X,Y=np.meshgrid(x,y); S=X.shape; c=lambda m:(L/m,L/m); naht=sm(0,2.5,X)*sm(0,2.5,Y)
    w1=fbm(S,c(2.5),4,205)*naht; w2=fbm(S,c(2.5),4,206)*naht; big=fbm(S,c(7),4,73)*naht; xx=X+w1*.05; yy=Y+w2*.05; R=np.hypot(X,Y); pd=wege(X,Y)+w1*.35
    # Platten im Verband, Fugen liegen auf der Naht zwischen zwei Vierteln
    hh,bz0,bz1=p.get('platte',(.525,.56,.26)); zi=np.floor(yy/hh); bz=bz0+bz1*rnd((zi.astype(int)%512),301); u=xx/bz+rnd(zi.astype(int)%512,302)*(zi>0)*0; si=np.floor(u); f=u-si; ja=lambda k:(rnd(((k.astype(int)*57+zi.astype(int)*131)%8192),303)-.5)*.5*(k>0)
    l0=ja(si); l1=ja(si+1); li=f<l0; ri=f>=1+l1; si=np.where(li,si-1,np.where(ri,si+1,si)); f=u-si; l0=ja(si); l1=ja(si+1); D=np.minimum(np.minimum(f-l0,1+l1-f)*bz,np.minimum(yy-zi*hh,(zi+1)*hh-yy)); l=((si.astype(int)*57+zi.astype(int)*131)%8000).astype(np.int32)
    if p.get('form'):   # gebrochene Platten (Tideshell) oder sechseckige Basaltkoepfe (Bronzehorn) statt Reihen
        f_=p['form']; sechs=volk=='bronzehorn'; l,D=voro(xx,yy,jit(-3,L+3,-3,L+3,f_*(.866 if sechs else 1.),331,.16 if sechs else .62,1.155 if sechs else 1.12).astype(np.float32)); l=(l%8000).astype(np.int32)
    # Randstein
    vl,vd=voro(xx,yy,jit(-2,L+2,-2,L+2,.62,221,.3).astype(np.float32)); rb=(pd>0)&(pd<.52)&(not p.get('duerr'))&(not p.get('ohnerand')); l=np.where(rb,vl%900+8000,l).astype(np.int32); D=np.where(rb,np.minimum(vd,np.minimum(pd,.52-pd)),np.where((pd>=.52)&(not p.get('ohnerand')),np.minimum(D,pd-.52),D))
    H,ms,cr,q=stones(l%8192,D,X,Y,res,231,gap=.004,edge=.032,hvar={'bronzehorn':.016,'duene':.012,'see':.008}.get(volk,.006),tilt=.010 if p.get('ohnerand') else .006,crack=.05 if not p.get('sand') else .3,cs=.9); keep=sm(-.02,.03,pd); insel=None
    if p.get('ohnerand'): keep=np.where(rnd(l,337)<.5+.5*sm(-.6,.5,D+pd),1,0)*sm(-.02,.03,pd+.0)   # der Rand bricht aus, statt einer Linie zu folgen
    if p.get('sand'): keep=keep*(1-sm(.10,.34,fbm(S,c(6.5),4,341)*naht+fbm(S,c(.9),3,342)*.18-.28*sm(1.,4.,pd)+.10-H*3.*(H<0)))   # Sand weht über die Platten, zuerst in die Fugen
    if p.get('inseln'): insel=sm(.30,.34,fbm(S,c(8),3,351)*naht+(rnd(l,352)-.5)*.34)*(pd<-1.4)*(R>48.); H=H+insel*(.02+.13*rnd(l,353)); keep=np.maximum(keep,insel)
    fine=grid(S,c(.05),71); f2=fbm(S,c(.22),3,72); soil=pal(.45+q['n1']*.3+q['n2']*.3+q['big']*.15,p['boden']); peb=np.maximum(0,grid(S,c(.16),74)-.45)*2; soil=mix(soil,hexc('857a6b'),np.clip(peb,0,1)*.6); Hs=-.03+q['n1']*.018+peb*.028+f2*.008
    gr=pal(.42+f2*.26+fine*.24+big*.30,p['gras']); Hg=.03+f2*.035+fine*.018+big*.05; gm=sm(-.5,.25,(-pd-.45)*.6+big*.5+q['n1']*.4+.25); gm=gm*(1-sm(47.3,45.8,R+w1*.6)*.45)
    if p.get('duerr'):   # rissiger Lehm statt Gras: Schollen mit hochstehenden Raendern, in Senken Staub
        cw,cd=voro(X+w1*.2+q['n1']*.10,Y+w2*.2+q['n2']*.06,jit(-2,L+2,-2,L+2,1.05,77,.5).astype(np.float32)); c2,d2=voro(X+q['n1']*.08,Y+q['n2']*.08,jit(-2,L+2,-2,L+2,.42,78,.5).astype(np.float32)); zone=sm(-.35,.25,big*.8+q['n1']*.3)*np.minimum(1,naht+.3)
        ri=(1-sm(.008,.035,cd))*zone; r2=(1-sm(.004,.016,d2))*zone*(rnd(cw,79)<.5)*.6; gr=pal(.45+f2*.16+fine*.10+big*.22+(rnd(cw,80)-.5)*.16*zone,p['gras']); gr=gr*(1-np.maximum(ri*.62,r2*.5))[...,None]; Hg=.012+f2*.014+fine*.008-ri*.05-r2*.02+sm(.0,.12,cd)*.014*zone; gm=sm(-.6,.1,(-pd-.2)*.8+big*.3+.3)
    import platten; PL={'menschen':('gras-reif',(1.,1.,.97),1.),'orcs':('ocker-erde',(1.02,.95,.84),.93),'untote':('ocker-erde',(.60,.72,.98),.72),'elfen':('gras-reif',(1.05,.86,.62),.72),'see':('ocker-erde',(.66,.80,1.0),.85),'bronzehorn':('gras-reif',(1.12,1.,.60),.9),'duene':('ocker-erde',(1.,1.,.95),1.1)}[volk]; pm=1/res; A1=platten.leg(platten.lade(PL[0],6.5,pm),X,Y,pm,.35); A2=platten.leg(platten.lade(PL[0],9.7,pm),X,Y,pm,-.9,200,90); wz=sm(-.12,.12,fbm(S,c(3.2),3,612)*naht)[...,None]; gp=(A1*(1-wz)+A2*wz)*np.array(PL[1],np.float32)*PL[2]*(1+big*.22)[...,None]
    if p.get('duerr'): gp=gp*(1-np.maximum(ri*.60,r2*.45))[...,None]
    glut=None
    if volk in VOLK: gp,glut,schl=grosse_formen(volk,gp,X,Y,R,pd,res,S,c,naht,w1,w2); 
    gr=gp; soil=soil*.25+gp*.54; Hg=Hg+(gp.mean(-1)-cv2.GaussianBlur(gp.mean(-1),(0,0),max(1,.12/res)))*.16
    if 'h' in EXTRA:
        if volk=='bronzehorn': Hg=Hg+EXTRA['h']
        else: Hg=.02+big*.02+fine*.0012+f2*.003+EXTRA['h']+(gp.mean(-1)-cv2.GaussianBlur(gp.mean(-1),(0,0),max(1,.12/res)))*.03   # glatter Sand, nur Rippeln und Duenen
        soil=mix(soil,gr,np.full(S,.75,np.float32)); gm=np.maximum(gm,sm(.1,-.5,pd))
    if glut is not None: sf_,vd_,la_,to_=glut; Hg=Hg*(1-sf_)+sf_*(.03+sm(.0,.16,vd_)*(.05+.07*to_))-la_*.05; soil=mix(soil,gr,np.maximum(sf_,la_)); gm=np.maximum(gm,np.maximum(sf_,la_))
    gm=np.maximum(gm,1-keep) if p.get('sand') else gm; G=mix(soil,gr,gm); HG=Hs*(1-gm)+Hg*gm; sc=pal(.5+q['big']*.10+(rnd(l%8192,241)-.5)*.62,p['stein'])*(1+(rnd(l%8192,242)-.5)*.20)[...,None]; sc=sc*np.where(rb,1.14,1.)[...,None]; sc=np.where(rb[...,None]&(volk=='elfen'),hexc('9c8662')*(.86+.28*rnd(l%8192,243))[...,None],sc); fu=mix(sc*.76,mix(soil,gr,sm(-.1,.6,q['big']*naht+q['n1'])*.7),sm(-.1,.45,q['big']*naht*.6+q['n1']*.5)*.75); st=sc*ms[...,None]+fu*(1-ms)[...,None]
    C=mix(G,st,keep); H=HG*(1-keep)+(H+.05*rb)*keep; C2,H2,Mo=moss(C,H,ms,q,res,X,Y,251,(-.40+.40*sm(2.,.3,pd)) if p['reif'] else (-.12+.50*sm(2.6,.2,pd)) if p.get('moos') else -.9); C=mix(C,C2,keep*(1-.55*p['reif'])); H=H*(1-keep)+H2*keep; Cg,Hg_=gemalt(C,H,l%8192,D,ms,q,X,Y,res,245,.62); C=mix(C,Cg,keep); H=H+(Hg_-H)*keep
    if p['reif']: # Reif: auf Halmen, an Fugen und Plattenkanten, in kalten Senken
        re=np.clip(sm(-.25,.55,big*.7+f2*.5+fine*.25)*(1-keep)*.0+keep*np.clip(sm(.10,.02,q['d'])*.42+sm(.2,.7,q['n1']+q['big']*.6)*.10+sm(3.2,.2,pd+q['n1']*2.2)*(.16+.22*sm(-.2,.4,q['n1']+f2*.4)),0,.6),0,.75); C=mix(C,hexc('c2cac9'),re*.55)
    if p.get('duerr'): st_=sm(-.2,.9,q['n1']*.35+big*.25+sm(2.2,.0,pd)*1.2-.35); st_=np.maximum(st_,sm(.10,.0,D)*.55); C=mix(C,hexc('a0744e'),st_*keep*.42); C=C*np.where(keep>.5,1.05,.94)[...,None]
    if p.get('gold'):   # Goldnaehte: nur in einem Teil der Fugen, wie geflickter Stein
        pf_=sm(.30,.50,rnd(l,381)*.5+fbm(S,c(3.5),3,382)*naht*.6+.20); go=sm(.044,.028,D+q['n2']*.004)*keep*pf_*sm(.6,1.6,pd); gc=pal(.5+q['n1']*.5+q['n2']*.3,['#7a5a26','#a88238','#cda650','#e6c878']); C=C*(1-.22*sm(.10,.03,D)*keep*pf_)[...,None]; C=mix(C,gc,go*.85); H=H+go*.016
        r=np.random.default_rng(383); mu=np.zeros(S+(3,),np.uint8); ma=np.zeros(S,np.uint8); n=52000; xy=r.integers(0,N,(n,2)); d=pd[xy[:,1],xy[:,0]]; m=np.where((r.random(n)<np.where(d<0,.55,.55*np.exp(-np.maximum(d,0)*1.5)))&(R[xy[:,1],xy[:,0]]>46)&(EXTRA['w'][xy[:,1],xy[:,0]]<.5))[0]   # Muschelbruch
        for k in m: a_=float(r.uniform(0,180)); s_=float(np.clip(r.lognormal(.7,.45),1.2,5)); f_=np.array([[214,205,186],[190,176,160],[150,142,140],[226,220,208]][r.integers(4)])*r.uniform(.6,.95); cv2.ellipse(ma,(int(xy[k,0]),int(xy[k,1])),(int(s_*1.2+.5),int(s_*.8+.5)),a_,0,360,255,-1,cv2.LINE_AA); cv2.ellipse(mu,(int(xy[k,0]),int(xy[k,1])),(int(s_*1.2+1.5),int(s_*.8+1.5)),a_,0,360,f_.tolist(),-1)
        a_=(ma.astype(np.float32)/255)[...,None]; C=C*(1-.4*np.roll(ma,(2,2),(0,1)).astype(np.float32)/255*(1-a_[...,0]))[...,None]; C=C*(1-a_*.9)+mu.astype(np.float32)/255*a_*.9; H=H+cv2.GaussianBlur(a_[...,0],(0,0),1.)*.014
        w_=EXTRA['w']*(1-keep); w_=np.maximum(w_,.40*sm(1.4,.0,pd+q['n1'])*sm(-.02,.03,pd)*sm(-.2,.3,q['big'])); wn=(w_>.545).astype(np.uint8); dt=lambda a:cv2.distanceTransform(a,cv2.DIST_L2,5)*res; sd=np.clip(.5+(dt(wn)-dt(1-wn))/3.2,0,1).astype(np.float32); kl=lambda a:(cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8); g_=kl(w_); cv2.imwrite(OUT+'T_land_see_P.png',np.dstack([g_*0,g_,kl(sd)]))   # R: Abstand zum Ufer, .5 = Wasserlinie
    if p.get('laub'):  # gefallenes Kupferlaub: dicht neben dem Hof, einzelne Blaetter auf den Platten
        r=np.random.default_rng(91); q=1/res; Bm=np.zeros(S+(3,),np.uint8); Ba=np.zeros(S,np.uint8); Bh=np.zeros(S,np.float32); cols=np.array([[0x5a,0x2e,0x1b],[0x7c,0x40,0x22],[0x9a,0x5a,0x2e],[0xb0,0x6e,0x3c],[0xc4,0x8a,0x56]]); t=np.linspace(0,1,6); pr=np.sin(np.pi*t**.8)**.9
        big_=sm(-.10,.30,fbm(S,c(6),4,841)*naht)*.85+.10; n=190000; xy=r.uniform(0,L,(n,2)); ix=(xy[:,0]/res).astype(int); iy=((L-xy[:,1])/res).astype(int); d=pd[iy,ix]; pw=np.where(d<-.2,.12+.80*big_[iy,ix],np.where(d<1.6,.30*np.exp(-np.maximum(d,0)*1.8),.012)); m=np.where((r.random(n)<pw)&(R[iy,ix]>45.3))[0]; print('Blaetter',len(m))
        for k in m:
            a=r.uniform(0,2*np.pi); l=r.uniform(.21,.37)*q; w=l*r.uniform(.22,.34); b=r.uniform(-.25,.25)*l; ca,sa=np.cos(a),np.sin(a); cx=ix[k]; cy=iy[k]; f=lambda o:np.stack([cx+(t-.5)*l*ca-(o*pr*w+b*t*t)*sa,cy+(t-.5)*l*sa+(o*pr*w+b*t*t)*ca],1); A_,M_,B_=[np.round(f(o)*8).astype(np.int32) for o in(-1,0,1)]; c0=cols[min(4,int(abs(r.normal(1.6,1.2))))]*r.uniform(.8,1.12)
            cv2.fillPoly(Ba,[np.concatenate([A_,B_[::-1]])],255,cv2.LINE_AA,3); cv2.fillPoly(Bm,[np.concatenate([A_,M_[::-1]])],np.clip(c0*1.15,0,255).tolist(),cv2.LINE_AA,3); cv2.fillPoly(Bm,[np.concatenate([M_,B_[::-1]])],(c0*.80).tolist(),cv2.LINE_AA,3)
        sh=cv2.GaussianBlur(np.roll(Ba,(int(.03*q),int(.03*q)),(0,1)),(0,0),.02*q).astype(np.float32)/255; al=(Ba.astype(np.float32)/255)[...,None]; C=C*(1-.40*sh*(1-al[...,0]))[...,None]; z=platten.leg(platten.spur('holz',2.6,q,.4,.10),X,Y,q,.7); C=C*(1-al)+np.clip(Bm.astype(np.float32)/255*np.exp(z*.9),0,1)*al; H=H+cv2.GaussianBlur(Ba,(0,0),.012*q).astype(np.float32)/255*.022
    finish('land',H,C,.92-.1*ms*keep,res,np.stack([gm*(1-keep),keep,Mo],-1)); print(name_mean(C)); 
    for k in('M.png','C.png','N.png','ORM.png','H.npy','E.png'): os.replace(OUT+f'T_land_{k}',OUT+f'T_land_{volk}_{k}')
if __name__=='__main__':
    PLATTEN={'disc':.8,'land':.75}.get(sys.argv[1],1.); RUHE={'disc':.14}.get(sys.argv[1],RUHE)
    {'disc':disc,'arm':arm,'land':land}[sys.argv[1]](int(sys.argv[2]),*sys.argv[3:])
