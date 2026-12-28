"""figio.py : read and write a .fig (all levels). Places in metres, +X forward, +Y left, Z up"""
import struct,numpy as np
S=np.array([1,-1,1],np.float32)
def read(fn):
    b=open(fn,'rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; L=[]
    for l in range(nl):
        n,k=struct.unpack_from('<II',b,o); o+=8; d={}
        for a,c,t in (('V',n,'<f4'),('J',n,'<f4'),('W',n,'<f4'),('F',k,'<i4'),('U',k*2,'<f4'),('N',k*3,'<f4')): d[a]=np.frombuffer(b,t,c*3,o).reshape(-1,3).copy(); o+=c*12
        d['V']=d['V']/100*S; d['U']=d['U'].reshape(-1,3,2); d['N']=d['N'].reshape(-1,3,3)*S; L.append(d)
    return dict(head=(m,nl,nb,nf),L=L,rest=b[o:])
def write(fn,g):
    with open(fn,'wb') as f:
        m,nl,nb,nf=g['head']; f.write(struct.pack('<4sIII',m,nl,nb,nf))
        for d in g['L']:
            f.write(struct.pack('<II',len(d['V']),len(d['F']))); f.write((d['V']*100*S).astype('<f4').tobytes())
            for a in 'JW': f.write(d[a].astype('<f4').tobytes())
            f.write(d['F'].astype('<i4').tobytes()); f.write(d['U'].astype('<f4').tobytes()); f.write((d['N']*S).astype('<f4').tobytes())
        f.write(g['rest'])
