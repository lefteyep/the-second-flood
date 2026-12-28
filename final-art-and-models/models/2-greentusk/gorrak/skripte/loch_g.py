"""loch_g.py : hair pieces that lie beside a glowing spot of the texture get one quiet dark hair texel (glow bleeds in the half-size picture)"""
import numpy as np
def loeschen(L,ordner,name):
    from PIL import Image; from scipy import ndimage as nd; Image.MAX_IMAGE_PIXELS=None
    O=np.array(Image.open(f'{ordner}/T_{name}_O.png'))[...,3]; H=O.shape[0]; g=nd.maximum_filter(O,9); F=L['F'].reshape(-1,3); Q=L['P'][F].mean(1); U=L['U'].reshape(-1,3,2).copy(); S=np.concatenate([U,U.mean(1,keepdims=True)],1); t=(S*H).astype(int).clip(0,H-1); hot=(g[t[...,1],t[...,0]]>6).any(1)
    z=Q[:,2]; C=np.array(Image.open(f'{ordner}/T_{name}_C.png')).astype(int); c=C[t[:,3,1],t[:,3,0]]; haar=(c[:,3]<30)&(z>172)&(np.ptp(c[:,:3],1)<16)&(c[:,:3].max(1)<95); m=(z>172)&hot&(c[:,3]<30); k=np.flatnonzero(haar&~hot&(c[:,:3].sum(1)>90)&(c[:,:3].sum(1)<130))[0]
    U[m]=U[k].mean(0); L=dict(L); L['U']=U.reshape(L['U'].shape); print('hair locks beside glow',int(m.sum()),'z',z.min(),z.max()); return L
