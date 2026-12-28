"""python angleich.py <dir> <name> [factor .8] : bare steel as calm, warm and dark as on the crossbowman and the knight. Source: vor_angleich_C.png"""
import sys,numpy as np; from PIL import Image
D,n=sys.argv[1:3]; k=float(sys.argv[3]) if len(sys.argv)>3 else .8; C=np.asarray(Image.open(f'{D}/vor_angleich_C.png').convert('RGBA')).astype(np.float32)/255; O=np.asarray(Image.open(f'{D}/T_{n}_O.png').convert('RGBA')).astype(np.float32)/255
c=C[...,:3]**2.2; l=c@np.array([.2126,.7152,.0722]); m=(np.clip((O[...,2]-.15)/.2,0,1)*(1-C[...,3]))[...,None]; med=np.median(l[m[...,0]>.9]); print('steel before',med)
g=(k*np.maximum(l,1e-4)**.85*med**.15/np.maximum(l,1e-4))[...,None]*np.array([1.05,.98,.87]); q=c*(1-m)+c*g*m; Image.fromarray((np.dstack([q.clip(0,1)**(1/2.2),C[...,3]])*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png')
