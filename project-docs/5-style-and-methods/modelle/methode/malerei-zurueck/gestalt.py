"""Third round: silhouette and brightness of the battle picture, still after the model sheet. Runs after the paint is on.
rows(): several overlapping rows of broad steel feathers per shoulder, they carry the surface of the painted ones. stocky(): stronger body. tones(): no black sleeves, trousers and boots, light steel."""
import numpy as np, foot
from ek import *
from foot import px,K,EL,WR,SH,FI
LUM=np.array([.2126,.7152,.0722]); it=lambda x,X,Y:np.interp(x,X,Y)
# ---- shoulder surface: f over the shoulder (front + / back -), w from the neck outwards and down the arm
def sur(f,w,o=0.):
    d=it(w,[0,.4,.8,1.15,1.5,1.9],[42,82,121,149,166,175]); y=it(w,[0,.4,.8,1.15,1.5,1.9],[134,138,155,186,232,290]); r=it(w,[0,.5,1,1.9],[60,73,77,68])+o; h=it(w,[0,.5,1,1.9],[62,60,46,16])
    return (668-18*min(w,1)+r*np.sin(f),d+o*.5*min(w,1)+4*(1-np.cos(f)),y-o*np.cos(f)+h*(1-np.cos(f)))
ROWS=[(1.02,1.90,8,1.52,48,3.),(.74,1.48,7,1.52,56,8.),(.46,1.12,7,1.46,54,13.),(.18,.80,6,1.36,54,18.)]   # from, to, number, spread, width, height: lowest row first
def rows():
    out=[]
    for k,(a,b,n,s,W,o) in enumerate(ROWS):
        for i in range(n):
            f=lerp(-s,s,i/(n-1))+(.10 if k%2 else -.06); rg=np.random.default_rng(900+k*20+i); b_=b+rg.uniform(-.05,.05); q=foot.feather(sur(f,a,o-3),sur(f*1.10,b_,o+4),W*rg.uniform(.94,1.08),9,900+k*20+i,1.,0.,cen=(650,70,250)); q.row=k; q.wf='pad'; m=q.mirror(); m.row=k; m.wf='pad'; m.bone='armR'; out+=[q,m]
    return out
def shoulders(P):
    old=[p for p in P if p.name=='feather']; src=[p for p in old[16:]] or old; new=rows(); rg=np.random.default_rng(5)
    for q in new:
        s=src[rg.integers(len(src))]
        if len(s.v)==len(q.v):
            for k in ('col','rough','metal'): setattr(q,k,np.array(np.broadcast_to(getattr(s,k),getattr(s,k).shape if np.ndim(getattr(s,k)) else (len(s.v),))).copy())
            l=np.maximum(q.col@LUM,1e-4); md=np.median(l); q.col=q.col*((l/md)**.25)[:,None]
        e=np.array(getattr(q,'shade',np.ones(len(q.v)))); q.col=q.col*(.28+.72*np.clip(e,0,1.15))[:,None]; f1=fbm(q.v,16,4,int(rg.integers(999))); q.col=q.col*(1+.30*f1)[:,None].clip(.5); br=sst(.1,.5,fbm(q.v,9,4,int(rg.integers(999)))); q.col=lerp(q.col,q.col*A(.80,.68,.54),(.7*br)[:,None])
    keep=[p for p in P if p.name!='feather']; return keep+new
# ---- stronger body
def radial(v,A_,B_,k):
    A_,B_=np.asarray(A_),np.asarray(B_); d=B_-A_; t=np.clip((v-A_)@d/(d@d),0,1); c=A_+t[:,None]*d; return c+(v-c)*k
