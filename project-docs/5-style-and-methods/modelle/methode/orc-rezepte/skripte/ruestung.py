"""ruestung.py: gear of version 0.8 for the warrior. python ruestung.py builds ruest.pkl: three shoulder lames, back harness, iron straps on the anvil, chains.
dazu(P): adds it to the painted figure; warp(P): smaller hump, bigger head further forward; schild(P): smeared team paint on the shield"""
import sys,pickle,numpy as np,orc
from orc import *
from scipy.ndimage import gaussian_filter
V_=1.15; LED=hexc('#3a2618')
def sst_(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lamen(k):
    S=p3(712,388,345)+A(0,8,-14); g=S3(S-A(125,100,95),S+A(125,130,140),V_,m=20); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); g.d[:]=120
    for b,off in((torso_sd(3.5,False,95.),0.),(arm_sd(True,3.5,False,95.)[0],0.)):
        bd=gaussian_filter(np.minimum(b.d,95),2.2); g.d=smin(g.d,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=95.).reshape(g.n).astype(F),F(30))
    del I; off,a,b,hw=((36,-62,4,82),(31,-16,40,76),(26,24,84,66))[k]; g.d=np.abs(g.d-F(off))-F(4.2 if k else 4.8)
    def m(P):
        x,y,z=(P-S).T; th=np.degrees(np.arctan2(y,z+34)); n=noise(P,.03,50+k); e=np.maximum((a-th)*1.7,(th-b-7*n-4*noise(P,.09,53+k))*1.7); return np.maximum(e,np.abs(x-2)-hw*(1-.10*((th-a)/(b-a))**2)-4*n)
    g.cut(m); rg=np.random.default_rng(60+k); rv=[]
    def hit(th,x):
        d=A(0,np.sin(np.radians(th)),np.cos(np.radians(th))); o=S+A(x,0,-34); t=np.linspace(30,150,240); v=g.at(o+d*t[:,None]); i=np.flatnonzero(v<0); return (o+d*t[i[-1]],d) if len(i) else None
    for th in((a+9,b-9) if k else (a+10,(a+b)/2,b-9)):
        for x in(-hw+13,0,hw-12) if k else (-hw+13,-hw*.33,hw*.33,hw-12):
            h=hit(th,x+2)
            if h: rv.append(h)
    if not k:
        for _ in range(4):
            h=hit(rg.uniform(a+15,b-12),rg.uniform(-50,50))
            if h: g.cap(h[0]-h[1]*12,h[0]+h[1]*12,rg.uniform(3.5,8),None,1.5,op='-')
    if k:      # raised rim and a stitched seam, big hammered bumps
        def rim(P): x,y,z=(P-S).T; th=np.degrees(np.arctan2(y,z+34)); e=np.minimum(np.minimum((th-a)*1.7,(b-th)*1.7),hw-np.abs(x-2)); return 2.2*np.exp(-((e-5)/4.5)**2)-1.8*np.exp(-((e-17)/2.)**2)*(.6+.4*np.sign(np.sin((x+th*1.7)*.55)))+2.4*noise(P,.035,58+k)-1.6*np.exp(-(noise(P,.05,59+k)/.06)**2)
        g.band(rim,6)
    g.band(lambda P:dent(P,.9 if not k else .5,54+k),6); p=g.mesh('lame%d'%k,'chest',IRON if not k else LED,1,1,rough=.7,metal=.7*(k==0)); R=[rivet(c+n*.5,n,6. if not k else 5.,'chest') for c,n in rv]
    for r in R: r.lame=k
    return [p]+R
