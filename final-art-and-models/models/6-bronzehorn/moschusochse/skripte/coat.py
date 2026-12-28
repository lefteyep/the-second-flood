"""painted wool coat under the locks: the hump (and the bare back without a blanket) gets its own piece of the picture, both sides mirrored into one half; wolle.py draws curls into it"""
import numpy as np
from base import *
import wolle
def azi(P,c,d,box,lim=None):
    """|y|-half of a dome laid flat round direction d; box = (u0,v0,w,h) with v counted from the bottom"""
    Q=P*[1,0,1]+np.abs(P[...,1:2])*[0,1,0]-c; q=nrm(Q); d=nrm(np.array(d,float)); ex=nrm(np.cross([0,1.,0],d)); ey=np.cross(d,ex); a=np.arccos(np.clip(q@d,-1,1)); x,y=q@ex,q@ey; r=np.maximum(np.hypot(x,y),1e-9); uv=np.stack([a*x/r,a*y/r],-1); lo,hi=lim if lim is not None else (uv.reshape(-1,2).min(0),uv.reshape(-1,2).max(0)); return np.array(box[:2])+.006+(uv-lo)/(hi-lo)*(np.array(box[2:])-.012),(lo,hi)
def split(L,TENT):
    """hump triangles of the shell become a part of their own"""
    k=[i for i,m in enumerate(L['meta']) if m[0]=='shell'][0]; c=L['v'][L['f']].mean(1); h=(L['part']==k)&(c[:,2]>(1.18 if not TENT else 1.12))&(c[:,0]>(-.30 if not TENT else -.10)); L=dict(L,uv=L['uv'].copy(),part=np.asarray(L['part']).copy(),meta=list(L['meta'])+[('wcoat','torso',False)]); P=L['v'][L['f'][h]]; cen=np.array([P[...,0].mean(),0,1.20]); L['uv'][h],_=azi(P,cen,(0,.75,.66),(0,0,.25,.372)); L['part'][h]=len(L['meta'])-1; print('coat',int(h.sum())); return L
def back(O,L,look,deci,rg):
    """the riding ox without its blanket: the back closed again, with dark guides"""
    import wool as wo; T=O['T']; W=Vol(T.lo,T.lo+(T.n-1)*T.vox,T.vox); W.d=T.d-F(.045); v,f=W.mesh(); f=orient(v,f); c=v[f].mean(1); f=f[(c[:,0]<-.12)&(c[:,2]>.86)]; u=np.unique(f); m=np.full(len(v),-1); m[u]=np.arange(len(u)); o=deci(look.ob(look.me_('back',v[u],m[f])),1700); me=o.data; me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float); P=v[f]; cen=np.array([-.62,0,1.02]); uv,_=azi(P,cen,(0,.62,.78),(0,.75,.5875,.25)); n0=len(L['v'])
    lg=[i for i,m in enumerate(L['meta']) if m[1]=='legHL' and m[0]=='legshell']; kp=~(np.isin(L['part'],lg)&(L['v'][L['f']].mean(1)[:,2]>.60)); L=dict(L,f=L['f'][kp],uv=L['uv'][kp],part=np.asarray(L['part'])[kp])      # the bare thigh stood out through the coat
    L=dict(L,v=np.r_[L['v'],v],f=np.r_[L['f'],f+n0],uv=np.r_[L['uv'],uv],part=np.r_[L['part'],np.full(len(f),len(L['meta']))],meta=list(L['meta'])+[('bcoat','torso',False)])
    P=O['T'].mesh(); P=P[0][P[1]]; q=P.mean(1); P=P[(q[:,0]<.14)&(q[:,2]>.62)]; a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); i=rg.choice(len(P),9000,p=a/a.sum()); b=rg.dirichlet([1,1,1],9000); p=(P[i]*b[...,None]).sum(1); p=T.snap(p,0.,30) if hasattr(T,'snap') else p; n=T.grad(p); D=np.c_[-.55+.25*rg.normal(0,1,9000),n[:,1]*.5+.2*rg.normal(0,1,9000),-.9+0*p[:,0]]; g=wo.grow(T,p,n,D,rg.uniform(.16,.30,9000),12,rg,lift=.2,grav=.35,off=.03,curl=.014,wave=.16); g=dict(n='back',b='torso',G=g,N=n,w=rg.uniform(.030,.046,9000),col=rg.integers(8,13,9000)); print('back',len(f)); return L,dict(O,wool=list(O['wool'])+[g])
def paint(T,L,O,S):
    """T: finished pictures (S x S, sRGB 0..1); curls drawn into both coats"""
    u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); c=u8(np.dstack([T['C'],T['T']])); o=u8(T['O']); nn=u8(T['N']); rg=np.random.default_rng(4)
    for nm,src,col,r in (('wcoat',('mane','crest'),(.300,.181,.088),.0062),('bcoat',('back',),(.036,.022,.012),.0062)):
        k=[i for i,m in enumerate(L['meta']) if m[0]==nm]
        if not k: continue
        q=L['part']==k[0]; P=L['v'][L['f'][q]]; P=P*[1,0,1]+np.abs(P[...,1:2])*[0,1,0]; fn=nrm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); fn*=np.sign((fn*(P.mean(1)-[P[...,0].mean(),0,1.1])).sum(1,keepdims=True)); uv=L['uv'][q].copy(); uv[...,1]=1-uv[...,1]; G=np.concatenate([g['G'][:,np.round(np.linspace(0,g['G'].shape[1]-1,12)).astype(int)] for g in O['wool'] if g['n'] in src]); G=G[G[:,0,1]>-.03]; G=np.concatenate([G+rg.normal(0,.016,(len(G),1,3)) for _ in range(2)])
        fur=(P[:,None]*rg.dirichlet([1,1,1],6)[None,:,:,None]).sum(2).reshape(-1,3); c,o,nn=wolle.male(P,np.repeat(fn[:,None],3,1),uv,fur,np.array([[99.,99,99]]),G,c,o,nn,col,S,r=r)
    return dict(C=c[...,:3]/255.,T=c[...,3]/255.,O=o/255.,N=nn/255.)
