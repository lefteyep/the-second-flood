"""Varga's coat. fell(n): fine fur over everything (for the full model's look and for baking), straehnen(): slender solid locks for all levels."""
import os,sys,pickle,numpy as np
from varga import *
import varga as VG; from varga import scar
from scipy.spatial import cKDTree
import pelz as RP; RP.K=K
HELL=hexc('#cbb09a'); DUNKEL=hexc('#66544a'); NARBE=hexc('#8a4a3c')
def bald(P): return sst(.28,.5,fbm(P,.045,3,61))      # thin places of an old animal
def tint(P,N):
    import malblatt as MB; c,t=MB.koerper(P,N); return lerp(tint0(P,N),np.clip(c*1.75,.004,.8),(t*.75)[:,None])
def tint0(P,N):
    """coat colour at a place: pale sand grey, darker back and spine"""
    r=443-P[:,2]; up=sst(.15,.8,N@nrm(A(-.55,0,.8))); torso=sst(285,235,r); d=np.clip(.62*up*torso+.42*noise(P,.035,14)+.30*noise(P,.11,15)+.05,0,1); return lerp(HELL,DUNKEL,(d*.75)[:,None])
def locks(R,N,T,L,r,lift,bone,name,col,seed=0,rows=5,clump=0,wave=.05,var=(.66,1.32),root=.26,tip=1.30,bend=.0):
    n=len(R); rg=np.random.default_rng(seed); t=np.linspace(0,1,rows)[None,:,None]; T=nrm(T-N*(T*N).sum(1,keepdims=True)); S=np.cross(N,T); L=L[:,None,None]; lf=np.broadcast_to(lift,(n,))[:,None,None]
    C=R[:,None]+N[:,None]*(-.3+np.minimum(t*5,1)*np.minimum(.75,L*.2))+T[:,None]*L*t+N[:,None]*L*lf*(1.7*t-.9*t*t)+S[:,None]*L*(rg.normal(0,.20,(n,1,1))*t*t+rg.normal(0,wave,(n,1,1))*np.sin(t*5+rg.uniform(0,6,(n,1,1))))-A(0,0,1)*bend*L*t*t
    if clump:
        ci=rg.choice(n,max(2,int(n/clump)),replace=False); dd,j=cKDTree(R[ci]).query(R); k=ci[j]; pull=np.clip(1-dd/(L[:,0,0]*.8+.5),0,1)[:,None,None]*(rg.random((n,1,1))<.88); C=C+(C[k]+(R-R[k])[:,None]*lerp(.6,.10,t)-C)*(pull*.85*np.clip(t*1.2,0,1)**1.3)
    w=r[:,None]*np.interp(t[0,:,0],[0,.2,.45,.75,1],[.65,1.,.92,.55,.04]); Tn=nrm(np.gradient(C,axis=1)); X=nrm(np.cross(N[:,None]+0*Tn,Tn)); Y=np.cross(Tn,X); P=np.stack([C-X*w[...,None],C+Y*(w*.5)[...,None],C+X*w[...,None]],2)
    nn=np.stack([nrm(N[:,None]-X*.55),nrm(N[:,None]+0*X),nrm(N[:,None]+X*.55)],2); f=grid_f(rows,3); f=(f[None]+np.arange(n)[:,None,None]*rows*3).reshape(-1,4); tt=np.tile(np.repeat(t[0,:,0],3),n)
    c=np.repeat(np.broadcast_to(col,(n,3))*rg.uniform(*var,n)[:,None],rows*3,0)*np.interp(tt,[0,.35,.8,1],[root,.72,1.1,tip])[:,None]*np.tile(np.array([.86,1.1,.86]),n*rows)[:,None]
    p=Part(P.reshape(-1,3)*K,f,np.clip(c,0,1),rough=.85,bone=bone,name=name); q=p.v[f]; g=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*nn.reshape(-1,3)[f[:,0]]).sum(1); p.f=np.where((g>0)[:,None],f,f[:,::-1]); p.nn=nn.reshape(-1,3); p.t=tt; p.lock=np.repeat(np.arange(n),rows*3); p.root=np.repeat(R,rows*3,0)*K; return p
