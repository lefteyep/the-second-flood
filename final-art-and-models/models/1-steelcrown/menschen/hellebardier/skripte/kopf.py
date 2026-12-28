"""Head of the crossbowman: ICT-FaceKit (MIT) scan mesh, fitted to points measured on the model sheet."""
import numpy as np, json, os
from ek import *
from ek import Part
D='/root/w/ICT-FaceKit/FaceXModel/'; C='/root/w/ict.npz'
def load():
    if os.path.exists(C): return np.load(C,allow_pickle=True)
    V=lambda f:np.array([l.split()[1:4] for l in open(f) if l.startswith('v ')],float); L=open(D+'generic_neutral_mesh.obj').read().split('\n'); v=V(D+'generic_neutral_mesh.obj'); F=[];M=[];mats=[]
    for l in L:
        if l.startswith('usemtl'): mats.append(l.split()[1])
        elif l.startswith('f '): a=[int(x.split('/')[0])-1 for x in l.split()[1:]]; F.append((a+[a[-1]])[:4]); M.append(len(mats)-1)
    ID=np.array([V(D+f'identity{i:03d}.obj')-v for i in range(60)],np.float32); EX=np.array([V(D+f'{n}.obj')-v for n in('browDown_L','browDown_R')],np.float32); np.savez(C,v=v,F=np.array(F),M=np.array(M),mats=np.array(mats),ID=ID,EX=EX); return np.load(C,allow_pickle=True)
LM=json.load(open(D+'vertex_indices.json'))['idx_to_landmark_verts']
# landmark: (d, sheet height, forward or None), measured on the sheet
T={8:(0,131,46),30:(-.5,92,61),33:(0,98,52),27:(0,74,46),36:(-24,76.5,33),39:(-10,77,38),42:(9,77,38),45:(24,76.5,33),48:(-13.5,108,41),54:(12.5,108,41),51:(0,104.5,51),57:(0,113.5,50),4:(-29,109,None),12:(29,109,None),6:(-19,124,None),10:(19,124,None),2:(-31.5,92,None),14:(31.5,92,None),19:(-17,68.5,46),24:(17,68.5,46),21:(-6,71,50),22:(6,71,50)}
def lid():
    c='/root/w/lid.npy'
    if not os.path.exists(c):
        V=lambda f:np.array([l.split()[1:4] for l in open(D+f+'.obj') if l.startswith('v ')],float); v=V('generic_neutral_mesh'); np.save(c,np.array([sum(V(n+s)-v for s in('_L','_R')) for n in('eyeSquint','eyeBlink')]))
    a=np.load(c); return .9*a[0]+.20*a[1]
def fitted():
    """-> points (f,d,y in sheet pixels) after scale, shift and 40 identity shapes"""
    d=load(); v=d['v']+.55*d['EX'].sum(0)+lid(); ID=d['ID'][:45]; ix=[LM[k] for k in T]; tg=np.array([[t[2] if t[2] is not None else np.nan,t[0],-t[1]] for t in T.values()],float); ax=[2,0,1]; ok=np.isfinite(tg); X=v[ix][:,ax]; B=ID[:,ix][:,:,ax]; c=np.zeros(len(ID)); s=np.full(3,5.6)
    for it in range(12):
        Y=X+np.tensordot(c,B,1)
        s1=[]; off=np.zeros(3); num=den=0
        for a in range(3): m=ok[:,a]; y0=Y[m,a]-Y[m,a].mean(); g0=tg[m,a]-tg[m,a].mean(); num+=y0@g0; den+=y0@y0
        s=num/den
        for a in range(3): m=ok[:,a]; off[a]=(tg[m,a]-s*Y[m,a]).mean()
        A_=np.concatenate([(s*B[:,ok[:,a],a]).T for a in range(3)]); r=np.concatenate([tg[ok[:,a],a]-s*X[ok[:,a],a]-off[a] for a in range(3)]); c=np.linalg.solve(A_.T@A_+np.eye(len(ID))*3.0,A_.T@r)
    q=(v+np.tensordot(c,ID,1))[:,ax]*s+off; e=(q[ix]-tg)[ok]; print('face fitted, scale %.2f, mean error %.1f px, coefficients up to %.1f'%(s,np.abs(e).mean(),np.abs(c).max())); return q,d
