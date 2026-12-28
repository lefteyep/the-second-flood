"""klinge.py <in.fig> <out.fig> <width> <length> : makes the blade (joint itemR, 20) wider and longer beyond the guard, on all levels; grip and guard stay. A blade under 7 cm vanishes from the battle camera"""
import struct,sys,numpy as np
b=bytearray(open(sys.argv[1],'rb').read()); wi,le=map(float,sys.argv[3:5]); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; A=None
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; t=lambda c,at:np.frombuffer(b,'<f4',c,at)
    V=t(n*3,o).reshape(-1,3).copy(); J=t(n*3,o+n*12).reshape(-1,3); W=t(n*3,o+n*24).reshape(-1,3); i=J[np.arange(n),W.argmax(1)].astype(int)==20; q=V[i]
    if A is None:
        c=q.mean(0); w,U=np.linalg.eigh((q-c).T@(q-c)); ax=U[:,2]; wd=U[:,1]; a=(q-c)@ax; h=J[np.arange(n),W.argmax(1)].astype(int)==19
        if np.median((V[h]-c)@ax)>0: ax=-ax; a=-a
        s=np.abs((q-c)@wd); g=a[s>.8*s.max()].mean(); A=(c,ax,wd,g+1.6); print('guard at',g,'half width',s.max(),'blade to',a.max()); mid=np.median(((q-c)@wd)[a>g+5]); A+=(mid,)
    c,ax,wd,g,mid=A; a=(q-c)@ax; x=(q-c)@wd-mid; r=np.clip((a-g)/2.,0,1)
    V[i]=q+np.outer(x*(wi-1)*r,wd)+np.outer(np.maximum(a-g,0)*(le-1),ax); b[o:o+n*12]=V.astype('<f4').tobytes(); print(l,i.sum(),'widest blade',np.abs(x*(1+(wi-1)*r))[a>g+4].max()); o+=n*36+k*12+k*24+k*36
open(sys.argv[2],'wb').write(b)
