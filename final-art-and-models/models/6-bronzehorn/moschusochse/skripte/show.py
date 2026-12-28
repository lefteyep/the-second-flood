import sys,time,numpy as np,pickle,look,ox
from base import *
t=time.time(); dens=float(sys.argv[1]) if len(sys.argv)>1 else 1.; O=ox.build(dens); pickle.dump(O,open('/root/w/ox.pkl','wb'),4); look.clear(); z=np.load('/root/w/strips.npz'); M=look.mat('a'); im=look.image('s',z['c']); MF=look.mat('f',tex=im,vc=False,rough=.62,nor=look.image('n',z['n'],False),nstr=.8)
for p in O['parts']: me=look.me_(p['n'],p['v'],p['f']); look.attr(me,'C',p['C']); look.attr(me,'M',p['M']); me.materials.append(M); look.ob(me)
rg=np.random.default_rng(1); n=0
for g in O['wool']: v,f,uv,N,_=ox.ribs(g,rg); me=look.me_(g['n'],v,f,uv,N); me.materials.append(MF); look.ob(me); n+=len(f)
print('hair triangles',n,'seat',O['seat'],round(time.time()-t,1)); look.light()
V=dict(s=(90,0,(.12,0,1.05),3.0),f=(0,0,(0,0,1.05),2.35),b=(180,0,(0,0,1.05),2.35),q=(35,50,(0,0,.95),2.6),o=(0,72,(.25,0,1.2),2.9),h=(25,3,(1.1,0,1.10),1.2))
for k in (sys.argv[2] if len(sys.argv)>2 else 'sfqh'): y,p,c,h=V[k]; look.shot(f'/root/w/out/b_{k}.png',y,p,c,height=h,res=(860,800),spp=16,sun=(-.6,.85)); print(k,round(time.time()-t,1))