def head(P3):
    import arm; from footbase import BLACK
    q,d=fitted(); V=P3(q[:,0],q[:,1],-q[:,2]); M=d['M']; names=list(d['mats']); out=[]
    def part(ms,name,sub=0,cut=None):
        f=d['F'][np.isin(M,[names.index(m) for m in ms])]
        if cut is not None: f=f[cut(q[f].mean(1))]
        u=np.unique(f); mp=np.zeros(len(V),int); mp[u]=np.arange(len(u)); w,g=V[u],mp[f]
        for _ in range(sub): w,g=subdiv(w,g)
        p=Part(w,g,(.5,)*3,.5,bone='head',name=name); n=p.normals(); 
        if ((p.v-P3(5,0,85))*n).sum()<0: p.f=p.f[:,::-1]
        return p
    # skin: everything under the hood stays inside, neck below y 128 is its own part
    s=part(['M_Face','M_BackHead'],'face',2,lambda c:(-c[:,2]<143)&(c[:,0]>-52)); arm.skin(s,1); y=arm.YS(s.v); dd=np.abs(s.v[:,1])/arm.KS; f=s.v[:,0]/arm.KS-(665-668)/.97
    beard=sst(99,106,y)*sst(9,14,dd+ (y-100)*.55)*sst(131,126,y)*.8+g_(y-102.5,2.2)*(dd<14)*.6; gr=noise(s.v,900,3)*.5+.5; k=np.clip(beard*(.45+.55*gr),0,.8)*(f>0); s.col=s.col*(1-.50*k)[:,None]*(1-.10*k[:,None]*A(0,.2,.6))
    br=np.exp(-((y-69.-.10*np.abs(dd-14))/2.0)**2)*sst(4,7,dd)*sst(26,22,dd)*(f>20)*(.7+.5*noise(s.v*[1,1,.3],700,4)); s.col=lerp(s.col,hexc('#1f1610'),np.clip(br,0,.92)[:,None]); lip=np.exp(-((y-108.5)/3.4)**2)*sst(13,10,dd)*(f>36); s.col=s.col*(1-lip[:,None]*A(.18,.34,.30)); ho=sst(20,30,dd)*.0+sst(56,46,y)*.75+sst(30,33,dd)*.3; s.col=lerp(s.col,hexc('#241a13'),np.clip(ho,0,.85)[:,None]); s.wfun=lambda P:{'head':1+0*P[:,2]}; out.append(s)
    for side in('Left','Right'):
        e=part([f'M_Sclera{side}'],'eye',1); e.col[:]=hexc('#7a6c60'); e.rough[:]=.16; e.metal[:]=0; e.mat='eye'; c=(e.v.min(0)+e.v.max(0))/2; r=np.hypot(e.v[:,1]-c[1],e.v[:,2]-c[2])/arm.KS*(1+9*(e.v[:,0]<c[0])); i=sst(3.5,3.1,r); up=(e.v[:,2]-c[2])/arm.KS; e.col=e.col*A(1.02,.93,.88)**(np.clip(r/5,0,1.5)[:,None]); ir=lerp(hexc('#3d2a1a'),hexc('#120c08'),sst(2.2,3.3,r)[:,None]); e.col=lerp(e.col,ir,i[:,None]); e.col=lerp(e.col,BLACK,sst(1.6,1.2,r)[:,None]); e.col=e.col*(1-.62*sst(-.6,2.6,up))[:,None]; out.append(e)
    # curls of dark hair at the forehead
    rg=np.random.default_rng(3); L=[]
    for i in range(46): x=rg.uniform(-17,17); y0=rg.uniform(34,44); f0=40-abs(x)*.5+rg.uniform(-2,4); a=rg.uniform(0,6.28); L.append(tube([P3(f0+3*np.cos(a+t*4)*(t>.3),x+t*4*np.sign(x or 1)+2.4*np.sin(a+t*4),y0+t*9) for t in np.linspace(0,1,6)],lambda t:(1.5*(1-t)**.5+.2)*arm.KS,40,8,bone='head',name='hair'))
    h=arm.merge(L); h.col[:]=hexc('#1c140f'); h.rough[:]=.55; h.metal[:]=0; h.mat='hair'; out.append(h); return out
g_=lambda x,w:np.exp(-(x/w)**2)
def subdiv(v,f):
    """Catmull-Clark once, all quads (triangles arrive as quads with a doubled last corner)"""
    n=len(v); nf=len(f); fp=v[f].mean(1); e=np.stack([f,np.roll(f,-1,1)],-1).reshape(-1,2); ok=e[:,0]!=e[:,1]; es=np.sort(e,1); fi=np.repeat(np.arange(nf),4); key=es[:,0]*n+es[:,1]; uq,inv,ct=np.unique(key[ok],return_inverse=True,return_counts=True); a,b=uq//n,uq%n; m=len(uq); sf=np.zeros((m,3)); np.add.at(sf,inv,fp[fi[ok]]); mid=(v[a]+v[b])/2; bd=ct==1; ep=np.where(bd[:,None],mid,(v[a]+v[b]+sf)/4*1.0); ep=np.where((ct>2)[:,None],mid,ep)
    Fs=np.zeros((n,3)); fc=np.zeros(n); np.add.at(Fs,f.ravel(),np.repeat(fp,4,0)); np.add.at(fc,f.ravel(),1); Rs=np.zeros((n,3)); rc=np.zeros(n); np.add.at(Rs,a,mid); np.add.at(Rs,b,mid); np.add.at(rc,a,1); np.add.at(rc,b,1); k=np.maximum(rc,3)[:,None]; vn=(Fs/np.maximum(fc,1)[:,None]+2*Rs/np.maximum(rc,1)[:,None]+(k-3)*v)/k
    Bs=np.zeros((n,3)); bc=np.zeros(n); np.add.at(Bs,a[bd],mid[bd]); np.add.at(Bs,b[bd],mid[bd]); np.add.at(bc,a[bd],1); np.add.at(bc,b[bd],1); o=bc>0; vn[o]=.5*v[o]+.5*Bs[o]/bc[o][:,None]
    ei=np.full(len(e),-1); ei[ok]=inv+n+nf; ei=ei.reshape(-1,4); Q=[]
    for j in range(4):
        x=ei[:,j]; y=ei[:,j-1]; y=np.where(y<0,ei[:,j-2],y); g=x>=0; Q.append(np.stack([f[:,j],x,np.arange(nf)+n,y],-1)[g])
    return np.r_[vn,fp,ep],np.concatenate(Q)
if __name__=='__main__': d=load(); print(d['v'].shape,d['mats'],[(d['M']==i).sum() for i in range(len(d['mats']))],d['v'].min(0),d['v'].max(0)); print({k:len(v) if hasattr(v,'__len__') else v for k,v in json.load(open(D+'vertex_indices.json')).items()}); print(json.load(open(D+'vertex_indices.json')).get('idx_to_landmark_verts'))
