"""fetzen.py <in.fig> <out.fig> <Name> <texture dir> [amp=.08] : tears the lower edge of the long team-cloth sheets into points and notches, on all levels. The cloth is pushed up along itself, weights and texture places stay"""
import sys,numpy as np,figio; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree
a,b,n,d=sys.argv[1:5]; A=float(sys.argv[5]) if len(sys.argv)>5 else .08; g=figio.read(a); C=np.asarray(Image.open(f'{d}/T_{n}_C.png').convert('RGBA')); O=np.asarray(Image.open(f'{d}/T_{n}_O.png').convert('RGBA')); S=C.shape[0]
L=g['L'][0]; V,F=L['V'],L['F']; q,inv=np.unique(np.round(V,5),axis=0,return_inverse=True); inv=inv.ravel(); f=inv[F]; k,lab=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(q),)*2),directed=False); lv=lab[inv]; fl=lab[f[:,0]]
ix=(np.clip(L['U'].mean(1),0,.9999)*S).astype(int); tm=C[ix[:,1],ix[:,0],3]/255; me=O[ix[:,1],ix[:,0],2]/255; nt=np.bincount(fl,minlength=k); T=np.bincount(fl,tm,k)/np.maximum(nt,1); M=np.bincount(fl,me,k)/np.maximum(nt,1); sheets=[]
for i in np.flatnonzero((nt>5000)&(T>.7)&(M<.06)):
    p=q[lab==i]
    if p[:,2].min()<.75 and np.ptp(p[:,2])>.4: sheets.append(i)
print(n,'sheets',len(sheets)); tree=cKDTree(V); r=np.random.default_rng(11); per={}
for i in sheets:
    p=q[lab==i]; y0,y1=p[:,1].min(),p[:,1].max(); E=np.linspace(y0,y1,15); zb=np.array([p[(p[:,1]>=u-.012)&(p[:,1]<=v+.012),2].min() for u,v in zip(E[:-1],E[1:])]); yc=(E[:-1]+E[1:])/2; K=[]; y=y0
    while y<y1:
        K.append((y,r.uniform(0,.18)*A)); y+=r.uniform(.016,.030); K.append((y,(r.uniform(.55,1.) if r.random()>.22 else r.uniform(1.4,1.9))*A)); y+=r.uniform(.012,.026)
    K.append((y,0)); per[i]=(yc,zb,np.array(K))
for l,D in enumerate(g['L']):
    v=D['V']; w=lv if l==0 else lv[tree.query(v)[1]]; near=np.ones(len(v),bool) if l==0 else tree.query(v)[0]<.03; mv=0
    for i in sheets:
        s=np.flatnonzero((w==i)&near); yc,zb,K=per[i]; h=v[s,2]-np.interp(v[s,1],yc,zb); c=np.interp(v[s,1],K[:,0],K[:,1]); H=max(.34,2.6*A); t=np.clip(1-h/H,0,1); v[s,2]+=c*t**1.4; mv=max(mv,(c*t).max(initial=0))
    print(l,'largest notch %.3f'%mv)
figio.write(b,g)
