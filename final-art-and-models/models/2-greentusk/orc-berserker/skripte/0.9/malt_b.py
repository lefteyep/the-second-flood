"""Colours of the berserker: skin, scars and fine relief from the three painted views of his sheet, cloth, iron, leather and hair after the orc recipes. python malt_b.py -> bers/gemalt.pkl"""
import sys,os,pickle,copy,numpy as np,bers
from bers import *
from feinschliff import worn
from umhang2 import cav
from PIL import Image
from gemalt_splat import splat
from scipy.ndimage import map_coordinates,distance_transform_edt,binary_closing,binary_erosion,binary_opening
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
IM=np.asarray(Image.open('/mnt/project-files/footmen/bilder/v3/orcs-berserker-v4-modellblatt.png').convert('RGB')).astype(np.float32); BL=lin(IM/255)
VIEWS=((A(1,0,0),A(0,1,0),258.),(A(0,1,0),A(-1,0,0),X0),(A(0,-1,0),A(-1,0,0),X0),(A(-1,0,0),A(0,-1,0),1215.))      # look at him from, sheet right, centre column
def skinmask():
    r,g,b=[IM[...,i] for i in range(3)]; m=(g>b*1.22)&(r<g*1.35)&(g>18); m=binary_opening(m); m=binary_closing(m,iterations=3); return distance_transform_edt(m)
MK=skinmask(); LU=np.log(BL.mean(2)+.006)
def highpass(s): k=gaussian_filter((MK>0).astype(np.float32),s)+1e-3; return np.where(MK>0,LU-gaussian_filter(np.where(MK>0,LU,0),s)/k,0)
H1=highpass(3.); H2=highpass(16.); G=BL/np.maximum(BL.mean(2,keepdims=True),1e-4); G=np.stack([gaussian_filter(G[...,i],.8) for i in range(3)],-1)
BASE=np.array([.105,.118,.036]); ZIEL=np.array([.076,.089,.028])
def zeichnung(P,Q,mk,h,cap=1.):
    """painted drawing h (inside mask distance mk) on the parts Q, 0 where no view sees them"""
    solid=[p for p in P if p.name not in('mane','beard')]; R={id(p):[np.zeros(len(p.v)),np.zeros(len(p.v))] for p in Q}
    for d,rt,cx in VIEWS:
        zb=np.full((830,1700),-1e9,np.float32); pos={}
        for p in solid: q=p.v/K; x=cx+q@rt; y=G0-q[:,2]; pos[id(p)]=(x,y,q@d); splat(zb,p.f,x,y,q@d)
        for p in Q: x,y,z=pos[id(p)]; a,b=np.clip(np.rint(x).astype(int),0,1669),np.clip(np.rint(y).astype(int),0,829); w=np.clip(1-(zb[b,a]-z-3)/5,0,1)*np.clip((np.nan_to_num(p.normals())@d-.1)/.9,0,1)**2*np.clip(mk[b,a]/3,0,1); R[id(p)][0]+=w*map_coordinates(h,[y,x],order=1,mode='nearest'); R[id(p)][1]+=w
    return {k:a/np.maximum(w,1e-3)*np.clip(w/.15,0,1) for k,(a,w) in R.items()}
