"""python bau6.py : head 6 (skin and eyes from the faces thread, kopf6/) with my hair; new head -> out/YR_Kopf_lod0..2.glb, T_YrsaKopf_{C,N,O}_{2048,1024,512}.png and kopf5.npz for schau.py"""
import sys; sys.path.insert(0,'/home/claude/y/k5'); from haar import *; import cv2,time; from scipy.spatial import cKDTree
t0=time.time(); say=lambda *a:print(round(time.time()-t0,1),*a,flush=True); S=2048; os.makedirs('out',exist_ok=True)
K6=os.environ.get('K6','/mnt/project-files/footmen/modelle/yrsa/kopf6/'); RS=(4,588,1410,1994)      # their square inside ours
_w=np.load('warp.npz'); _o=old(0)['skin']; _d,_i=cKDTree(_w['P0']).query(_o[0],k=3); _g=1/(_d+1e-6)**2; _oP=_o[0]+((_w['P1']-_w['P0'])[_i]*_g[...,None]).sum(1)/_g.sum(1)[:,None]; _t=cKDTree(_oP)
def eck(P,N,F,U):
    """corner UVs -> split vertices"""
    k=np.c_[F.reshape(-1,1),np.round(U.reshape(-1,2)*8192)].astype(int); q,i,r=np.unique(k,axis=0,return_index=True,return_inverse=True); v=F.reshape(-1)[i]; return P[v],N[v],U.reshape(-1,2)[i]*[1,-1]+[0,1],r.reshape(-1,3)
def neu(l,lash=False):
    d=np.load(K6+f'kopf6_{l}.npz'); Q=[[],[],[]]; F=[]; J=[]; W=[]; n=0
    for a in['','e']+(['l'] if lash and 'lP' in d else []):
        P=d[a+'P']-[0,HY,HZ]; f=d[a+'F']; N=d[a+'N'] if a+'N' in d else unit(P*[1,1,1]-[0,.024,.05]); q=.12*sst(.022,-.035,P[:,1])*sst(-.118,-.085,P[:,1])*sst(-.015,.03,P[:,2]); P=P*np.c_[1-q,np.ones((len(P),2))]      # lower face a little narrower than the sheet, as Paulo asked
        p,nn,u,f=eck(P,N,f,d[a+'UV']); [Q[i].append(x) for i,x in enumerate((p,nn,u))]; F.append(f+n); n+=len(p)
        if a=='': i=_t.query(p)[1]; J.append(_o[3][i].astype(int)); W.append(_o[4][i].astype(float))
        else: J.append(np.tile([4,0,0,0],(len(p),1))); W.append(np.tile([1.,0,0,0],(len(p),1)))
    return tuple(np.concatenate(x) for x in Q)+(np.concatenate(J),np.concatenate(W),np.concatenate(F))
SK=[neu(l,l==0) for l in(0,1,2)]; SKN={len(x[0]):x[1] for x in SK}
kp=Kappe(SK[0][0],SK[0][5]); zo=Zopf(); LO=lose(kp,zo); say('shape',len(LO))
# regions of the square (x0,y0,x1,y1), pixels of 2048
RK=(6,6,2042,574); RZ=(1786,590,2042,2042); RL=(1416,592,1772,2042); RA=((1424,600,1590,766),(1600,600,1766,766))
def uv(U,R,rot=False): U=U[:,::-1] if rot else U; return np.c_[(R[0]+U[:,0]*(R[2]-R[0]))/S,(R[1]+U[:,1]*(R[3]-R[1]))/S]
AU=[]
def level(l):
    P,N,U,J,W,F=SK[l]; parts=[('skin',P,F,uv(U,RS),J,W)]
    p,f,u=kp.grid(*((168,46),(72,22),(34,12))[l]); parts.append(('kappe',p,f,uv(u,RK),None,None))
    p,f,u=zo.mesh((96,44,22)[l],(12,8,5)[l]); parts.append(('zopf',p,f,uv(u,RZ),None,None))
    V=[];FF=[];UU=[];n=0
    for i,(pa,wd,fl) in enumerate(locken(kp,l)):
        p,f,u=tube(pa,wd,(16,9,6)[l],500+i,flat=fl,taper=.5,sides=(7,5,4)[l],start=.28); V.append(p);FF.append(f+n);UU.append(u); n+=len(p)
    parts.append(('locken',np.concatenate(V),np.concatenate(FF),uv(np.concatenate(UU),RL),None,None))
    V=[];FF=[];UU=[];KZ=[];n=0
    for i,(pa,wd,k) in enumerate(LO):
        if l==1 and (k in('flug','stirn') or i%3): continue
        if l==2 and (k not in('auf','schlaefe','nacken') or i%6): continue
        p,f,u=tube(pa,wd*(1,1.6,2.6)[l],((5 if k=='wurzel' else 12 if wd>.0012 else 8),6,4)[l],i,sides=(4 if wd>.0012 else 3) if l==0 else 3); V.append(p);FF.append(f+n);UU.append(u);KZ+=[k=='zopf']*len(p); n+=len(p)
    p=np.concatenate(V); parts.append(('lose',p,np.concatenate(FF),uv(np.concatenate(UU),RL),np.array(KZ),None)); return parts
