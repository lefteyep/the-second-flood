"""kan_nach.py : after spielfarbe.py: the bore of the cannon stays black and carries no team colour"""
import sys,numpy as np; from PIL import Image; import texkarte
D=sys.argv[1]; P,N,J,H=texkarte.map_(D+'/Cannon.fig',4096); r=np.hypot(P[...,1],P[...,2]-.906); i=(J==2)&(r<.106)&(P[...,0]>.1); m=i&(P[...,0]<P[i][:,0].max()-.05); print('bore',i.sum(),m.sum())
from scipy.ndimage import binary_dilation; m=binary_dilation(m,iterations=2)&((J==2)|~H)
C=np.asarray(Image.open(D+'/T_Cannon_C.png').convert('RGBA')).copy(); O=np.asarray(Image.open(D+'/T_Cannon_O.png').convert('RGBA')).copy(); C[m]=(10,8,7,0); O[m]=np.array([60,245,0,0],np.uint8); print('emission alpha outside',np.median(O[...,3]))
Image.fromarray(C).save(D+'/T_Cannon_C.png',compress_level=2); Image.fromarray(O).save(D+'/T_Cannon_O.png',compress_level=2)