RM=distance_transform_edt(binary_closing((IM[...,0]>IM[...,1]*1.45)&(IM[...,0]>30),iterations=2)); _k=gaussian_filter((RM>0).astype(np.float32),14)+1e-3; RH=np.where(RM>0,LU-gaussian_filter(np.where(RM>0,LU,0),14)/_k,0)
def haut(P):
    sk=[p for p in P if p.name in('body','arm')]; solid=[p for p in P if p.name not in('mane','beard')]
    for p in sk: p._a=[np.zeros(len(p.v)),np.zeros(len(p.v)),np.zeros((len(p.v),3)),np.zeros(len(p.v))]; p._n=np.nan_to_num(p.normals())
    for d,rt,cx in VIEWS:
        zb=np.full((830,1700),-1e9,np.float32); pos={}
        for p in solid:
            q=p.v/K; x=cx+q@rt; y=G0-q[:,2]; pos[id(p)]=(x,y,q@d); splat(zb,p.f,x,y,q@d)
        ed=distance_transform_edt(zb>-1e8)
        for p in sk:
            x,y,z=pos[id(p)]; a,b=np.clip(np.rint(x).astype(int),0,1669),np.clip(np.rint(y).astype(int),0,829); vis=np.clip(1-(zb[b,a]-z-3)/5,0,1); f=np.clip((p._n@d-.10)/.9,0,1)**2; w=vis*f*np.clip(ed[b,a]/5,0,1)*np.clip(MK[b,a]/4,0,1); S=lambda I:map_coordinates(I,[y,x],order=1,mode='nearest')
            p._a[0]+=w*S(H1); p._a[1]+=w*S(H2); p._a[2]+=w[:,None]*np.stack([S(G[...,i]) for i in range(3)],-1); p._a[3]+=w
    T=np.concatenate([p._a[3] for p in sk]); print('skin seen by the painting',(T>.05).mean().round(2))
    # points the painting does not see borrow drawing from seen skin of the same height region, shifted, so the surface goes on
    V=np.concatenate([p.v/K for p in sk]); D=[np.concatenate([p._a[i] for p in sk]) for i in range(3)]; good=np.flatnonzero(T>.25); good=good[::max(1,len(good)//400000)]; tr=cKDTree(V[good]); o=0
    for p in sk:
        n=len(p.v); t=T[o:o+n]; q=p.v/K; h1,h2=p._a[0]/np.maximum(t,1e-3),p._a[1]/np.maximum(t,1e-3); g=p._a[2]/np.maximum(t,1e-3)[:,None]; k=np.clip(t/.12,0,1); m=np.flatnonzero(k<1)
        sh=q[m]*np.array([.35,1,1])+np.stack([18*noise(q[m],.012,s) for s in(1,2,3)],-1); dd,j=tr.query(sh,3,workers=4); j=good[j]; W=1/(dd+1.)**2; W/=W.sum(1,keepdims=True); mix=lambda a:(a[j]*(W if a.ndim==1 else W[...,None])).sum(1); tw=np.maximum(T,1e-3); near=np.clip(1.2-dd[:,0]/60,0,1)
        for arr,src in((h1,D[0]/tw),(h2,D[1]/tw)): arr[m]=arr[m]*k[m]+(1-k[m])*mix(src)*near
        gm=mix(D[2]/tw[:,None]); g[m]=g[m]*k[m,None]+(1-k[m,None])*(gm*near[:,None]+(1-near[:,None])*BASE/BASE.mean()); o+=n
        c=np.clip(cav(p.v,p._n)/2.6,-1.5,1.5); N=lambda f,s:noise(q,f,s); lo=.16*N(.018,21)+.12*N(.07,22)+.10*N(.3,23)+.08*N(.9,24); br=np.exp(.80*np.clip(h1,-1.1,.8)+.42*np.clip(h2,-1.2,.9)-.34*c+lo); g=g/np.maximum(g.mean(1,keepdims=True),1e-4); g=lerp(BASE/BASE.mean(),np.clip(g,.2,2.),.72)
        under=np.clip(.80+.25*p._n[:,2],.55,1.05); p.col=np.clip(BASE.mean()*g*(br*under)[:,None],.004,.55); 
        for L in(p,): p.v=p.v+p._n*(np.clip(h1,-.8,.6)*.80*K)[:,None]
        p.col=p.col*ZIEL/np.median(p.col,0); p.rough=np.clip(.62-.06*np.clip(-c,0,1)+.12*np.clip(c,0,1),.5,.85); p.metal=0*q[:,0]; p.team=0*q[:,0]; del p._a,p._n
def tuch(p,dr=0.):
    q=p.v/K; n=p.normals(); N=lambda f,s,k=(1,1,1):noise(q*np.array(k),f,s); x,y,z=q.T; big=len(q)>40000; c=np.clip(cav(p.v,n)/3.2,-1.4,1.4) if big else 0*x; g=.27*np.exp(-.62*c+.85*np.clip(dr,-1.5,.9))*(1+.16*N(.05,5)+.12*N(.22,6))*(1-.28*np.clip(N(.022,8)*1.4-.15,0,1))*(1+.17*N(.33,12,(1,1,.10))+.10*N(.40,13,(.12,.12,1))); g*=1+.18*np.sign(np.sin(z*1.1))*np.sign(np.sin((x+y)*1.1))*(1 if p.name in('cape','loinF','loinB') else 0); tr=0*x
    if p.name=='cape':
        aa=np.arctan2(y,x-5)*110; rr=np.hypot(y,x-5)*.10-z*.10; Q=np.stack([aa,rr,0*x],-1); st=noise(Q,.16,71)+.6*noise(Q,.42,72); g*=np.exp(.42*np.clip(st,-1.6,1.1)); p.v=p.v+np.nan_to_num(n)*(np.clip(st,-1.4,1.)*.9*K)[:,None]
        ed=z-(G0-bers.hemrow(X0-x,np.abs(y))); b=np.round((np.arctan2(y,x-5)+np.pi)*22).astype(int); lo=np.full(b.max()+1,1e9); np.minimum.at(lo,b,z); ed=np.minimum(ed,z-lo[b]); g*=1-.35*np.clip((55-ed)/55,0,1); tr=np.clip((9+8*N(.05,14)-ed)/5,0,1)*.25
        u=(y+.3*z+3*N(.03,61)); 
        for r0,w0,tz in(): cc=z-(G0-r0)-6*N(.02,62)-.10*np.abs(y); th=tz*(1-np.abs(((u/15)%1)*2-1)); tr=np.maximum(tr,.9*np.clip((w0+th-np.abs(cc)-np.where(cc>0,th,0))/1.6+.4*N(.3,63),0,1)*(x<40)*np.clip(1.1+.5*N(.11,64),.5,1))
    elif p.name in('loinF','loinB'):
        g*=1.30-.28*np.clip((250-z)/200,0,1); tr=np.clip((60+16*N(.05,14)-z)/16,0,1)*.45; cc=z-(G0-556); th=9*(1-np.abs((((y+2*N(.05,3))/13)%1)*2-1)); tr=tr
    else: g*=(1+.35*np.clip(-cav(p.v,n,8)/2,-1,1)) if len(q)>1500 else 1
    p.col=np.clip(g,.03,.6)[:,None]*np.ones(3)*1.08*(1-tr[:,None])+np.array([.034,.020,.012])*np.clip(1+.6*N(.18,15),.3,1.8)[:,None]*tr[:,None]; p.team=1-tr; p.rough=0*x+.86; p.metal=0*x; p.torn=True
def eisen(p):
    q=p.v/K; N=lambda f,s:noise(q,f,s); big=len(q)>1200; e=worn(p) if big else np.full(len(q),.35); up,dn=np.clip((e-.2)/.7,0,1),np.clip(-e-.1,0,1); f=np.clip(cav(p.v,p.normals(),6)/1.6,-1,1) if big else 0*e; y=.033*np.clip(1+.40*fbm(q,.05,4,3)+.3*N(.25,8)+.22*N(.7,9),.3,2.)*np.exp(-.55*f); ru=np.clip((fbm(q,.035,4,9)+.35*N(.3,8)-.10)*2.2,0,1)*(1-.8*up)*.60; c=y[:,None]*np.array([.98,1.,1.04])+np.array([.17,.168,.165])*(up**1.3)[:,None]*np.clip(.7+.6*N(.2,11),.1,1.3)[:,None]; ed=np.asarray(getattr(p,'edge',0*e)); c=c*(1-.35*dn)[:,None]; c=c*(1-ru)[:,None]+np.array([.095,.036,.014])*ru[:,None]*np.clip(1+.4*N(.6,7),.5,1.5)[:,None]
    ed=ed**1.5*np.clip(.85+.35*N(.2,4),.3,1); c=lerp(c,np.array([.42,.42,.41]),ed[:,None]*.85); p.col=c; p.metal=np.clip(.48*(1-.7*ru)+.4*ed,0,.95); p.rough=np.clip(.86-.12*up+.08*ru-.42*ed,.36,.95); p.team=0*e
    if np.max(p.glow)>0: gl=np.asarray(p.glow); p.col=lerp(p.col,np.array([.9,.26,.03]),gl[:,None]); p.rough=lerp(p.rough,.95,gl); p.metal=p.metal*(1-gl); p.col=p.col*(1-.45*np.clip(gl*4,0,1)*(gl<.24))[:,None]
def paint(P):
    Q=[p for p in P if p.name in('cape','loinF','loinB','sash','binde','knot')]; Z=zeichnung(P,Q,RM,RH); haut(P)
    for p in P:
        if p.name in('cape','loinF','loinB','sash','binde','knot','wrap'): tuch(p,Z.get(id(p),0.))
        elif p.name in('platte','rivet','schelle','chain','klinge','schaft'): eisen(p)
        elif p.name=='glut': g=p.glow; p.col=lerp(np.array([.02,.012,.01]),np.array([.95,.24,.025]),g[:,None])
        elif p.name=='mane': p.col=np.array([.026,.019,.015])*(p.col.mean(1)/max(np.median(p.col.mean(1)),1e-5))[:,None]; p.rough=0*p.rough+.88
    return P
if __name__=='__main__': P=paint(bers.load()); pickle.dump(P,open('bers/gemalt.pkl','wb'),4)