_c=None
def cover():
    global _c
    if _c is None: Q=[p.v[::3]/K for p in VG.load(['scarf','wraps','pad','belts']) if p.name not in('tusk',)]+[p.v[::5]/K for p in VG.load(['cape'])]; _c=cKDTree(np.concatenate(Q))
    return _c
_o={}
def other(k):
    if not _o: _o.update(torso=torso_sd(2.,False,6.),armL=arm_sd(True,2.,False,6.),armR=arm_sd(False,2.,False,6.),legL=leg_sd(True,2.,False,6.),legR=leg_sd(False,2.,False,6.))
    return [g for n,g in _o.items() if n!=k]
def seat(P,N,T,L,lift,key):
    """drops locks that grow inside other parts, shortens those that would poke through wraps and scarf"""
    t=cover(); k=np.ones(len(P),bool)
    for h in(1,4): k&=t.query(P+N*h,distance_upper_bound=6)[0]>2.6
    for g in other(key): q=P+N*1.; ins=((q>g.lo+1)&(q<np.array([a[-1] for a in g.ax])-1)).all(1); k&=~(ins&(np.where(ins,g.at(q),9)<0))
    for _ in range(3): d=t.query(P+T*L[:,None]*.85+N*(L*lift*.8)[:,None],distance_upper_bound=6)[0]; L=np.where(d<2.6,L*.55,L)
    return k&(P[:,2]>1.5),L
def grow(p,n,flow,length,width,lift,bone,name,seed,key,rows=5,spread=.16,clump=7,pre=None,**kw):
    rg=np.random.default_rng(seed); P,N=RP.sample(p,n,rg); Q=None if pre is None else pre; L=length(P,N)*rg.uniform(.65,1.2,n); k=L>.5; P,N,L=P[k],N[k],L[k]; T=nrm(nrm(flow(P,N))+rg.normal(0,spread,P.shape)); lf=np.broadcast_to(lift,(len(P),))*rg.uniform(.5,1.5,len(P)); k,L=seat(P,N,T,L,lf,key); P,N,T,L,lf=[a[k] for a in(P,N,T,L,lf)]
    return locks(P,N,T,L,np.broadcast_to(width(P) if callable(width) else width,(len(P),))*rg.uniform(.7,1.25,len(P)),lf,bone,name,tint(P,N),seed,rows,clump,**kw)
def ftorso(P,N): neck=sst(200,120,443-P[:,2])*sst(740,700,790-P[:,0]); d=nrm(np.stack([-.62+0*P[:,0],P[:,1]*.012,-.78+0*P[:,0]],-1)); m=nrm(np.stack([-.95+0*P[:,0],P[:,1]*.02,-.28-.3*sst(6,22,np.abs(P[:,1]))],-1)); return lerp(d,m,neck[:,None])
def ltorso(P,N):
    sx=790-P[:,0]; r=443-P[:,2]; back=sst(.1,.8,N@nrm(A(-.6,0,.75))); nk=sst(745,705,sx)*sst(190,160,r); rib=sst(0,-.5,N@nrm(A(-.6,0,.75))); return (4.2+6.*back+12.*nk-2.6*rib)*(1-.75*bald(P)*(1-nk))*(scar(P)>1)
def fleg(n): h,k,a,b=(J[x+n] for x in('thigh','shin','foot','toes')); f=RP.limb_dir([h+A(0,0,20),k,a,b,b+A(np.cos(np.radians(YAW[n])),np.sin(np.radians(YAW[n])),0)*30]); return lambda P,N:f(P,N)+A(-.12,0,-.18)
def lleg(n):
    h,k,a,b=(J[x+n] for x in('thigh','shin','foot','toes')); f=A(np.cos(np.radians(YAW[n])),np.sin(np.radians(YAW[n])),0)
    def g(P,N): r=443-P[:,2]; back=np.clip(-N@f,0,1); L=np.interp(r,[245,300,340,370,405,425,436,440],[8.,7.6,6.4,6.4,5.6,3.6,2.,0]); L=L+7.*back*(r<345)+3.*back*(r>345)*(r<390); pad=(N[:,2]<-.5)&(r>415); return np.where(pad,0,L)*(1-.6*bald(P)*(r<345))*(scar(P)>1)
    return g
