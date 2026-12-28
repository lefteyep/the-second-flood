import sys; sys.path.insert(0,'/root/w/bau'); import re,numpy as np; from PIL import Image
R=eval(re.search(r'RECT=(dict\(.*?\)\))',open('/root/w/bau/tex.py').read(),re.S).group(1)); T=np.load('/root/w/bau/tex.npz')
for k,n,q in (('C','c',88),('N','n',86),('X','x',84)):
    a=T[k].copy()
    if k=='X': pass
    if k=='C':  # the arena's cloth shader darkens and greys: undo it here
        l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); y=(l*[.3,.6,.1]).sum(-1,keepdims=True); l=np.clip(y+(l-y)*1.22,0,None)/.66; t=(T['X'][...,2:]>.02)&(T['X'][...,2:]<.476); w=np.clip(T['X'][...,2:]/.45,0,1)*t; l=l*(1-w)+np.clip(y*2.5,0,.6)*w; x0,y0,W,H=2048,1024,1024,1024; s_=l[y0+int(.25*H):y0+H,x0:x0+int(.25*W)]; s_*=np.array([1.38,1.09,.63]); b_=l[y0:y0+int(.25*H),x0:x0+int(.5875*W)]; b_*=np.where(t[y0:y0+int(.25*H),x0:x0+int(.5875*W)],.58,1.)
        for nm in ('A','B','C','banner','pennant'):      # the newest game light turns pale cream white: warm it
            if nm in R: x,y_,w_,h_=[int(v) for v in R[nm]]; q_=l[y_:y_+h_,x:x+w_]; yy=(q_*[.3,.6,.1]).sum(-1,keepdims=True); k_=np.clip((yy-.14)/.12,0,1)*(1-w[y_:y_+h_,x:x+w_]); q_*=1-k_*(1-np.array([1.02,.83,.54]))
        a=np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-8)**(1/2.4)-.055)
    Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f'/root/w/g1/game/assets/arena/bronzehorn_{n}.webp',quality=q,method=2)