HIP,KNE,ANK=px(664,60,440),px(655,88,630),px(640,119,846); M_=np.array([1,-1,1])
def leg(v,k):
    s=np.where(v[:,1]>=0,1.,-1.); q=v*np.column_stack([s*0+1,s,s*0+1]); out=q.copy(); up=q[:,2]>KNE[2]; w=it(q[:,2],[ANK[2]-.02,ANK[2]+.06],[0,1])[:,None]
    a=radial(q,HIP,KNE,k); b=radial(q,KNE,ANK,k); out=np.where(up[:,None],a,b); out[:,2]=q[:,2]; ft=np.column_stack([ANK[0]+(q[:,0]-ANK[0])*1.07,ANK[1]+(q[:,1]-ANK[1])*1.12,q[:,2]]); out=lerp(ft,out,w); return out*np.column_stack([s*0+1,s,s*0+1])
def stocky(P):
    ax=px(665,0,0)[0]; nk=px(676,0,158)
    for p in P:
        v=p.v; b=p.bone; s=-1. if b and b[-1]=='R' else 1.; m=np.array([1,s,1.]); n=p.name
        if b in('head','jaw'): p.v=nk+(v-nk)*[1.09,1.11,1.07]
        elif n in('feather',) or getattr(p,'wf',None)=='pad': p.v=np.column_stack([ax+(v[:,0]-ax)*1.06,v[:,1]*1.05,v[:,2]])
        elif n in('sleeve',): p.v=radial(radial(v*m,SH,EL,1.12),EL,WR,1.04)*m
        elif getattr(p,'wf',None) in('gusset','ball'): pass
        elif b[:4]=='fore': p.v=radial(v*m,EL,WR,1.15)*m
        elif b[:4]=='hand': c=FI*m; p.v=c+(v-c)*1.15
        elif b[:4]=='item': pass
        elif n=='suit' or b[:5] in('thigh','shinL','shinR') or b[:4]=='foot': p.v=leg(v,1.13)
        elif n in('tabard',) or (n=='rivets' and b in('skirtF','skirtB')): z=(890-v[:,2]/K); k=it(z,[350,420,600],[1.07,1.14,1.20]); p.v=np.column_stack([ax+(v[:,0]-ax)*it(z,[350,600],[1.07,1.12]),v[:,1]*k,v[:,2]])
        elif n in('scale','inner'): z=(890-v[:,2]/K); k=it(z,[350,420,630],[1.05,1.09,1.13]); p.v=np.column_stack([ax+(v[:,0]-ax)*k,v[:,1]*k,v[:,2]])
        elif b in('chest','spine','hips'): p.v=np.column_stack([ax+(v[:,0]-ax)*1.07,v[:,1]*1.07,v[:,2]])
    return P
# ---- light and dark
def tones(P,log=False):
    for p in P:
        l=float(np.quantile(p.col@LUM,.78 if p.name in('feather','scale') else .5)); w=None; fo=p.bone[:4]=='fore'; n=p.name
        if n in('sleeve','suit','wrap'): w=(.215,(1.07,1.,.88),.75)
        elif n=='vambrace' : w=(.15,(1.1,1.,.86),.5)
        elif n in('boot','cuff'): w=(.135,(1.28,.98,.70),.55)
        elif n=='collar' or n=='gusset': w=(.17,(1.05,1.,.91),.5)
        elif n=='feather': rg=np.random.default_rng(int(abs(p.v[0]).sum()*1e5)); w=((.27+.025*getattr(p,'row',0))*rg.uniform(.80,1.18),None,0)
        elif n=='helm' and l>.1: w=(l*1.28,None,0)
        elif n in('hand','palm','skin'): w=(.075,(1.2,1.,.78),.4)
        elif n=='plate': w=(.33,None,0)
        elif n=='scale': w=(.21,None,0)
        if log: print(n,p.bone,round(l,3),'->',w and w[0])
        if not w: continue
        g=w[0]/max(l,1e-4); g=max(g,1.) if n not in('feather','scale') else g; p.col=p.col*g
        if w[1]: q=p.col@LUM; p.col=lerp(p.col,q[:,None]*np.array(w[1]),w[2])
        p.col=p.col.clip(0,.80)
    return P
def fertig(P,log=False): return tones(stocky(shoulders(P)),log)