def farm(n): a,e,w=(J[k+n] for k in('arm','fore','hand')); f=RP.limb_dir([a+A(0,0,12),e,w]); return lambda P,N:f(P,N)+A(-.10,0,-.25)
def larm(n):
    a,e,w=(J[k+n] for k in('arm','fore','hand')); u=e-lerp(a,w,.5); u=nrm(u)
    return lambda P,N:(2.6+4.5*np.clip(N@u,0,1)*np.exp(-(np.linalg.norm(P-e,axis=1)/20)**2)+2.*np.clip(N@u,0,1))*(1-.6*bald(P))*(scar(P)>1)
def ftail(P,N): pts=[pc(796,0,246),pc(812,0,256),pc(830,0,290),pc(848,0,334),pc(866,0,372),pc(890,0,430)]; return RP.limb_dir(pts)(P,N)+N*.10
def ltail(P,N): r=443-P[:,2]; return np.interp(r,[245,265,300,370,400],[6,12,20,24,20])
def parts():
    B=VG.load(['body'])
    return dict(torso=[p for p in B if p.name=='body'][0],legL=[p for p in B if p.name=='leg'][0],legR=[p for p in B if p.name=='leg'][1],armL=[p for p in B if p.name=='arm'][0],armR=[p for p in B if p.name=='arm'][1],tail=[p for p in B if p.name=='tail'][0],hands=[p for p in B if p.name=='hand'])
# head: directions and lengths come from Rauk's own head pixels
def hflow(P,N): x,y,z=P.T; px=680-x; r=754-z; s=sst(6,40,np.abs(y))*np.sign(y); o=np.stack([-1.+0*x,s*(.55-.2*sst(205,235,r)),.30*sst(214,196,r)*(px<600)-1.3*sst(205,240,r)*sst(575,600,px)-.5*sst(205,240,r)],-1); return o
def hlen(P,N):
    x,y,z=P.T; p=680-x; r=754-z; ay=np.abs(y); q=np.clip((p-522)/55,0,1.6); zm=lerp(259,243,q); mouth=(np.abs(r-zm)<lerp(15.5,12,np.clip(q,0,1)))&(p<590)&(ay<29)&(p>524); eye=np.hypot((p-556)/1.5,np.hypot(ay-19.5,r-208))<10.5; nose=((p-511)/14.5)**2+(y/16.5)**2+((r-226.5)/14.5)**2<1
    L=np.interp(p,[520,535,555,585,610,645],[2.2,3.0,4.6,8.,13,19]); L=np.where((r<200)&(p<600),np.interp(p,[540,560,585,600],[2.4,3.4,5.5,8.5]),L); L=np.where(r>272,np.interp(p,[540,560,590,620],[4,6,10,16]),L); L=np.where((r>243)&(p<585),2.2,L); L=np.where((r<192)&(ay<26)&(p>588),np.interp(p,[588,605,625,660],[7,17,24,24]),L); return np.where(mouth|eye|nose|(p>682),0,L)
