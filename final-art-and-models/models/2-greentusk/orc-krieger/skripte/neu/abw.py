import numpy as np,sys; from scipy.spatial import cKDTree
def load(b,i): return np.fromfile(f'{b}_{i}.p','<f4').reshape(-1,3),np.fromfile(f'{b}_{i}.i','<u4').reshape(-1,3)
def pts(P,F,n,r):
    T=P[F]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); k=r.choice(len(F),n,p=a/a.sum()); u=r.random((n,2)); s=u.sum(1)>1; u[s]=1-u[s]; T=T[k]; return T[:,0]+(T[:,1]-T[:,0])*u[:,:1]+(T[:,2]-T[:,0])*u[:,1:]
if __name__=='__main__':
    b,n=sys.argv[1],int(sys.argv[2]); r=np.random.default_rng(0); L=[load(b,i) for i in range(n)]; print('height',np.ptp(L[0][0][:,1])); A=pts(*L[0],1500000,r); TA=cKDTree(A)
    for i in range(1,n):
        B=pts(*L[i],1500000,r); d1=TA.query(B[:60000],workers=4)[0]; d2=cKDTree(B).query(A[:60000],workers=4)[0]
        for d,k in((d1,'low->hi'),(d2,'hi->low')): print(i,len(L[i][1]),k,'mean',(d.mean()*1000).round(2),'rms',(np.sqrt((d**2).mean())*1000).round(2),'p95 99 99.9 max',(np.percentile(d,[95,99,99.9,100])*1000).round(1))