def gurt():
    b=torso_sd(3.,False,30.); b.d=gaussian_filter(b.d,1.2)
    def hit(o,d,off):
        o=A(*o); d=nrm(A(*d))
        for _ in range(160): o=o+d*np.clip(float(b.at(o[None])[0])-off,0,5)
        return o
    bk=lambda y,z,off=12:hit((-230,y,z),(1,0,0),off); P=[]
    def riemen(pts,w,th):
        C=spline(np.array(pts),70); C=b.snap(C,12.,6); m=S3(C.min(0)-30,C.max(0)+30,V_)
        for i in range(len(C)-1):
            c=(C[i]+C[i+1])/2; t=nrm(C[i+1]-C[i]); n=b.grad(c[None],5)[0]; n=nrm(n-t*(n@t)); m.bx(c,(np.linalg.norm(C[i+1]-C[i])*.5+2.2,w*(1+.10*np.sin(i*.31)),th),2.5,np.stack([t,np.cross(n,t),n],1),1.6)
        m.band(lambda P:.8*noise(P,.10,70)+.5*noise(P,.3,71),5); P.append(m.mesh('gurt','chest',LED,1,1,rough=.72)); return C
    ring_=bk(-72,430); r1=riemen([hit((60,-60,640),(-.1,0,-1),12),hit((10,-52,640),(-.2,0,-1),12),bk(-62,490),ring_,bk(-30,372),bk(30,330),bk(84,300)],17,3.8); r2=riemen([ring_,bk(-98,404),hit((-10,-230,380),(0,1,0),12),hit((60,-230,366),(0,1,0),12)],13,3.4)
    n=b.grad(ring_[None],5)[0]; t=nrm(np.cross(n,A(0,0,1))); u=np.cross(n,t); a=np.linspace(0,2*np.pi,60); P.append(tube((ring_+n*7+(t*np.cos(a)[:,None]+u*np.sin(a)[:,None])*23)*K,lambda q:K*5.+0*q,n=60,m=16,raw=True,col=IRON,rough=.6,metal=.7,bone='chest',name='ring'))
    for C in(r1,r2):
        for i in(12,24,46,58): q=C[i]; n_=b.grad(q[None],5)[0]; P.append(rivet(q+n_*4.,n_,4.6,'chest'))
    pickle.dump(ring_+n*9,open('/root/w/ring.pkl','wb')); return P
