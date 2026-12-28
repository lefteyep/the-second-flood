"""Bronzehorn barracks, stages 1 to 3 and the ruin, after kaserne.png. Game axes in metres: x right, y up, z front. Output bau_bronzehorn.json in the arena's own format."""
import sys,json,base64,pickle,time; sys.path[:0]=['/root/w/ox','/root/w/bau']
from base import *; from tex import RECT,S
rg=np.random.default_rng(4); U3=np.array([0,1.,0])
def uv(n,a,b,pad=3):
    x,y,w,h=RECT[n]; a=np.clip(a,0,1); b=np.clip(b,0,1); return np.stack([(x+pad+a*(w-2*pad))/S,(y+pad+b*(h-2*pad))/S],-1)
class M:
    def __init__(s): s.v=[];s.f=[];s.u=[];s.n=0;s.k=[]
    def add(s,v,f,u,kind=0):
        v=np.asarray(v,float); s.v.append(v); s.f.append(np.asarray(f)+s.n); s.u.append(np.asarray(u,float)); s.k.append(np.full(len(v),kind)); s.n+=len(v)
    def arr(s): return np.concatenate(s.v),np.concatenate(s.f).astype(int),np.concatenate(s.u),np.concatenate(s.k)
def quads(a,b,wrap=False):
    i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); q=(i*b+j).ravel(); return np.r_[np.c_[q,q+1,q+b+1],np.c_[q,q+b+1,q+b]]
def out(v,f,c):
    """faces look away from c (point or per-face points)"""
    p=v[f]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); bad=(n*(p.mean(1)-c)).sum(1)<0; f=f.copy(); f[bad]=f[bad][:,::-1]; return f
def log(m,a,b,r,seg=7,r2=None,rect='log',strip=None,L=3.,n=2,sag=0.):
    a,b=np.array(a,float),np.array(b,float); r2=r2 or r*.88; d=nrm(b-a); s=nrm(np.cross(d,[.31,.2,.93])); w=np.cross(d,s); t=np.linspace(0,1,n); an=np.linspace(0,2*np.pi,seg+1); C=a+(b-a)*t[:,None]-U3*(sag*np.sin(np.pi*t))[:,None]; R=(r+(r2-r)*t)[:,None]*(1+.10*np.sin(an*2+a[0]*9))[None]; v=C[:,None]+(s*np.cos(an)[:,None]+w*np.sin(an)[:,None])[None]*R[...,None]; k=rg.integers(4) if strip is None else strip; l=np.linalg.norm(b-a); o=rg.random()*max(0,1-l/L); u=uv(rect,(k+.03+.94*np.tile(an/(2*np.pi),(n,1)))/4,o+np.repeat(t[:,None],seg+1,1)*min(1,l/L)); v=v.reshape(-1,3); f=quads(n,seg+1); m.add(v,out(v,f,(a+b)/2),u.reshape(-1,2))
    for e,c,sg in ((v[:seg+1],a,-1),(v[-seg-1:],b,1)):
        vv=np.r_[e[:-1],[c]]; j=np.arange(seg); ff=np.c_[j,(j+1)%seg,0*j+seg]; uu=uv('stone',.5+.0*vv[:,0],.5+.0*vv[:,0]); aa=an[:-1]; uu=np.r_[uv('plank',.12+.05*np.cos(aa),.5+.02*np.sin(aa)),uv('plank',np.array([.12]),np.array([.5]))]; m.add(vv,out(vv,ff,c-d*sg*.1),uu)
