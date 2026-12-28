import numpy as np; Z=np.load('/root/w/hof/aus/netz.npz'); mt=np.zeros(len(Z['P']),int); mt[Z['F'].ravel()]=np.repeat(Z['Mt'],3)
CL={'idle':(0,32),'walk':(32,32),'attack':(64,24),'attack2':(88,24),'cast':(112,24),'death':(136,24),'ready':(160,32)}
for c in list(CL)+['run']:
    A=Z['L'] if c=='run' else Z['M'][CL[c][0]:sum(CL[c])]; m=[]
    for a in A: v=np.einsum('nij,nj->ni',np.einsum('nk,nkij->nij',Z['w'],a[Z['J']]),np.c_[Z['P'],np.ones(len(Z['P']))]); m.append([v[mt==0,2].min(),v[(mt!=0)&(mt!=5),2].min(),v[mt==5,2].min()])
    m=np.array(m); print(c,'tiefster Punkt Koerper %.2f..%.2f'%(m[:,0].min(),m[:,0].max()),'Mantel %.2f'%m[:,1].min(),'Speer %.2f'%m[:,2].min(), 'Schleife %.4f'%np.abs(A[0]-A[-1]).max())
