import numpy as np, glob, os, json
d=os.path.expanduser('/root/ict/ICT-FaceKit/FaceXModel/')
from concurrent.futures import ProcessPoolExecutor
def V(f):
    return np.array([l.split()[1:4] for l in open(f) if l.startswith('v ')],float)
if __name__=='__main__':
    L=open(d+'generic_neutral_mesh.obj').read().split('\n')
    v=np.array([l.split()[1:4] for l in L if l.startswith('v ')],float); vt=np.array([l.split()[1:3] for l in L if l.startswith('vt ')],float)
    F=[];T=[];M=[];m=0;mats=[]
    for l in L:
        if l.startswith('usemtl'): mats.append(l.split()[1]); m=len(mats)-1
        elif l.startswith('f '):
            p=[x.split('/') for x in l.split()[1:]]; a=[int(x[0])-1 for x in p]; t=[int(x[1])-1 for x in p]
            if len(a)==3: a.append(-1); t.append(-1)
            if len(a)>4: print('ngon',len(a)); 
            F.append(a[:4]);T.append(t[:4]);M.append(m)
    ex=sorted(os.path.basename(f)[:-4] for f in glob.glob(d+'*.obj') if 'identity' not in f and 'generic' not in f)
    fs=[d+f'identity{i:03d}.obj' for i in range(100)]+[d+e+'.obj' for e in ex]
    with ProcessPoolExecutor(4) as p: R=list(p.map(V,fs))
    ID=np.array(R[:100])-v; EX=np.array(R[100:])-v
    np.savez('ict.npz',v=v,vt=vt,F=np.array(F),T=np.array(T),M=np.array(M),mats=mats,ID=ID.astype(np.float32),EX=EX.astype(np.float32),ex=ex)
    print(v.min(0),v.max(0),len(F),mats,ex); print(ID.std((1,2))[:12])
    for i,n in enumerate(mats):
        s=np.array(M)==i; t=np.array(T)[s]; t=t[t>=0]; print(n,s.sum(),vt[t].min(0),vt[t].max(0))