def hcol(P): x,y,z=P.T; p=680-x; r=754-z; ay=np.abs(y); mz=sst(585,540,p)*sst(236,218,r)*.35; brow=sst(212,196,r)*sst(16,7,ay)*.55; mask=np.exp(-((np.hypot((p-558)/1.6,np.hypot(ay-19,r-208))-9)/7)**2)*.9; ch=sst(238,268,r)*sst(585,615,p)*.75; back=sst(196,180,r)*.35; d=np.clip(mz+brow+mask+ch+back+.22*noise(P,.05,7),0,1); return lerp(HELL*1.02,DUNKEL*.85,d[:,None])
def headfur(n,wid,lift,name,seed,rows=5,scale=1.,minl=0.,clump=7):
    h=[p for p in VG.load(['head']) if p.name=='head'][0]; rg=np.random.default_rng(seed); f=h.f; v=h.raw; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); i=rg.choice(len(f),n,p=ar/ar.sum()); u=rg.random((n,2)); u=np.where(u.sum(1)[:,None]>1,1-u,u); mix=lambda W:W[f[i,0]]+(W[f[i,1]]-W[f[i,0]])*u[:,:1]+(W[f[i,2]]-W[f[i,0]])*u[:,1:]; R=mix(v); P=mix(h.v)/K; N=h.normals()[f[i,0]]; L0=hlen(R,N); T=nrm(r2v(R+nrm(hflow(R,N))*.5)-r2v(R)); T=nrm(T+rg.normal(0,.14,T.shape)); L=L0*.80*scale*rg.uniform(.65,1.25,n); k=(L0>max(minl,.5)); top=sst(195,182,754-R[:,2])*sst(585,605,680-R[:,0]); fc=sst(600,575,680-R[:,0]); lf=(lift*(1-.6*fc)+.34*top)*rg.uniform(.5,1.5,n); k2,L=seat(P,N,T,L,lf,'torso'); g=_o['torso']; k&=k2; P,N,T,L,R,lf=[q[k] for q in(P,N,T,L,R,lf)]; w=np.broadcast_to(wid,(n,))[:len(P)]*np.interp(L,[1,4,12],[.34,.62,1.05])*rg.uniform(.7,1.25,len(P)); import malblatt as MB; c,t=MB.kopf(P,N); return locks(P,N,T,L,w,lf,'head',name,lerp(hcol(R),np.clip(c*1.65,.004,.85),(t*.88)[:,None]),seed,rows,clump,bend=.12,var=(.75,1.28))
def earfur(n,wid,name,seed):
    P=[]; 
    for m in 'LR':
        e=[p for p in VG.load(['head']) if p.name=='ear' and p.bone=='ear'+m][0]; b,t,f,_=EARS[m]; ax=nrm(t-b); rg=np.random.default_rng(seed); Q,N=RP.sample(e,n,rg); inn=(N@nrm(f))>.45; L=np.where(inn,np.interp((Q-b)@ax,[0,10,24],[7,5,1.5]),2.6)*rg.uniform(.6,1.2,n); T=nrm(ax+rg.normal(0,.15,Q.shape)+np.where(inn[:,None],nrm(f)*.25,0)); keep=(~inn&~((m=='L')&(L<0)))|(inn&(rg.random(n)<.16)&(((Q-b)@ax)<11)); c=np.where(inn[:,None],HELL*1.05,DUNKEL*1.15); P.append(locks(Q[keep],N[keep],T[keep],L[keep],np.full(keep.sum(),wid),np.where(inn[keep],.35,.12),'ear'+m,name,c[keep],seed,4,5))
    return P
def fell(D=1.):
    """fine fur, about 5 mm wide"""
    B=parts(); P=[]; n=lambda k:int(k*D); w=.50/np.sqrt(max(D,.3))
    P.append(grow(B['torso'],n(34000),ftorso,ltorso,w,.12,'chest','fell',1,'torso'))
    for m in 'LR': P.append(grow(B['leg'+m],n(36000),fleg(m),lleg(m),w,.12,'shin'+m,'fell',2,'leg'+m)); P.append(grow(B['arm'+m],n(19000),farm(m),larm(m),w,.10,'fore'+m,'fell',3,'arm'+m))
    P.append(grow(B['tail'],n(12000),ftail,ltail,w*1.25,.22,'tail1','fell',4,'torso',rows=6,spread=.12)); P.append(headfur(n(75000),w*.9,.16,'fell',5)); P+=earfur(n(4500),w*.85,'fell',6)
    for q,m in zip(B['hands'],'RL'): P.append(grow(q,n(5000),lambda P_,N,m=m:0*P_+nrm(J['claw'+m]-J['fore'+m]),lambda P_,N,m=m:np.where(np.linalg.norm(P_-(GR if m=='R' else GL),axis=1)<11,0,1.7),w*.8,.10,'hand'+m,'fell',7,'x'))
    return P
if __name__=='__main__':
    import time; t=time.time(); P=fell(float(os.environ.get('DICHTE','1'))); pickle.dump(P,open(f'{CACHE}/fell_{VG.V}.pkl','wb')); print('fell',sum(len(p.v) for p in P),'points',round(time.time()-t,1),'s')
