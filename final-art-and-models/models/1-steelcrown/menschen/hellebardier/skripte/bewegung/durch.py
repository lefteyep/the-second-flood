"""durch.py <mesh> <bank> ...: how much of thigh/shin sticks out in front of the coat (cloth panels) in ready/walk/run"""
import sys,json,numpy as np; from scipy.spatial import cKDTree
exec(open('dichth.py').read().split('for f in sys.argv')[0]); leg=np.isin(dom,[14,15,21,22]); coat=np.isin(dom,[8,9])
for f in sys.argv[2:]:
    B=load(f); o=[]
    for g in ('ready','ready2','ready3','walk','walk2','run','run2','idle'):
        r=[]
        for i in np.linspace(0,len(B[g])-1,5).astype(int):
            p=pts(B[g][i]); L,Cc=p[leg],p[coat]; L=L[L[:,1]>Cc[:,1].min()+.08]; ax=p[np.isin(dom,[1])].mean(0); n=0
            t=cKDTree(Cc); d,k=t.query(L); q=Cc[k]; rad=lambda x:np.hypot(x[:,0]-ax[0],x[:,2]-ax[2]); r.append(((rad(L)>rad(q)+.02)&(d<.15)).mean()*100)
        o.append(f'{g} {np.mean(r):.0f}%')
    print(f[-14:],' '.join(o))
