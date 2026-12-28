"""python3 loecher.py tam|orv : last step before bau.sh. The bake drops faces that lie hidden in deep folds; when a knee spreads the folds they show as dark holes in coat, panels and cape.
Closes every small open loop of the long cloth pieces, coloured like the cloth beside it. Starts from .fig.zu (written at the first run after a new export or repair)."""
import struct,numpy as np,sys,collections,os,shutil,scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
k=sys.argv[1]; D=f'/root/w/ex_{k}'; f=f'{D}/'+('HE_WarPriest' if k=='tam' else 'HE_StormMage')+'.fig'; b=open(f,'rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16
K=(('P',3,'n','<f4'),('J',3,'n','<f4'),('W',3,'n','<f4'),('F',3,'k','<i4'),('U',6,'k','<f4'),('N',9,'k','<f4')); out=[struct.pack('<4sIII',m,nl,nb,nf)]
for l in range(nl):
    n,kf=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,t,ty in K: q=(n if t=='n' else kf)*c; d[key]=np.frombuffer(b,ty,q,o).reshape(-1,c).copy(); o+=q*4
    P,F=d['P'],d['F']; u,fi,inv=np.unique(np.round(P,2),axis=0,return_index=True,return_inverse=True); g=inv.ravel()[F]; ok=(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2]); idx=np.flatnonzero(ok); g=g[ok]
    H=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]; src=np.r_[idx,idx,idx]; key=np.sort(H,1)@np.array([len(u),1],np.int64); _,iv,cn=np.unique(key,return_inverse=True,return_counts=True); bd=cn[iv.ravel()]==1
    N_,lab=cc(sp.coo_matrix((np.ones(len(H)),(H[:,0],H[:,1])),(len(u),len(u))),directed=False); hi=np.full(N_,-1e9); lo=np.full(N_,1e9); np.maximum.at(hi,lab,u[:,2]); np.minimum.at(lo,lab,u[:,2]); long=(hi-lo)>60
    H,src=H[bd],src[bd]; s=long[lab[H[:,0]]]; H,src=H[s],src[s]; nx=collections.defaultdict(list); [nx[a].append((c_,i)) for (a,c_),i in zip(H.tolist(),src.tolist())]
    nP,nF,nU,nN,nJ,nW=[],[],[],[],[],[]; loops=0
    for a0 in list(nx):
        while nx[a0]:
            path=[(a0,None)]; a=a0; pos={a0:0}; 
            while nx[a]:
                c_,i=nx[a].pop(); path.append((c_,i)); a=c_
                if a in pos:                                    # closed: cut the loop out, go on with the rest
                    j=pos[a]; loop=path[j:]; path=path[:j+1]
                    for q_,_ in loop[1:-1]: pos.pop(q_,None)
                    v=[x for x,_ in loop[:-1]]; p=u[v]
                    if len(v)>=3 and np.ptp(p,axis=0).max()<25 and p[:,2].mean()>18:
                        loops+=1; w=fi[np.array(v)]; c0=p.mean(0); near=w[np.argmin(((p-c0)**2).sum(1))]; tri=len(v)==3
                        if not tri: ci=len(P)+len(nP); nP.append(c0); nJ.append(d['J'][near]); nW.append(d['W'][near])
                        for h,(x,(y,i_)) in enumerate(zip(v,loop[1:])):
                            if tri and h: break
                            uv=d['U'][i_].reshape(3,2).mean(0); no=d['N'][i_].reshape(3,3).mean(0); nF.append([w[1],w[0],w[2]] if tri else [fi[y],fi[x],ci]); nU.append(np.tile(uv,3)); nN.append(np.tile(no/max(np.linalg.norm(no),1e-6),3))
                else: pos[a]=len(path)-1
    if nF:
        if nP: d['P']=np.r_[P,np.array(nP,'<f4')]; d['J']=np.r_[d['J'],np.array(nJ,'<f4')]; d['W']=np.r_[d['W'],np.array(nW,'<f4')]
        d['F']=np.r_[F,np.array(nF,'<i4')]; d['U']=np.r_[d['U'],np.array(nU,'<f4')]; d['N']=np.r_[d['N'],np.array(nN,'<f4')]
    x=f'{D}/ohne_mass.npy'
    if l==0 and os.path.exists(x): z=np.load(x); np.save(x,np.r_[z[:len(F)],np.zeros(len(nF),bool)])
    print('level',l,'holes closed',loops,'new faces',len(nF)); out.append(struct.pack('<II',len(d['P']),len(d['F']))); out+=[d[q[0]].astype(q[3]).tobytes() for q in K]
shutil.copy(f,f+'.zu'); open(f,'wb').write(b''.join(out)+b[o:])
