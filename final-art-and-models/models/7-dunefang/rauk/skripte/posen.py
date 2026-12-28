"""python posen.py out.jpg view clip:t ... : sculpt parts in trial poses"""
import sys,game_rauk as g,rauk,sicht,numpy as np,egame
from PIL import Image
P=rauk.load(None); m=g.Moves(g.R); W=[g.locks_w(p) if p.name in g.LOCK else egame.weights(p,g.R,g.special) for p in P]
W=[w/np.maximum(w.sum(1,keepdims=True),1e-9) for w in W]; ims=[]
for q in sys.argv[3:]:
    c,t=q.split(':'); M=m.frame(c,float(t)).skin(); Q=[]
    for p,w in zip(P,W):
        T=np.einsum('nb,bij->nij',w,M); r=p.copy(np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3])
        if hasattr(p,'nn'): r.nn=np.einsum('nij,nj->ni',T[...,:3],p.nn)
        Q.append(r)
    s,cam=sicht.scene(Q); d=sicht.VW[sys.argv[2]][0]; a=sicht.shot(s,cam,d,(20,0,330),760,820,.8,f'/tmp/po{sys.argv[2]}{q[:3]}{t}.png'); im=Image.new('RGB',a.size,(112,110,109)); im.paste(a,(0,0),a); ims.append(im)
o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[1],quality=88)
