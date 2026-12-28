"""python view.py PKL PREFIX views [share of wool] : Cycles pictures"""
import sys,time,numpy as np,pickle,look,ox
from base import *
O=pickle.load(open(sys.argv[1],'rb')); sh=float(sys.argv[4]) if len(sys.argv)>4 else 1.; look.clear(); z=np.load('/root/w/strips.npz'); M=look.mat('a'); r=2 if sh<1 else 1; im=look.image('s',z['c'][::r,::r]); MF=look.mat('f',tex=im,vc=False,rough=.62,nor=look.image('n',z['n'][::r,::r],False),nstr=.8)
for p in O['parts']: me=look.me_(p['n'],p['v'],p['f']); look.attr(me,'C',p['C']); look.attr(me,'M',p['M']*[1,1,1]); me.materials.append(M); look.ob(me)
rg=np.random.default_rng(1)
for g in O['wool']:
    if sh<1: k=rg.random(len(g['G']))<sh; g=dict(g,G=g['G'][k],N=g['N'][k],w=np.asarray(g['w'])[k]*sh**-.5,col=np.asarray(g['col'])[k])
    v,f,uv,N,_=ox.ribs(g,rg); me=look.me_(g['n'],v,f,uv,N); me.materials.append(MF); look.ob(me)
look.light(); H=O['parts'][0]['v'][:,2].max(); c=(0,0,1.55); V=dict(s=(90,0,c,3.3),f=(0,0,c,3.3),b=(180,0,c,3.3),q=(35,50,(0,0,1.4),3.4),h=(28,4,(1.15,0,1.35),1.5),t=(60,14,(-.4,0,2.3),2.0),o=(90,89,(-.1,0,1.4),3.0))
for k in sys.argv[3]: y,p,c,h=V[k]; look.shot(f'/root/w/out/{sys.argv[2]}_{k}.jpg',y,p,c,height=h,res=(760,760),spp=10,sun=(-.6,.85))
