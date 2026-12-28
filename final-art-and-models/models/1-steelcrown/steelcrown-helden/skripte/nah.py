"""python3 nah.py k : how deep the coat goes into the weapon's shaft, clip by clip"""
import sys,json,struct,numpy as np,srig,bank
k=sys.argv[1]; N=srig.CFG[k]['name']; b=open(f'ex_{k}/{N}.fig','rb').read(); o=16
for l in range(4):
    n,t=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,ty,w in (('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',t*3,'<i4',3),('U',t*6,'<f4',2),('N',t*9,'<f4',3)): d[key]=np.frombuffer(b,ty,c,o).reshape(-1,w); o+=c*4
P=d['P']*A if 0 else d['P']*np.array([.01,-.01,.01]); J=d['J'].astype(int); W=d['W']/d['W'].sum(1,keepdims=True); NM=srig.names(k); it=NM.index('itemR'); cl=[i for i,x in enumerate(NM) if x[:1] in'ru' and len(x)==3 or x.startswith('cape')]; m=(np.isin(J,cl)*W).sum(1)>.5; P,J,W=P[m],J[m],W[m]
M=__import__('importlib').import_module(srig.CFG[k]['file']); from foot import FI; from ek import nrm,A
g=FI*A(1,-1,1); ax=nrm(A(*M.SWA)); f='/mnt/project-files/footmen/modelle/bewegungen/'+bank.B[k]+'.json'
for c in json.load(open(f))['clips']:
    r=[]
    for fr in range(0,c['frames'],max(1,c['frames']//24)):
        a=bank.mats(k,c['name'],fr); Q=np.einsum('nk,nkij,nj->ni',W,a[J][...,:3],P)+np.einsum('nk,nki->ni',W,a[J][...,3]); p=a[it][:,:3]@g+a[it][:,3]; u=a[it][:,:3]@ax; q=Q-p; s=q@u; dist=np.linalg.norm(q-s[:,None]*u,axis=1); on=(s>-M.GRIP*.01)&(s<(M.HL if k=='tam' else M.SL)*.01-M.GRIP*.01-.12); r.append((dist[on].min()*100 if on.any() else 99,fr))
    r=np.array(r); print(c['name'],'closest cm',r[:,0].min().round(1),'at',int(r[r[:,0].argmin(),1]),'share touching',(r[:,0]<2.3).mean().round(2),end=' | ')
