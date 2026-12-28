"""maehne.py: heavy orc hair. Guide curves leave the skin and turn into one common flow, locks run together into their guide, a closed core below them hides every gap."""
import numpy as np
from orc import *
def fluss(R,d0,d1,L,m=14,turn=.55):
    """paths from the roots R: start direction d0, end direction d1, length L"""
    t=np.linspace(0,1,m); w=np.clip(t/turn,0,1); w=w*w*(3-2*w); D=nrm(d0[:,None]*(1-w)[None,:,None]+d1[:,None]*w[None,:,None]); S=(D[:,1:]+D[:,:-1])/2*(L/(m-1))[:,None,None]; return np.concatenate([R[:,None],R[:,None]+np.cumsum(S,1)],1)
def welle(C,rg,amp,f,ph):
    """soft side wave, no movement at the root"""
    m=C.shape[1]; t=np.linspace(0,1,m)[None,:,None]; T=nrm(np.gradient(C,axis=1)); S=nrm(np.cross(T,A(0,.25,1.)+0*T)); U=np.cross(S,T); q=2*np.pi*f[:,None,None]*t+ph[:,None,None]; return C+(S*np.sin(q)+U*np.cos(q*.8+1)*.5)*amp[:,None,None]*t
def bueschel(G,k,off,L,conv,rg,streu):
    """locks around guides k with own root offset; they run together towards the guide's tip"""
    m=G.shape[1]; t=np.linspace(0,1,m); u=np.clip(t[None]*L[:,None],0,1); i=u*(m-1); a=np.floor(i).astype(int).clip(0,m-2); f=(i-a)[...,None]; g=G[k]; r=np.arange(len(k))[:,None]; P=g[r,a]*(1-f)+g[r,a+1]*f; c=1-conv*np.clip(t*1.25,0,1)**.8; return P+off[:,None]*c[None,:,None]+rg.normal(0,streu,(len(k),1,3))*(t**2)[None,:,None]
def strang(C,r,bone,seed,tone,sides=10,flach=.5,groove=1.,name='mane'):
    """solid tapered lock with combed grooves; tips thin out softly"""
    n,m,_=C.shape; T=nrm(np.gradient(C,axis=1)); rg=np.random.default_rng(seed); q=A(0,1,.2)+rg.normal(0,.5,size=(n,1,3)); X=nrm(np.cross(np.cross(T,q+0*T),T)); Y=np.cross(T,X); t=np.linspace(0,1,m); pr=np.interp(t,[0,.12,.35,.6,.82,.94,1],[.5,.9,1.,.86,.50,.22,.02]); a=np.arange(sides)*2*np.pi/sides; ph=rg.uniform(0,6.28,(n,1,1)); k=1+groove*(.13*np.sin(4*a+ph+t[None,:,None]*2)+.08*np.sin(3*a+2*ph))
    W=C[:,:,None]+(X[:,:,None]*(np.cos(a)*k)[...,None]+Y[:,:,None]*(np.sin(a)*k*flach)[...,None])*(r[:,None]*pr)[:,:,None,None]; f=grid_f(m,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*m*sides).reshape(-1,4); p=Part(W.reshape(-1,3)*K,f,HAIR,rough=.9,bone=bone,name=name); p.t=np.tile(np.repeat(t,sides),n); g=(k-1+0*t[None,:,None]).reshape(-1); p.col=p.col*(np.repeat(tone,m*sides)*(.55+.60*p.t)*np.clip(1+2.6*g,.45,1.6))[:,None]
    c=np.repeat(C.reshape(-1,3),sides,0)*K; k_=f[:,0]; nn=np.cross(p.v[f[:,1]]-p.v[k_],p.v[f[:,2]]-p.v[k_]); p.f=p.f if np.einsum('ij,ij->i',p.v[k_]-c[k_],nn).sum()>0 else p.f[:,::-1]; return p
def kern(G,bone,r0,vox=2.2,bis=.62,name='mane'):
    """closed dark core along the inner part of the guides"""
    m=G.shape[1]; e=max(3,int(m*bis)); V=G[:,:e].reshape(-1,3); g=S3(V.min(0)-A(1,1,1)*(r0+14),V.max(0)+A(1,1,1)*(r0+14),vox,m=8)
    for c in G:
        for i in range(0,e-1): g.cap(c[i],c[i+1],r0*(1-.75*i/(e-1)),r0*(1-.75*(i+1)/(e-1)),6)
    p=g.mesh(name,bone,HAIR,1,400,rough=.95); p.t=np.full(len(p.v),.15); p.col=p.col*.45; return p
