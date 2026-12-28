import pickle,numpy as np,rbau as b
from scipy.spatial import cKDTree
K=pickle.load(open('klein.pkl','rb')); M=b.Moves(b.R); ix=b.IX
def grp(n): 
    s=[ix[i] for i in n]; o=[(q['v'],q['W']) for q in K if q['W'][:,s].sum(1).mean()>.9]; return np.concatenate([v for v,_ in o]),np.concatenate([w for _,w in o])
G={'lanze':grp(['lance']),'schere':grp(['armR','wristR','clawR','pinchR']),'mann':grp([n for n in ix if n[0]=='m' and n not in('mcapeA','mcapeB','mhandR','mhandL')]),'klein':grp(['armL','wristL','clawL','pinchL']),'panzer':grp(['hips'])}
print({k:len(v[0]) for k,v in G.items()})
def P(g,A): v,w=G[g]; T=np.einsum('nb,bij->nij',w,A); return np.einsum('nij,nj->ni',T[...,:3],v)+T[...,3]
for c,(a,n) in b.kit.CLIPS.items():
    m={}
    for t in np.linspace(0,1,17):
        A=M.frame(c,t).skin(); L=P('lanze',A); S=cKDTree(P('schere',A)); d=S.query(L)[0].min(); m.setdefault('Lanze-Schere',[]).append(d)
        m.setdefault('Lanze-Panzer',[]).append(cKDTree(P('panzer',A)).query(L)[0].min()); m.setdefault('Schere-Boden',[]).append(P('schere',A)[:,2].min()); m.setdefault('klein-Boden',[]).append(P('klein',A)[:,2].min()); m.setdefault('Lanze-Boden',[]).append(L[:,2].min())
    print(c,{k:(round(float(min(v)),3),round(float(np.argmin(v)/16),2)) for k,v in m.items()})
