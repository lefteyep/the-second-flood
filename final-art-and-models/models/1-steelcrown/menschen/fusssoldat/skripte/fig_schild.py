"""fig_schild.py <in.fig> <out.fig> <factor> : makes the shield (joint itemL, 13) larger around its grip, on all levels"""
import struct,sys,numpy as np
b=bytearray(open(sys.argv[1],'rb').read()); s=float(sys.argv[3]); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; g=None
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; t=lambda c,at:np.frombuffer(b,'<f4',c,at)
    V=t(n*3,o).reshape(-1,3).copy(); J=t(n*3,o+n*12).reshape(-1,3); W=t(n*3,o+n*24).reshape(-1,3); i=J[np.arange(n),W.argmax(1)].astype(int)==13
    if g is None: h=J[np.arange(n),W.argmax(1)].astype(int)==12; g=V[h].mean(0); print('grip',g,'shield from',V[i].min(0),'to',V[i].max(0))
    V[i]=g+(V[i]-g)*s; b[o:o+n*12]=V.astype('<f4').tobytes(); print(l,i.sum(),'lowest now',V[i][:,2].min()); o+=n*36+k*12+k*24+k*36
open(sys.argv[2],'wb').write(b)