def rope(m,P,r=.035,seg=6,n=10):
    P=np.array(P,float); C=curve(P,n) if len(P)>2 else P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]; d=nrm(np.gradient(C,axis=0)); s=nrm(np.cross(d,[.2,.3,.9])); w=np.cross(d,s); an=np.linspace(0,2*np.pi,seg+1); v=(C[:,None]+(s[:,None]*np.cos(an)[None,:,None]+w[:,None]*np.sin(an)[None,:,None])*r).reshape(-1,3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; t=(L/(r*45)); t=np.abs((t%2)-1); u=uv('rope',np.tile(an/(2*np.pi),(n,1)),np.repeat(t[:,None],seg+1,1)); f=quads(n,seg+1); m.add(v,out(v,f,np.repeat(C[:-1],seg,0)[np.r_[np.arange(len(f)//2),np.arange(len(f)//2)]]),u.reshape(-1,2))
def lash(m,c,ax,r,h=.14):
    """rope wrapping as a short ribbed sleeve"""
    c=np.array(c,float); ax=nrm(np.array(ax,float)); s=nrm(np.cross(ax,[.31,.2,.93])); w=np.cross(ax,s); an=np.linspace(0,2*np.pi,9); t=np.linspace(-.5,.5,5); R=r*np.array([1.02,1.22,1.16,1.22,1.02]); v=(c+ax*(t*h)[:,None])[:,None]+(s*np.cos(an)[:,None]+w*np.sin(an)[:,None])[None]*R[:,None,None]; v=v.reshape(-1,3); u=uv('rope',np.repeat((t[:,None]+.5),9,1),np.tile(an/(2*np.pi)*.5,(5,1))); f=quads(5,9); m.add(v,out(v,f,c),u.reshape(-1,2))
def column(m,x,z,r,h,k=None,y0=-.35,lean=(0,0),fine=True):
    m=getattr(m,'st',m); a0=rg.random()*6; c=np.array([x,0.,z]); L=np.array([lean[0],0,lean[1]]); jit=rg.uniform(-.20,.20,6); rad=r*rg.uniform(.86,1.14,6); y=y0; off=np.zeros(3); i0=rg.integers(6); H=h-y0
    while y<h-.05:
        d=rg.uniform(.50,1.15); top=y+d>h-.28; y1=h if top else y+d; an=a0+(np.arange(6)+jit+rg.normal(0,.05,6))*np.pi/3; R=rad*rg.uniform(.93,1.05,6); P=np.stack([np.cos(an)*R,0*an,np.sin(an)*R],-1); b=.10*rg.uniform(.6,1.5,6) if fine else np.zeros(6); O=[]
        for i in range(6):
            p,q=P[i],P[(i+1)%6]; O+= [p+(q-p)*b[i],q+(p-q)*b[(i+1)%6]]
        O=np.array(O) if fine else P; n=len(O); tl=rg.normal(0,.10 if not top else .22,2); ty=y1+O[:,0]*tl[0]+O[:,2]*tl[1]
        if top and rg.random()<.6: g=rg.random()*6.28; e=np.clip((O[:,0]*np.cos(g)+O[:,2]*np.sin(g))/r-.25,0,1); ty=ty-e*rg.uniform(.25,.75)*r*1.3   # a corner has broken away
        ch=.045+.03*rg.random(); lv=[(y+0*ty,.97),(y*.5+ty*.5,1.03),(ty-ch,.99),(ty,.90)] if fine else [(y+0*ty,1.),(ty-ch,1.),(ty,.90)]; V=np.array([c+off+O*sc+U3*yy[:,None]+L*(yy[:,None]-y0) for yy,sc in lv]); w=noise(V.reshape(-1,3)+[0,i0,0],3.1,8).reshape(V.shape[:2]); V[1:]+=nrm(V[1:]-c-off-U3*V[1:,:,1:2])*(w[1:]*.16*r)[...,None]; col_=rg.integers(6); cc=c+off+U3*((y+y1)/2)
        for i in range(n):
            j=(i+1)%n; q=V[:,[i,j]].reshape(-1,3); f=quads(len(lv),2); fa=(col_*6+((i//2 if fine else i)+np.array([.04,.96]) if (not fine or i%2==0) else i//2+np.array([.90,1.10])))/36; m.add(q,out(q,f,cc),uv('col',np.clip(np.tile(fa,len(lv)),0,1),np.clip(np.repeat(np.array([(h-yy.mean()+.04)/max(H,3.) for yy,_ in lv]),2),0,1)))
        q=np.r_[V[-1],[V[-1].mean(0)+U3*rg.uniform(-.02,.03)]]; j=np.arange(n); f=np.c_[j,(j+1)%n,0*j+n]; o=rg.random(2)*.3+.35; m.add(q,out(q,f,cc-U3),uv('top',np.r_[O[:,0]/r,0]*.3+o[0],np.r_[O[:,2]/r,0]*.3+o[1])); y=y1-.03; off=off+np.r_[rg.normal(0,.035),0,rg.normal(0,.035)]; i0+=1
def rock(m,x,z,r,y=0.):
    m=getattr(m,'st',m); v=nrm(np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,1,1],[1,1,-1],[-1,1,1],[-1,1,-1],[1,-1,1],[1,-1,-1],[-1,-1,1],[-1,-1,-1]],float)); from scipy.spatial import ConvexHull; v=v*rg.uniform(.7,1.15,(14,1))*[1,.62,1]*r; f=ConvexHull(v).simplices; vv=v[f].reshape(-1,3); ff=np.arange(len(vv)).reshape(-1,3); c=np.array([x,y+r*.25,z]); o=rg.random(2)*.4+.3; g=out(vv+c,ff,c); U_=uv('stone',(vv[:,0]+vv[:,1]*.5)*.5+o[0],(vv[:,2]+vv[:,1]*.5)*.5+o[1])
    for t in g: m.add((vv+c)[t],[[0,1,2]],U_[t])
def lathe(m,c,pr,seg,uvf,kind=0,sx=1.,sz=1.):
    pr=np.array(pr,float); c=np.array(c,float); an=np.linspace(0,2*np.pi,seg+1); k=len(pr); v=c+np.stack([pr[:,:1]*np.cos(an)[None]*sx,np.repeat(pr[:,1:2],seg+1,1),pr[:,:1]*np.sin(an)[None]*sz],-1); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; u=uvf(np.tile(an/(2*np.pi),(k,1)),np.repeat((t/t[-1])[:,None],seg+1,1)); v=v.reshape(-1,3); f=quads(k,seg+1); p=v[f]; ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1); f=f[ar>1e-9]
    p=v[f]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); i=f[:,0]//(seg+1); dp=np.diff(pr,axis=0); j=np.minimum(np.minimum(f.min(1)//(seg+1),k-2),k-2); m_=p.mean(1)-c; ra=nrm(np.c_[m_[:,0],0*m_[:,0],m_[:,2]]); w=ra*dp[j][:,1:2]*-1+U3*dp[j][:,:1]; w=np.where((pr[0,1]>pr[-1,1]),1,-1)*w; bad=(n*w).sum(1)<0; f=f.copy(); f[bad]=f[bad][:,::-1]; m.add(v,f,u.reshape(-1,2),kind)
G=lambda n:(lambda a,b:uv(n,a,b))
def amber(m,p,h,r,cap=True):
    p=np.array(p,float); h=h*1.45; r=r*1.25; t=np.linspace(0,1,8); lathe(m,p-U3*h,np.c_[r*np.array([.10,.72,.98,1.,.98,.95,.86,.50]),t*h*.90],8,G('amber'),1); lathe(m,p-U3*h*.16,[(r*.72,0),(r*.80,h*.05),(r*.45,h*.13),(r*.12,h*.18)],8,G('gold')); rope(m,[p-U3*h*.02,p+U3*h*.35],.012,4,2)
def roof(m,c,r1,r0,y1,y0,rect,rot=0.,seg=56,rows=10,sag=.10,scal=.05,fringe=.22,ribs=None):
    """felt cone seen from above as a disc; r1 inner, r0 eave"""
    ribs=ribs or (24 if r0>3 else 16); seg=ribs*4; c=np.array(c,float); hole=dict(A=.36,B=.30,C=.12)[rect]; s=np.linspace(0,1,rows); an=np.linspace(0,2*np.pi,seg+1); H=y1-y0; rs=np.random.default_rng(int(r0*100)); dep=np.r_[rs.uniform(.6,1.35,ribs)]*.034*r0**.7
    def surf(a,s):
        a,s=np.broadcast_arrays(np.asarray(a,float),np.asarray(s,float)); t=np.mod(a,2*np.pi)/(2*np.pi)*ribs; b=np.abs(np.sin(np.pi*t)); dd=dep[np.floor(t).astype(int)%ribs]; r_=r1+(r0-r1)*s; y=y1-H*(.42*s+.58*s**2.1)-b*dd*(np.sin(np.pi*np.clip(s,0,1)**.8)*.9+.75*s**3)+.03*np.sin(a*2+rot)*s; return np.stack([r_*np.cos(a),y,r_*np.sin(a)],-1)+c*[1,1,1]
    v=surf(an[None],s[:,None]); q=hole+(.985-hole)*s; x,yy,w,h=RECT[rect]; u=np.stack([(x+w/2*(1+q[:,None]*np.cos(an+rot)))/S,(yy+h/2*(1+q[:,None]*np.sin(an+rot)))/S],-1); v=v.reshape(-1,3); f=quads(rows,seg+1); m.add(v,out(v,f,np.array(c)+U3*(y0-3*H)),u.reshape(-1,2),2)
    e=v[-(seg+1):]; n_=nrm((e-c)*[1,0,1]); I=np.r_[e-U3*.10-n_*.10,(np.array(c)+U3*(y0+.35*H))+(e-c)*[1,0,1]*.45]; m.add(I,out(I,quads(2,seg+1),np.array(c)+U3*(y1+5)),uv('wall',np.tile(np.linspace(0,1,seg+1),2),np.repeat([.9,.1],seg+1))); E=np.r_[e+n_*.02-U3*.0,e-U3*.10-n_*.10]; m.add(E,quads(2,seg+1),np.r_[u[-1]*1.,u[-1]*1.])
    # wool fringe: locks two deep, cream strip of the ox's own wool
    N=int(2*np.pi*r0/.118); x0,y_,w,h=RECT['ox']; T=np.array([0,.2,.42,.64,.84,1.]); HW=np.array([.40,.58,.62,.52,.32,.0])   # curled fleece: soft waved tufts in three rows that end round, tips rolled outwards
    for lay in (0,1,2):
        a=(np.arange(N)+rg.random(N)*.6+.33*lay)/N*2*np.pi; d=np.stack([np.cos(a),0*a,np.sin(a)],-1); tn=np.stack([-np.sin(a),0*a,np.cos(a)],-1); i=(a/(2*np.pi)*seg)%seg; j=i.astype(int); fr=(i-j)[:,None]; base=e[j]*(1-fr)+e[(j+1)]*fr+U3*(.02+.055*lay)+d*(.015+.030*lay); L=fringe*1.25*rg.uniform(.85,1.2,N)*(1.40-.26*lay); wd=.122*rg.uniform(.85,1.3,N); ph=1.6*np.sin(a*9+lay)+rg.normal(0,.5,N)+lay*2.1; P=[]
        for t,q_ in zip(T,HW):
            ce=base+d*((.075*np.sin(t*2.6)+.030*np.sin(t*7+ph))*fringe/.22)[:,None]-U3*(L*(t-.12*t**3))[:,None]+tn*(.042*np.sin(t*6.3+ph)*t**.6)[:,None]
            P+= [ce-tn*(wd*q_)[:,None],ce+tn*(wd*q_)[:,None]] if q_ else [ce]
        P=np.stack(P,1); k=P.shape[1]; F_=[]
        for q in range(len(T)-2): F_+=[[2*q,2*q+1,2*q+3],[2*q,2*q+3,2*q+2]]
        F_=np.array(F_+[[k-3,k-2,k-1]]); f=(np.arange(N)[:,None,None]*k+F_[None]).reshape(-1,3); co=rg.integers(0,4,N); uu=[]
        for t,q_ in zip(T,HW):
            for sx in ((-1,1) if q_ else (0,)): uu.append(np.stack([(co+.5+sx*.42*min(1,q_/.5))/16*.25,np.full(N,.25+.73*(.10+.86*t))],-1))
        uu=np.stack(uu,1); uu=np.stack([(x0+uu[...,0]*w)/S,(y_+uu[...,1]*h)/S],-1); vv=P.reshape(-1,3); m.add(vv,out(vv,f,np.repeat(base-d*.6,len(F_),0)),uu.reshape(-1,2),3)
    return surf
def pelt(m,sf,a0,wa,s0,s1,n=150):
    """a fleece thrown over the felt: curled tufts lying down the slope, ragged outline"""
    A=np.linspace(-1,1,9); T_=np.linspace(0,1,8); aa,tt=np.meshgrid(A,T_,indexing='ij'); eg=(1-.35*np.abs(tt-.45)-.14*np.sin(tt*11+a0))*.93; vv=sf(a0+aa*eg*wa,s0+(s1-s0)*tt+.03*np.sin(aa*9+a0)*(1-np.abs(2*tt-1))*0+.035*np.sin(aa*7+a0)*np.where(tt<.1,1,0))+U3*(.035*np.minimum(1,4*(1-np.abs(aa))+.3))[...,None]; c_=sf(np.array([a0]),np.array([.5]))[0]; m.add(vv.reshape(-1,3),out(vv.reshape(-1,3),quads(9,8),c_*[.2,0,.2]+U3*(c_[1]-6)),uv('door',(aa*.5+.5).ravel(),tt.ravel()),2)
    x0,y_,w,h=RECT['ox']; T=np.array([0,.25,.5,.75,1.]); HW=np.array([.42,.60,.58,.42,.0]); u=rg.uniform(-1,1,n); t=rg.random(n); ed=1-.35*np.abs(t-.45)-.14*np.sin(t*11+a0); u=u*ed; a=a0+u*wa; o=np.argsort(-t); a,t=a[o],t[o]; ss=s0+(s1-s0)*t; r_=np.linalg.norm((sf(a,ss)-sf(a+3.1416,ss))[:,[0,2]],axis=1)/2; n=n; L=.27; P=[]; ph=np.sin(a*9+ss*20)*2; slope=np.linalg.norm(sf(a0,s1)-sf(a0,s0)); N_=[]
    for q,hw in zip(T,HW):
        s_=np.minimum(ss+q*L/slope*(s1-s0),1.); b=.5*np.sin(q*5.5+ph)*.10*q**.5/r_; w_=.046/r_; lift=.042+.035*np.sin(np.pi*min(1,q*1.1))-.015*q
        for sg in ((-1,1) if hw else (0,)): P.append(sf(a+b+sg*w_*hw*1.6,s_)+U3*np.maximum(lift,.03)[...,None] if np.ndim(lift) else sf(a+b+sg*w_*hw*1.6,s_)+U3*lift)
    P=np.stack(P,1); k=P.shape[1]; F_=[]
    for q in range(len(T)-2): F_+=[[2*q,2*q+1,2*q+3],[2*q,2*q+3,2*q+2]]
    F_=np.array(F_+[[k-3,k-2,k-1]]); f=(np.arange(n)[:,None,None]*k+F_[None]).reshape(-1,3); co=rg.integers(0,6,n); uu=[]
    for q,hw in zip(T,HW):
        for sg in ((-1,1) if hw else (0,)): uu.append(np.stack([(co+.5+sg*.42*min(1,hw/.5))/16*.25,np.full(n,.25+.73*(.10+.86*q))],-1))
    uu=np.stack(uu,1); uu=np.stack([(x0+uu[...,0]*w)/S,(y_+uu[...,1]*h)/S],-1); vv=P.reshape(-1,3); cc=sf(np.array([a0]),np.array([.5]))[0]; m.add(vv,out(vv,f,cc*[.2,0,.2]+U3*(cc[1]-6)),uu.reshape(-1,2),3)
def guy(m,sf,a0,a1,end=None,r=.035,s0=.05):
    """rope lying across the felt at a slant"""
    t=np.linspace(0,1,9); P=list(sf(a0+(a1-a0)*t,s0+(1.0-s0)*t)+U3*.05); P+=[np.array(end,float)] if end is not None else []; rope(m,P,r,5,18)
def dome(m,c,r,am=False,spike=1.):
    a=np.linspace(0,np.pi/2,8); c=np.array(c,float); lathe(m,c,[(r*1.10,-.03),(r*1.16,.0),(r*1.16,r*.10),(r*1.02,r*.16),(r*.98,r*.17)],28,G('gold')); lathe(m,c+U3*r*.16,np.c_[r*np.cos(a)**.9+.001,r*(.94 if am else .72)*np.sin(a)],36,(lambda u,v:uv('dome',u,.98-.96*v)) if am else G('gold'),1 if am else 0); y=r*.16+r*(.94 if am else .72); k=spike
    lathe(m,c+U3*(y-.03*k),np.array([(.16,0),(.17,.04),(.07,.09),(.05,.16),(.13,.24),(.14,.30),(.06,.38),(.045,.44),(.09,.50),(.075,.58),(.03,.78),(.001,1.02)])*k,10,G('gold'))
def pennant(m,p,L,h,ph=0.,rot=0.):
    n=14; t=np.linspace(0,1,n); d=np.array([np.cos(rot),0,np.sin(rot)]); sd=np.array([-np.sin(rot),0,np.cos(rot)])
    for q,(l,dy,k) in enumerate(((1,0,1.),(.74,-.30*h,.7))):
        c=np.array(p)+d*(t*L*l)[:,None]+sd*(.13*L*np.sin(t*8+ph+q)*t)[:,None]*.6+U3*(dy-.10*L*t**2+.05*L*np.sin(t*9+ph*2+q)*t)[:,None]; hw=h*k*(.5-.38*t)*np.where(t>.98,.2,1); v=np.stack([c+U3*hw[:,None],c+sd*(.03*np.sin(t*14+ph))[:,None],c-U3*hw[:,None]],1).reshape(-1,3); m.add(v,quads(n,3),uv('pennant',np.repeat(t[:,None],3,1),np.tile([0,.5,1],(n,1))).reshape(-1,2),3)
def pole(m,x,z,y0,y1,r=.085,flag=1.1,am=True,ph=0.,rot=.3):
    b=np.array([x*1.02,y0,z*1.02]); t=np.array([x,y1,z]); log(m,b,t,r,8,r*.72,n=3); d=nrm(t-b); [lash(m,b+(t-b)*q,d,r*.95,.18) for q in (.30,.62,.80,.95)]; lathe(m,t,np.array([(.10,0),(.13,.03),(.10,.09)]),10,G('gold')); lathe(m,t+U3*.08,np.c_[.105*np.sin(np.linspace(.35,2.8,7)),np.linspace(0,.24,7)],10,G('amber'),1); lathe(m,t+U3*.32,np.array([(.10,0),(.09,.05),(.05,.10),(.06,.15),(.03,.32),(.001,.48)]),10,G('gold'))
    if flag: pennant(m,t-U3*.12,flag*1.55,.42,ph,rot)
def ring(R,n,a0=0.,gap=0.):
    a=np.linspace(gap,2*np.pi-gap,n,endpoint=gap>0)+np.pi/2+a0; return a,np.cos(a)*R,np.sin(a)*R
def drum(m,r0,r1,y0,y1,rect='wall',seg=48,rep=4,gap=0.):
    a=np.linspace(gap,2*np.pi-gap,seg+1)+np.pi/2; q=np.linspace(0,rep,seg+1); q=np.abs((q%2)-1); v=np.r_[np.c_[np.cos(a)*r0,0*a+y0,np.sin(a)*r0],np.c_[np.cos(a)*r1,0*a+y1,np.sin(a)*r1]]; m.add(v,out(v,quads(2,seg+1),np.array([0,(y0+y1)/2,0])),uv(rect,np.tile(q,2),np.repeat([1.,0.],seg+1)))
def columns(m,R,n,h,r,gap,hv=.35,row2=None,front=1.,free=()):
    a,x,z=ring(R,n,0,gap)
    for i in range(n): f=.5+.5*np.sin(a[i]); column(m,x[i]+rg.normal(0,.05),z[i]+rg.normal(0,.05),r*rg.uniform(.85,1.15),h*(1-(1-front)*st(.4,1.,np.sin(a[i])))+rg.normal(0,hv*.5),fine=False)
    if row2:
        a,x,z=ring(row2[0],row2[1],.07,gap*row2[3])
        for i in range(len(a)):
            if any(abs((np.arctan2(x[i],z[i])-q+np.pi)%(2*np.pi)-np.pi)<w for q,w in free): continue
            column(m,x[i]+rg.normal(0,.10),z[i]+rg.normal(0,.10),r*rg.uniform(.75,1.05),max(.25,row2[2]*rg.uniform(.45,1.25)))
def gate(m,w,h,z,z1,lamps=True):
    """firelit doorway: glowing boards set back, side boards, posts, floor"""
    b=np.array([[-w/2,0,z1],[w/2,0,z1],[w/2,h,z1],[-w/2,h,z1]],float); m.add(b,[[0,1,2],[0,2,3]],uv('glow',np.array([0,1,1,0.]),np.array([1,1,0,0.])),1)
    for s in (-1,1): v=np.array([[s*w/2,0,z1],[s*w/2,0,z],[s*w/2,h,z],[s*w/2,h,z1]],float); m.add(v,out(v,np.array([[0,1,2],[0,2,3]]),np.array([s*9.,1,z])),uv('glow',np.array([.0,.45,.45,.0]),np.array([.9,.9,.1,.1])),1)
    v=np.array([[-w/2,h,z1],[w/2,h,z1],[w/2,h,z],[-w/2,h,z]],float); m.add(v,out(v,np.array([[0,1,2],[0,2,3]]),np.array([0,99.,z])),uv('plank',np.array([0,1,1,0.]),np.array([.5,.5,0,0])))
    n=9; zz=np.linspace(z1,z+1.5,n)
    for i in range(n-1): x=w/2*rg.uniform(.94,1.08); v=np.array([[-x,.21,zz[i]+.02],[x,.21,zz[i]+.02],[x,.21,zz[i+1]-.02],[-x,.21,zz[i+1]-.02],[-x,-.1,zz[i+1]-.02],[x,-.1,zz[i+1]-.02]]); v[:,1]+=.05*(n-i)/n; k=rg.integers(4); m.add(v,out(v,np.array([[0,1,2],[0,2,3],[3,2,5],[3,5,4]]),np.array([0,-1.,zz[i]-1])),uv('plank',(k+np.array([.05,.05,.95,.95,1,1]))/4,np.array([0,.9,.9,0,0,.9])))
def ground(m,R):
    k=6; seg=40; r=np.linspace(0,1,k); an=np.linspace(0,2*np.pi,seg+1); wob=1+.05*np.sin(an*3+1)+.04*np.sin(an*7); y=np.interp(r,[0,.93,1],[.18,.17,-.14]); q=r[:,None]*R*wob[None]; v=np.stack([q*np.cos(an),np.repeat(y[:,None],seg+1,1),q*np.sin(an)],-1).reshape(-1,3); f=quads(k,seg+1); u=uv('ground',.5+.49*(v[:,0]/7),.5+.49*(v[:,2]/7)); m.add(v,out(v,f,np.array([0,-50.,0])),u,2)
def crags(m,R,n,h0,h1,r,gap):
    """broken outer ring in clusters: carries the outline, low towards the front"""
    a=np.linspace(gap,2*np.pi-gap,n)
    for i,t in enumerate(a):
        c=.5+.5*np.sin(t*5.3+1.1)*np.cos(t*2.1); b=st(.15,1.,(1-np.cos(t))/2)
        if c<.22: continue
        h=(h0+(h1-h0)*b)*(.55+.55*c)*rg.uniform(.85,1.12); q=R+rg.normal(0,.10); column(m,np.sin(t)*q,np.cos(t)*q,r*rg.uniform(.85,1.2),max(.5,h))
def grass(m,n,R0,R1,keep=None):
    a=rg.random(n)*2*np.pi; r=np.sqrt(rg.uniform(R0**2,R1**2,n)); x,z=np.cos(a)*r,np.sin(a)*r; ok=~((np.abs(x)<1.3)&(z>0)); 
    for X,Z in zip(x[ok],z[ok]):
        c=np.array([X,.15,Z]); B=5; V=[];F_=[];Q=[]
        for b in range(B): t=rg.random()*6.28; d=np.array([np.cos(t),0,np.sin(t)]); s=np.array([-d[2],0,d[0]]); h=rg.uniform(.16,.38); w=.030; o=c+d*rg.uniform(0,.10); i=len(V); V+= [o-s*w,o+s*w,o+d*h*.25+U3*h*.6-s*w*.7,o+d*h*.25+U3*h*.6+s*w*.7,o+d*h*.62+U3*h]; F_+=[[i,i+1,i+3],[i,i+3,i+2],[i+2,i+3,i+4]]; k=rg.integers(8); Q+=[(k+.1)/8,1,(k+.9)/8,1,(k+.2)/8,.45,(k+.8)/8,.45,(k+.5)/8,.02]
        q=np.array(Q).reshape(-1,2); m.add(V,F_,uv('grass',q[:,0],q[:,1]),3)
def bannerm(m,c,w,h,rot=0.,tilt=.0):
    n,k=7,7; x=np.linspace(-.5,.5,n); y=np.linspace(0,1,k); X,Y=np.meshgrid(x,y); d=np.array([np.cos(rot),0,-np.sin(rot)]); o=np.array([np.sin(rot),0,np.cos(rot)]); v=np.array(c)+d*(X*w)[...,None]-U3*(Y*h)[...,None]+o*(.05*np.sin(X*9+rot*5)*Y+tilt*Y)[...,None]; m.add(v.reshape(-1,3),quads(k,n),uv('banner',X+.5,Y).reshape(-1,2),3); a,b=np.array(c)-d*w*.58,np.array(c)+d*w*.58; log(m,a,b,.045,6)
    for t in np.linspace(-.45,.45,7): p=np.array(c)+d*t*w-U3*h+o*tilt; lathe(m,p-U3*.17,[(.02,0),(.032,.07),(.018,.15),(.012,.18)],5,G('pennant'),3)
def platform(m,R,y,n,gap=0.,r=.075,posts=True,rail=True):
    a=np.linspace(0,2*np.pi,49); v=np.r_[np.c_[np.cos(a)*(R-1.5),0*a+y+.05,np.sin(a)*(R-1.5)],np.c_[np.cos(a)*R,0*a+y+.05,np.sin(a)*R],np.c_[np.cos(a)*R,0*a+y-.10,np.sin(a)*R]]; q=np.abs((np.linspace(0,14,49)%2)-1); f=quads(3,49); m.add(v,out(v,f,np.array([0,y-1.,0])),uv('plank',np.tile(q,3),np.repeat([.0,.6,.68],49)))
    a,x,z=ring(R-.02,n)
    for i in range(n):
        p=np.array([x[i],y-.25,z[i]]); e=p+U3*(1.02+.12*rg.random()); log(m,p,e,r,6); lash(m,p+U3*.78,U3,r,.13)
        j=(i+1)%n
        for hh in (.42,.80): A=np.array([x[i],y-.25+hh+rg.normal(0,.03),z[i]]); B=np.array([x[j],y-.25+hh+rg.normal(0,.03),z[j]]); d=nrm(B-A); log(m,A-d*.12,B+d*.12,r*.72,6)
    a=np.linspace(0,2*np.pi,n*2+1); [log(m,(np.cos(a[i])*(R+.02),y-.12,np.sin(a[i])*(R+.02)),(np.cos(a[i+1])*(R+.02),y-.12,np.sin(a[i+1])*(R+.02)),.085,6) for i in range(2*n)]
def posts(m,R0,R1,y0,y1,n,r=.09,gap=0.): 
    a,x,z=ring(1.,n,0,gap); [log(m,(x[i]*R0,y0,z[i]*R0),(x[i]*R1,y1,z[i]*R1),r*rg.uniform(.85,1.15),6) for i in range(n)]
OXL=None
def guard(m,a,R,y,pose=0,k=.92,turn=0.):
    if not hasattr(m,'wa'): m.wa=[]
    t=a+turn; c,z=np.cos(t)*k,np.sin(t)*k; m.wa.append((pose,np.array([[c,0,z,np.sin(a)*R],[0,k,0,y],[-z,0,c,np.cos(a)*R]],float)))
def ox(m,p,rot,k=1.,flip=False):
    """a resting ox (lying pose from ruhe.py)"""
    global OXL
    if OXL is None: OXL=pickle.load(open('/root/w/bau/ruhe.pkl','rb'))
    if not hasattr(m,'ox'): m.ox=[]
    c,z=np.cos(rot)*k,np.sin(rot)*k; m.ox.append(np.array([[c,0,z,p[0]],[0,k,0,p[1]],[-z,0,c,p[2]]],float))
def horn(m,s,p,k=1.):
    """gate horn: bronze socket low on the post, sweeps out and up, tip turns in"""
    C=curve(np.array([(0,0,0),(.42,.18,.10),(.80,.72,.16),(.86,1.45,.10),(.62,2.10,.0),(.30,2.52,-.06)])*k*[s,1,1]+p,22); t=np.linspace(0,1,22); r=np.interp(t,[0,.2,.5,.8,.95,1],[.36,.35,.27,.14,.05,.004])*k; d=nrm(np.gradient(C,axis=0)); a=nrm(np.cross(d,[0,0,1.])); b=np.cross(d,a); an=np.linspace(0,2*np.pi,15); v=(C[:,None]+(a[:,None]*np.cos(an)[None,:,None]+b[:,None]*np.sin(an)[None,:,None])*r[:,None,None]).reshape(-1,3); f=quads(22,15); m.add(v,out(v,f,np.r_[np.repeat(C[:-1],14,0),np.repeat(C[:-1],14,0)]),uv('horn',np.tile(an/(2*np.pi),(22,1)),np.repeat(t[:,None],15,1)).reshape(-1,2))
    w=np.interp(np.linspace(0,1,9),[0,.08,.2,.8,.92,1],[1.05,1.22,1.12,1.12,1.22,1.02]); q=np.linspace(0,.19,9); i=(q*21); j=i.astype(int); fr=(i-j)[:,None]; c=C[j]*(1-fr)+C[j+1]*fr; v=(c[:,None]+(a[j][:,None]*np.cos(an)[None,:,None]+b[j][:,None]*np.sin(an)[None,:,None])*(np.interp(q,t,r)*w)[:,None,None]).reshape(-1,3); f=quads(9,15); m.add(v,out(v,f,np.r_[np.repeat(c[:-1],14,0),np.repeat(c[:-1],14,0)]),uv('bronze',np.tile(an/(2*np.pi),(9,1)),np.repeat(np.linspace(0,.5,9)[:,None],15,1)).reshape(-1,2))
def stage1():
    m=M(); m.st=M(); ground(m,5.0); columns(m,2.75,24,1.55,.33,.42,.35,(3.35,26,.75,1.15)); drum(m,2.45,2.45,0,2.4,rep=4,gap=.26); posts(m,2.62,2.5,0,2.4,14,.09,.34); gate(m,1.15,1.95,2.75,1.7)
    for s in (-1,1): log(m,(s*.72,-.1,2.95),(s*.62,2.25,2.80),.12,8); lash(m,(s*.63,1.95,2.82),U3,.12); amber(m,(s*1.05,2.12,3.05),.62,.135)
    log(m,(-.95,2.12,2.86),(.95,2.12,2.86),.11,8); sf=roof(m,(0,0,0),.42,3.25,4.75,2.40,'B',.6); dome(m,(0,4.70,0),.52,False,1.05); pelt(m,sf,4.0,.34,.42,.93,120); guy(m,sf,-.55,-1.12,(-4.0,1.0,1.9)); guy(m,sf,2.2,2.95,(-3.9,.9,.7))
    for a in (.55,1.25,2.6,3.6,4.6,5.75): x,z=np.sin(a),np.cos(a); column(m,x*4.45,z*4.45,.27,.75); rope(m,[(x*3.1,2.42,z*3.1),(x*3.8,1.35,z*3.8),(x*4.42,.62,z*4.42)],.05,6,9); lash(m,(x*4.45,.52,z*4.45),U3,.30,.12)
    for a in (2.1,3.14,4.15): amber(m,(np.sin(a)*3.0,2.15,np.cos(a)*3.0),.6,.13)
    ox(m,np.array([2.55,.13,4.45]),-.55,1.0); [rock(m,*q) for q in ((-1.9,4.4,.28),(-2.5,4.1,.17),(-4.4,1.4,.24),(4.6,-.8,.26),(1.0,4.9,.15))]; grass(m,70,3.7,4.75); return m
def stage2():
    m=M(); m.st=M(); ground(m,6.0); columns(m,3.65,32,1.9,.36,.34,.45,(4.40,34,1.05,1.2),free=((.50,.27),(-.50,.27))); drum(m,3.35,3.35,0,2.75,rep=4,gap=.24); posts(m,3.75,3.55,-.1,2.75,20,.11,.27); gate(m,1.5,2.35,3.85,2.3)
    for s in (-1,1): log(m,(s*.95,-.1,4.15),(s*.86,3.0,3.95),.15,8,n=2); lash(m,(s*.87,2.55,3.98),U3,.15,.2); amber(m,(s*1.05,2.62,4.38),.85,.18); bannerm(m,(s*2.02,2.66,4.12),1.45,2.05,s*.46,.30); log(m,(s*3.25,-.1,3.75),(s*2.95,2.75,3.35),.13,7); rope(m,[(s*3.0,2.6,3.4),(s*3.6,1.4,4.1),(s*4.05,.45,4.45)],.055,6,9); column(m,s*4.1,4.5,.30,.66)
    crags(m,5.05,40,1.5,4.0,.36,.95); platform(m,4.55,2.85,22); drum(m,2.95,2.95,2.85,5.05,rep=4); posts(m,3.02,3.02,2.85,5.1,16,.09)
    sf=roof(m,(0,0,0),1.75,3.72,6.62,4.98,'A',.35,fringe=.26); pelt(m,sf,-1.05,.24,.35,.95,120); pelt(m,sf,-2.5,.28,.2,.9,130); guy(m,sf,-.25,-.95,(-3.9,3.7,2.3)); guy(m,sf,2.7,3.5); drum(m,1.75,1.7,6.2,6.95,rep=2,seg=28)
    s2=roof(m,(0,0,0),.40,2.30,8.25,6.80,'C',1.7,fringe=.22); guy(m,s2,.9,1.9); pelt(m,s2,-1.4,.45,.35,.95,90); dome(m,(0,8.20,0),.56,False,1.2); pennant(m,(0,9.45,0),2.4,.55,2.,.35)
    for i,(a,h) in enumerate(((.95,7.5),(-.95,7.6),(2.4,8.5),(-2.35,8.3))): pole(m,np.sin(a)*4.6,np.cos(a)*4.6,-.1,h,.09,1.35,ph=i*1.7,rot=.25+.2*(i%2))
    for a in (0.0,.66,-.66,1.55,-1.55,2.5,3.6): amber(m,(np.sin(a)*3.68,4.92,np.cos(a)*3.68),.80,.165)
    for a in (1.15,1.7,-1.15,-1.7,2.5,-2.5): amber(m,(np.sin(a)*4.70,2.72,np.cos(a)*4.70),.85,.18)
    for q,(a,p,t) in enumerate(((.33,0,.1),(-.36,1,-.15))): guard(m,a,4.12,2.92,p,turn=t)
    ox(m,np.array([2.75,.13,5.15]),-.45,1.1); [rock(m,*q) for q in ((-2.2,5.2,.32),(-2.9,4.95,.2),(-5.2,1.2,.28),(5.3,-1.,.3),(1.2,5.8,.17),(-1.5,5.6,.16))]; grass(m,85,4.8,5.8); return m
def stage3():
    m=M(); m.st=M(); ground(m,7.0); columns(m,4.75,40,2.7,.42,.36,.7,(5.55,42,1.5,1.15),free=((1.0,.24),(-1.0,.24))); drum(m,4.4,4.4,0,3.45,rep=6,gap=.24); posts(m,4.85,4.6,-.1,3.4,26,.12,.30); gate(m,1.95,2.75,5.15,3.2)
    for s in (-1,1):
        log(m,(s*1.62,-.15,5.55),(s*1.55,3.1,5.40),.30,10,.27,n=3); log(m,(s*1.12,-.1,5.35),(s*1.12,2.95,5.30),.13,7); [lash(m,(s*1.6,q,5.5-.03*q),U3,.30,.2) for q in (.75,2.55)]; horn(m,s,np.array([s*1.50,2.45,5.72]),1.14); log(m,(s*1.15,2.75,5.45),(s*1.45,5.35,4.85),.12,7,n=2); amber(m,(s*1.28,5.15,5.05),.75,.16)
        # side tents on their own basalt
        c=np.array([s*5.05,0,3.35]); a,x,z=ring(1.28,13,0,.55); [column(m,c[0]+x[i],c[2]+z[i],.30,1.55+rg.normal(0,.18)) for i in range(13)]; a,x,z=ring(1.12,7,0,.5); [log(m,(c[0]+x[i],0,c[2]+z[i]),(c[0]+x[i],2.45,c[2]+z[i]),.08,6) for i in range(7)]
        q=M(); drum(q,1.05,1.05,0,2.45,seg=20,rep=2,gap=.32); gate(q,.85,1.75,1.25,.55); [log(q,(t*.52,0,1.35),(t*.50,2.1,1.28),.09,6) for t in (-1,1)]; [amber(q,(t*.72,2.18,1.35),.60,.13) for t in (-1,1)]; v,f,u,k=q.arr(); m.add(v+c,f,u,0); m.k[-1][:]=k
        sq=roof(m,c,.26,1.72,3.80,2.50,'C',2.2+s,fringe=.20,rows=8,ribs=12); dome(m,c+U3*3.76,.34,False,.80); pelt(m,sq,-.75 if s>0 else -2.4,.50,.35,.95,60); guy(m,sq,.3+s,1.0+s,None,.03); rope(m,[(s*6.6,2.5,3.6),(s*6.8,1.4,4.2),(s*6.85,.5,4.7)],.05,6,9); column(m,s*6.75,4.8,.30,.62)
    # brow plate and lintel
    log(m,(-1.95,3.05,5.42),(1.95,3.05,5.42),.17,9,n=3); P=np.array([(-1.12,2.72),(1.12,2.72),(1.12,3.12),(0,3.72),(-1.12,3.12)]); v=np.r_[np.c_[P,np.full(5,5.72)],np.c_[P,np.full(5,5.52)]]; m.add(v[:5],[[0,1,2],[0,2,3],[0,3,4]],uv('lintel',.5+P[:,0]/2.4,(3.72-P[:,1])/1.08))
    for i in range(5): j=(i+1)%5; e=v[[i,j,j+5,i+5]]; m.add(e,out(e,np.array([[0,1,2],[0,2,3]]),np.array([0,3.05,5.6])),uv('gold',np.array([0,1,1,0.]),np.array([0,0,.2,.2])))
    for s in (-1,1): log(m,(s*1.35,3.12,5.6),(0,3.84,5.6),.11,8)
    amber(m,(0,2.70,5.62),.55,.13); platform(m,5.35,3.55,28); crags(m,5.95,46,1.9,5.0,.40,1.28); drum(m,3.75,3.75,3.5,5.95,rep=6); posts(m,3.85,3.85,3.5,6.0,22,.10)
    sf=roof(m,(0,0,0),2.75,4.55,7.35,5.80,'A',1.15,fringe=.30); pelt(m,sf,.12,.17,.30,.95,110); pelt(m,sf,-2.2,.30,.15,.95,170); pelt(m,sf,-1.0,.2,.3,.95,110); guy(m,sf,-.30,-.85,(-4.9,4.6,2.3)); guy(m,sf,1.9,2.5); drum(m,2.75,2.7,6.9,7.65,rep=4,seg=36)
    s2=roof(m,(0,0,0),1.75,3.42,9.05,7.50,'B',2.4,fringe=.26); pelt(m,s2,-1.25,.30,.25,.95,130); pelt(m,s2,-.05,.22,.35,.95,80); guy(m,s2,.35,1.05); guy(m,s2,-1.6,-2.4); drum(m,1.75,1.7,8.6,9.35,rep=2,seg=28)
    s3=roof(m,(0,0,0),.92,2.35,10.55,9.20,'C',.2,fringe=.24); pelt(m,s3,-.75,.40,.3,.95,80); guy(m,s3,-.5,-1.3); dome(m,(0,10.50,0),1.02,True,1.3)
    for i,(a,h,q) in enumerate(((.80,8.3,5.45),(-.80,8.6,5.45),(1.65,9.7,5.4),(-1.65,9.5,5.4),(2.6,11.0,5.2),(-2.6,10.8,5.2))): pole(m,np.sin(a)*q,np.cos(a)*q,-.1,h,.105,1.5,ph=i*1.7,rot=.22+.2*(i%3))
    for a in (.24,-.24,.70,-.70,1.3,-1.3,2.1,-2.1,2.9): amber(m,(np.sin(a)*4.50,5.72,np.cos(a)*4.50),.95,.19)
    for a in (.50,-.50,1.75,-1.75,2.4,-2.4): amber(m,(np.sin(a)*5.55,3.42,np.cos(a)*5.55),.95,.20)
    for a,p,t in ((.13,1,.1),(-.40,0,-.1),(.56,0,.2),(-1.05,1,-.2)): guard(m,a,4.92,3.62,p,turn=t)
    ox(m,np.array([3.05,.13,6.0]),-.62,1.12); ox(m,np.array([-3.05,.13,6.0]),.62,1.12,True); [rock(m,*q) for q in ((-1.6,6.6,.26),(1.5,6.7,.2),(-6.3,1.,.32),(6.3,-1.,.33),(.7,6.85,.14),(5.0,5.2,.26),(-5.0,5.3,.3))]; grass(m,95,5.9,6.8); return m
def ruin():
    m=M(); m.st=M(); ground(m,6.0); a,x,z=ring(4.0,34,0,.34)
    for i in range(34): column(m,x[i]*rg.uniform(.93,1.08),z[i]*rg.uniform(.93,1.08),.38*rg.uniform(.85,1.15),max(.2,1.35+.9*np.sin(a[i]*2.3+1)+rg.normal(0,.35)),lean=rg.normal(0,.05,2))
    for i in range(20): t=rg.random()*6.28; r=rg.uniform(.6,4.6); d=rg.random()*6.28; L=rg.uniform(1.2,3.2); p=np.array([np.cos(t)*r,rg.uniform(.1,.35),np.sin(t)*r]); log(m,p,p+np.array([np.cos(d)*L,rg.uniform(-.05,1.1),np.sin(d)*L]),.10,6)
    q=M(); roof(q,(0,0,0),.9,3.7,1.35,.35,'A',.7,fringe=.24); v,f,u,k=q.arr(); r=np.hypot(v[:,0],v[:,2]); an=np.arctan2(v[:,2],v[:,0]); v[:,1]+=.55*np.sin(an*2+.6)*(r/3.7)+.30*np.sin(an*5+r*1.7)*(r/3.7)+.35*noise(np.c_[v[:,0],0*r,v[:,2]],.5,3)-.35*(r/3.7); v[:,1]=np.maximum(v[:,1],.06+.03*np.sin(an*17)); cut=lambda w:(np.abs(((w-1.35+np.pi)%(2*np.pi))-np.pi)<.42+.15*np.sin(9*r)) ; ok=~cut(an)[f].any(1); f=f[ok]; use=np.unique(f); mp=np.full(len(v),-1); mp[use]=np.arange(len(use)); m.add(v[use]+[-.3,0,-.5],mp[f],u[use],2)
    dome(m,(1.5,.10,3.1),.5,False,.9); pole(m,-2.9,-1.6,-.1,4.1,.09,1.0,ph=1.); pole(m,2.2,-2.6,-.1,2.9,.09,.8,ph=3.)
    for s,p in ((1,(2.4,.25,3.9)),(-1,(-2.0,.25,4.3))): q=M(); horn(q,s,np.zeros(3),.85); v,f,u,k=q.arr(); m.add(np.c_[v[:,1]*s,v[:,2]*.9+.12+.25*np.abs(v[:,0]),v[:,0]]+p,f if s<0 else f,u)
    for i in range(6): t=rg.random()*6.28; r=rg.uniform(2,5.2); amber(m,(np.cos(t)*r,.5,np.sin(t)*r),.45,.13)
    [rock(m,np.cos(t)*r,np.sin(t)*r,s) for t,r,s in zip(rg.random(26)*6.28,rg.uniform(2.,5.4,26),rg.uniform(.14,.42,26))]; grass(m,60,4.9,5.8); return m
def fixwind(v,f): return f
def shade(P,occ,n):
    """soft shadow per point from a voxel copy of the whole building"""
    O_,F_=occ; cell=.09; lo=O_.min(0)-1.; sh=np.ceil((O_.max(0)+1.-lo)/cell).astype(int)+1; g=np.zeros(sh,F); r2=np.random.default_rng(1); t=O_[F_]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; c=np.minimum((ar/(cell*cell*.35)).astype(int)+1,900); i=np.repeat(np.arange(len(F_)),c); w=r2.random((len(i),2)); q=w.sum(1)>1; w[q]=1-w[q]; Q=t[i,0]*(1-w.sum(1))[:,None]+t[i,1]*w[:,:1]+t[i,2]*w[:,1:]; j=((Q-lo)/cell+.5).astype(int); g[j[:,0],j[:,1],j[:,2]]=1
    y0=int((0-lo[1])/cell); g[:,:y0]=1; o=0
    for s,d,w in ((1.4,.20,.75),(4.,.60,1.0),(10.,1.6,1.1)): G=gaussian_filter(g,s); a=map_coordinates(G,((P+n*d-lo)/cell).T,order=1); b=map_coordinates(G,((P-n*d*.3-lo)/cell).T,order=1); o=o+w*np.clip(a-.12*b,0,1)
    return np.clip(1.06-1.05*o,.16,1)
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def whole(m):
    v,f,_,_=m.arr(); occ=(v,f)
    if hasattr(m,'st'): q=m.st.arr(); occ=(np.r_[v,q[0]],np.r_[f,q[1]+len(v)])
    for A in getattr(m,'ox',[]): q=OXL[0]@A[:,:3].T+A[:,3]; occ=(np.r_[occ[0],q],np.r_[occ[1],OXL[1]+len(occ[0])])
    return occ
def finish(m,occ=None):
    v,f,u,k=m.arr(); occ=occ or whole(m)
    p=v[f]; c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ok=np.linalg.norm(c,axis=1)>1e-10; f,c=f[ok],c[ok]; key=np.round(v*2000).astype(np.int64); grp=np.concatenate([np.full(len(x),i) for i,x in enumerate(m.v)]); _,inv=np.unique(np.c_[key,grp],axis=0,return_inverse=True); inv=inv.ravel(); N=np.zeros((inv.max()+1,3)); [np.add.at(N,inv[f[:,i]],c) for i in range(3)]; n=nrm(N[inv]); lk=k==3; 
    if lk.any(): d=nrm(v*[1,0,1]+[0,1e-3,0]); q=(k==3); n[q]=nrm(n[q]*.45+d[q]*.45+U3*.75)
    a=shade(v,occ,n); a=np.where(k==1,1.,np.where(k==3,.68+.32*a,a)); return v,f,u,n,a
def pack(v,f,u,n,a): assert len(v)<65536,len(v); q=float(np.abs(v).max())*1.0001; return dict(g='bronzehorn',fest=q,p=b64(np.round(v/q*32767).astype('<i2')),n=b64(np.round(n*127).astype('i1')),uv=b64(np.round(np.c_[np.clip(u[:,0],0,1),1-np.clip(u[:,1],0,1)]*65535).astype('<u2')),ao=b64(np.round(a*255).astype('u1')),i=b64(f.astype('<u2')))
if __name__=='__main__':
    B={}; T={}; t0=time.time(); full={}; OXL=pickle.load(open('/root/w/bau/ruhe.pkl','rb')); mm=M(); x,y,a_,h=RECT['ox']; mm.add(OXL[0],OXL[1],np.c_[(x+OXL[2][:,0]*a_)/S,(y+OXL[2][:,1]*h)/S],4); r=finish(mm); full['ochse']=r; r=(*r[:4],np.clip(r[4]*1.15,.3,1)); T['BH_Ochse']=pack(*r)
    WA=pickle.load(open('/root/w/bau/wache.pkl','rb')); SO={}
    for i,(v,f,u) in enumerate(WA):
        x,y,a_,h=RECT['wache']; mm=M(); mm.add(v,f,np.c_[(x+u[:,0]*a_)/S,(y+u[:,1]*h)/S],4); r=finish(mm); T[f'BH_Wache{i+1}']=pack(*r[:4],np.clip(r[4]*1.2,.4,1)); full[f'wache{i}']=r
    for nm,fn in (('halle1',stage1),('halle2',stage2),('halle3',stage3),('ruine',ruin)):
        rg=np.random.default_rng(4); m=fn(); occ=whole(m); r=finish(m,occ); q=finish(m.st,occ); sc=dict(halle3=.88).get(nm,1.); I=b64((np.eye(4)[:3]*sc).astype('<f4')); T['BH_'+nm]=pack(*r); T['BH_'+nm+'_stein']=pack(*q); B[nm]={'BH_'+nm:I,'BH_'+nm+'_stein':I}; ox_=[o*sc for o in getattr(m,'ox',[])]; full[nm]=(*r,ox_); SO[nm]={}
        if ox_: B[nm]['BH_Ochse']=b64(np.array(ox_).reshape(-1,12).astype('<f4'))
        for o in ox_: SO[nm]['socket_ox_'+('R' if o[0,3]>0 else 'L')]=np.round(o,4).ravel().tolist()
        for i in range(2):
            w=[A*sc for p,A in getattr(m,'wa',[]) if p==i]
            if w: B[nm][f'BH_Wache{i+1}']=b64(np.array(w).reshape(-1,12).astype('<f4'))
        for i,(p,A) in enumerate(getattr(m,'wa',[])): SO[nm][f'socket_gallery_{i+1:02d}']=np.round(A*sc,4).ravel().tolist()
        v,f=r[:2]; print(nm,'building',len(f),'stone',len(q[1]),'oxen',len(ox_)*len(OXL[1]),'guards',len(getattr(m,'wa',[]))*len(WA[0][1]),'= all',len(f)+len(q[1])+len(ox_)*len(OXL[1])+len(getattr(m,'wa',[]))*len(WA[0][1]),'points',len(v),len(q[0]),'size',np.min(occ[0]*sc,0).round(1),np.max(occ[0]*sc,0).round(1),round(time.time()-t0,1))
    json.dump(dict(teile=T,bauten=B,sockets=SO),open('/root/w/bau/bau_bronzehorn.json','w')); pickle.dump(full,open('/root/w/bau/full.pkl','wb'))