def ambossband():
    up=nrm(A(.36,-.34,.87)); lat=nrm(A(0,1,0)-up*up[1]); fw=np.cross(lat,up); R=np.stack([fw,lat,up],1); B=p3(632,72,328); T=p3(602,122,202); H_=float(np.linalg.norm(T-B)); tilt=(T-B)-up*((T-B)@up); at=lambda t,f,l,u=0:B+up*(H_*t+u)+tilt*t+fw*f+lat*l; P=[]
    def eisen(pts,ax,w,th,seed,rv):
        m=S3(np.min(pts,0)-35,np.max(pts,0)+35,V_)
        for a,b in zip(pts[:-1],pts[1:]):
            t=nrm(b-a); y=nrm(ax-t*(ax@t)); n=np.cross(t,y); m.bx((a+b)/2,(np.linalg.norm(b-a)/2+th*.8,w,th),2.,np.stack([t,y,n],1),1.4)
        m.band(lambda P:dent(P,.8,seed),5); P.append(m.mesh('strip','chest',IRON*1.2,1,1,rough=.6,metal=.8))
        for a,b in zip(pts[:-1],pts[1:]):
            L=np.linalg.norm(b-a); t=nrm(b-a); y=nrm(ax-t*(ax@t)); n=np.cross(t,y); cen=at(.5,0,0); n=n*np.sign(n@((a+b)/2-cen))
            for q in np.linspace(.16,.84,max(int(L//38),1)) if L>30 else []: P.append(rivet(lerp(a,b,q)+n*(th+.5),n,6.2,'chest'))
    for l0,sd in((-38,80),(34,81)): eisen([at(.70,40,l0),at(.90,55,l0),at(1.03,65,l0,1),at(1.03,-65,l0,1),at(.90,-55,l0),at(.70,-40,l0)],lat,13,4.2,sd,1)
    q=[at(.42,s*39,r*41) for s,r in((1,1),(1,-1),(-1,-1),(-1,1),(1,1))]; eisen(q,up,10,4.4,82,1)
    P.append(chain(np.array([at(.42,s*47,r*49,8*np.sin(3*a)) for a,(s,r) in enumerate([(1,.2),(1,-.9),(.3,-1.05),(-.8,-1.),(-1.1,-.2),(-1,.8),(-.1,1.1),(.9,.9),(1,.25)])]),'chest',step=20,seed=84,l=14.5,w=8.4,r=4.1))
    for p in P: p.amb=True
    P.append(('zug',at(.42,-50,-10))); return P
def bau(k): return lamen(k) if k<3 else gurt() if k==3 else ambossband()
def dazu(P,trafo):
    N=[]; R=pickle.load(open('/root/w/ruest.pkl','rb')); z=None
    for p in R:
        if isinstance(p,tuple): z=trafo(p[1][None]*K)[0]/K; continue
        if getattr(p,'amb',False): p.v=trafo(p.v)
        N.append(p)
    r=pickle.load(open('/root/w/ring.pkl','rb')); u=np.linspace(0,1,9)[:,None]; C=z+(r-z)*u+A(-26,0,-16)*np.sin(np.pi*u); N.append(chain(C,'chest',step=20,seed=85,l=14.5,w=8.4,r=4.1)); return P+N
def feld(v):
    x,z=v[:,0],v[:,2]; return .115*sst_(.42,.02,x)*sst_(1.30,1.85,z)
def warp(P):
    n0=np.array([.42,0,1.52])
    for p in P:
        b=str(p.bone); v=p.v.copy()
        if getattr(p,'fertig',False): continue
        if b in('head','jaw'): v=n0+(v-n0)*1.12+np.array([.045,0,.045])
        elif p.name=='anvil' or getattr(p,'amb',False): v[:,2]-=.05
        elif b.startswith('item') or b.startswith('hand') or b.startswith('claw'): pass
        else: v[:,2]-=feld(v)
        p.v=v
    return P
def schild(P):
    """a broad smeared slash and a thinner one across the upper plate, dry brush, in team colour; no sign"""
    F_=[p for p in P if str(p.bone)=='itemL' and p.name in('shield','strip','rivet')]; S=[p for p in F_ if p.name=='shield'][0]; lo,hi=S.v.min(0)/K,S.v.max(0)/K; print('shield px',lo.round(),hi.round())
    for p in F_:
        q=p.v/K; n=np.nan_to_num(p.normals()); m=np.zeros(len(q)); L=np.array([hi[0]-lo[0],hi[1]-lo[1]])
        for c,an,w,ln,s in(((.60,.50),38,25,.46,1),((.47,.42),44,11,.36,2)):
            c=lo[:2]+L*c; d=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))]); r=q[:,:2]-c; a=r@d; o=r@np.array([-d[1],d[0]]); u=a/(L.max()*ln); Q=np.stack([a*.10,o,0*a],-1); w_=w*np.clip(1.15-.45*(u+1)/2+.25*noise(np.stack([a,0*a,0*a],-1),.03,90+s),.2,1.4)
            e=np.clip((w_-np.abs(o)+5*noise(Q,.16,91+s))/3.,0,1)*np.clip((1-np.abs(u))*9+1.3*noise(Q,.22,92+s),0,1); dry=np.clip(1.25-.55*np.maximum(u,0)+.9*noise(Q,.30,93+s)+.35*noise(q,.12,94),0,1); m=np.maximum(m,e*dry)
        m*=np.clip((-n[:,2]-.1)*4,0,1); m=np.clip(m*1.1,0,1); col=(.42*(1+.18*noise(q,.2,95)))[:,None]*np.ones(3); p.col=p.col*(1-m[:,None])+col*m[:,None]; o1=np.ones(len(q)); p.team=np.maximum(np.asarray(p.team)*o1,m); p.metal=np.asarray(p.metal)*o1*(1-m); p.rough=np.asarray(p.rough)*o1*(1-m)+.8*m; print('paint',p.name,round((m>.5).mean(),2)) if p.name=='shield' else 0
    return P
if __name__=='__main__':
    from multiprocessing import get_context; import umhang2
    def job(k): return umhang2.baue(k-10) if k>=10 else bau(k)
    import __main__; __main__.job=job
    with get_context('fork').Pool(3) as pool: R=pool.map(job,[int(x) for x in sys.argv[1:]] or [10,11,4,3,0,1,2],1)
    if len(R)==7: pickle.dump(R[:2],open('/root/w/umhang2.pkl','wb'),4); pickle.dump(sum(R[2:],[]),open('/root/w/ruest.pkl','wb'),4)
    elif len(R)==5: pickle.dump(sum(R,[]),open('/root/w/ruest.pkl','wb'),4)
    print([len(r) if isinstance(r,list) else len(r.v) for r in R])