# weights: skin as before, hair on the skull, braid from the old braid
za=np.load('zopf_alt.npz'); zt=cKDTree(za['P']); JN=4
def gew(p,n,J,W):
    if n=='skin': return J,W.astype(float)/np.maximum(W.astype(float).sum(1,keepdims=True),1e-9)
    j=np.zeros((len(p),4),int); g=np.zeros((len(p),4)); j[:,0]=4; g[:,0]=1
    m=np.ones(len(p),bool) if n=='zopf' else J if n=='lose' else np.zeros(len(p),bool)
    if m.any():
        a=np.interp(p[m][:,1],[-.42,-.29,-.26,-.22],[1,.85,.45,0]); d=np.interp(p[m][:,1],[-.07,-.005],[1,0]); b=np.maximum(d-a,0); h=1-a-b; j[m,1]=28; j[m,2]=31; g[m,0]=h; g[m,1]=b; g[m,2]=a
    return j,g
def fin(parts):
    out=[]
    for n,p,f,u,J,W in parts:
        N=vnorm(p,f) if n!='skin' else SKN[len(p)]
        if n in('kappe','lose','locken'): R=unit((p-C0)*[1,.9,1]); q=dict(kappe=.45,lose=.6,locken=.38)[n]; k=sst(-.06,.0,p[:,1])[:,None]*q; N=unit(N*(1-k)+R*k)
        out.append((n,p,N,u,f)+gew(p,n,J,W))
    return out
if __name__=='__main__':
    L=[fin(level(l)) for l in(0,1,2)]; say('levels',[[(x[0],len(x[4])) for x in l] for l in L],[sum(len(x[4]) for x in l) for l in L])
    import farbe6; T=farbe6.malen(L[0],kp,zo,K6,dict(K=RK,Z=RZ,L=RL,S=RS),say)
    for n,im in T.items():
        for s in(2048,1024,512): y=im if s==S else cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA); y=unit(y*2-1)*.5+.5 if n=='N' else y; y=(np.clip(y,0,1)*255+.5).astype(np.uint8); Image.fromarray(y if n=='N' else np.dstack([y,np.zeros((s,s),np.uint8)]),'RGB' if n=='N' else 'RGBA').save(f'out/T_YrsaKopf_{n}_{s}.png',compress_level=3)
    say('textures'); from schreib import glb
    for l,p in enumerate(L): glb(f'out/YR_Kopf_lod{l}.glb',p)
    d=dict(parts=[],tex=dict(C='/home/claude/y/k5/out/T_YrsaKopf_C_2048.png',N='/home/claude/y/k5/out/T_YrsaKopf_N_2048.png',O='/home/claude/y/k5/out/T_YrsaKopf_O_2048.png'))
    for lv in(0,1,2):
        p=L[lv]; n=0; F=[]
        for x in p: F.append(x[4]+n); n+=len(x[1])
        e=dict(d,parts=['k'],k_P=np.concatenate([x[1] for x in p]),k_N=np.concatenate([x[2] for x in p]),k_UV=np.concatenate([x[3] for x in p]),k_F=np.concatenate(F)); np.savez(f'kopf6_{lv}.npz',**e)
    say('done')
