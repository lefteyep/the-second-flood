"""python bau5.py : new head -> out/YR_Kopf_lod0..2.glb, T_YrsaKopf_{C,N,O}_{2048,1024,512}.png and kopf5.npz for schau.py"""
import sys; sys.path.insert(0,'/home/claude/y/k5'); from haar import *; import cv2,time; from scipy.spatial import cKDTree
t0=time.time(); say=lambda *a:print(round(time.time()-t0,1),*a,flush=True); S=2048; os.makedirs('out',exist_ok=True)
w=np.load('warp.npz'); tr=cKDTree(w['P0']); 
def warp(P): d,i=tr.query(P,k=3); g=1/(d+1e-6)**2; return P+((w['P1']-w['P0'])[i]*g[...,None]).sum(1)/g.sum(1)[:,None]
O=[old(l) for l in(0,1,2)]; SK=[(warp(o['skin'][0].astype(float)),)+tuple(o['skin'][1:]) for o in O]
kp=Kappe(SK[0][0],SK[0][5]); zo=Zopf(); LO=lose(kp,zo); say('shape',len(LO))
# regions of the square (x0,y0,x1,y1), pixels of 2048
RK=(6,6,2042,574); RZ=(1786,590,2042,2042); RL=(1416,1440,1772,2042); RA=((1424,600,1590,766),(1600,600,1766,766))
def uv(U,R,rot=False): U=U[:,::-1] if rot else U; return np.c_[(R[0]+U[:,0]*(R[2]-R[0]))/S,(R[1]+U[:,1]*(R[3]-R[1]))/S]
AU=[]; 
for sg in(-1,1):
    q=w['P0'][len(O[0]['skin'][0]):]; q1=w['P1'][len(O[0]['skin'][0]):]; m=np.sign(q[:,0])==sg; mv=(q1-q)[m].mean(0); AU.append(((np.array([-.0316,.0341,.0836]) if sg<0 else np.array([.0303,.0352,.0822]))+mv,(.0128,.0137)[sg>0]))
AU=[(c+np.array([0,.0009,.0004 if i==0 else -.0002]),r) for i,(c,r) in enumerate(AU)]
def auge(i,n):
    c,r=AU[i]; a=np.linspace(0,1,n//2+1)*1.25; b=np.linspace(0,2*np.pi,n,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij'); p=np.stack([np.sin(A)*np.cos(B),np.sin(A)*np.sin(B),np.cos(A)],-1); U=.5+p[...,:2]/np.sin(1.25)*.5; F=[]
    for x in range(n//2):
        for y in range(n): q=[x*n+y,(x+1)*n+y,(x+1)*n+(y+1)%n,x*n+(y+1)%n]; F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    P=(c+p*r).reshape(-1,3); F=np.array(F); U=U.reshape(-1,2); U[:,1]=1-U[:,1]; return P,F,uv(U,RA[i])
def level(l):
    P,N,U,J,W,F=SK[l]; parts=[('skin',P,F,U,J,W)]
    for i in(0,1): p,f,u=auge(i,(20,12,8)[l]); parts.append(('auge',p,f,u,None,None))
    p,f,u=kp.grid(*((168,46),(72,22),(34,12))[l]); parts.append(('kappe',p,f,uv(u,RK),None,None))
    p,f,u=zo.mesh((96,44,22)[l],(12,8,5)[l]); parts.append(('zopf',p,f,uv(u,RZ),None,None))
    V=[];FF=[];UU=[];KZ=[];n=0
    for i,(pa,wd,k) in enumerate(LO):
        if l==1 and (k in('flug','stirn') or i%2): continue
        if l==2 and (k not in('auf','schlaefe','nacken') or i%6): continue
        p,f,u=tube(pa,wd*(1,1.6,2.6)[l],((14 if wd>.0012 else 9),7,4)[l],i,sides=(4 if wd>.0012 else 3) if l==0 else 3); V.append(p);FF.append(f+n);UU.append(u);KZ+=[k=='zopf']*len(p); n+=len(p)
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
        N=vnorm(p,f)
        if n in('kappe','lose'): R=unit((p-C0)*[1,.9,1]); q=.45 if n=='kappe' else .6; k=sst(-.06,.0,p[:,1])[:,None]*q; N=unit(N*(1-k)+R*k)
        out.append((n,p,N,u,f)+gew(p,n,J,W))
    return out
if __name__=='__main__':
    L=[fin(level(l)) for l in(0,1,2)]; say('levels',[[(x[0],len(x[4])) for x in l] for l in L],[sum(len(x[4]) for x in l) for l in L])
    import farbe5; T=farbe5.malen(L[0],kp,zo,AU,dict(K=RK,Z=RZ,L=RL,A=RA),say)
    for n,im in T.items():
        for s in(2048,1024,512): y=im if s==S else cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA); y=unit(y*2-1)*.5+.5 if n=='N' else y; y=(np.clip(y,0,1)*255+.5).astype(np.uint8); Image.fromarray(y if n=='N' else np.dstack([y,np.zeros((s,s),np.uint8)]),'RGB' if n=='N' else 'RGBA').save(f'out/T_YrsaKopf_{n}_{s}.png',compress_level=3)
    say('textures'); from schreib import glb
    for l,p in enumerate(L): glb(f'out/YR_Kopf_lod{l}.glb',p)
    d=dict(parts=[],tex=dict(C='/home/claude/y/k5/out/T_YrsaKopf_C_2048.png',N='/home/claude/y/k5/out/T_YrsaKopf_N_2048.png',O='/home/claude/y/k5/out/T_YrsaKopf_O_2048.png'))
    for lv in(0,1,2):
        p=L[lv]; n=0; F=[]
        for x in p: F.append(x[4]+n); n+=len(x[1])
        e=dict(d,parts=['k'],k_P=np.concatenate([x[1] for x in p]),k_N=np.concatenate([x[2] for x in p]),k_UV=np.concatenate([x[3] for x in p]),k_F=np.concatenate(F)); np.savez(f'kopf5_{lv}.npz',**e)
    say('done')
