"""python3 blatt.py tam|orv q [f,s,b] : rest pose beside the painted sheet, same scale. Top: sheet, bottom: model -> blatt_<k>.png; row outlines overlay -> um_<k>.png"""
import sys,os,importlib,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,gaussian_filter
S={'tam':dict(f='tamrin-modellblatt-b',top=36,bot=908,cx=(285,665,1031),H=195.),'orv':dict(f='orvell-modellblatt',top=40,bot=912,cx=(301,665,1052),H=195.)}
k,q=sys.argv[1:3]; c=S[k]; vs=(sys.argv[3] if len(sys.argv)>3 else 'f,s,b').split(','); I=Image.open(f'/root/w/bl/{c["f"]}.png').convert('RGB'); K=c['H']/(c['bot']-c['top']); w=500; h=930; cz=(c['bot']-h/2)*K
import tv,dreck; F=importlib.import_module(k); P=F.make(float(q),None,False); [(lambda w:setattr(p,'col',p.col*(1-w)+p.col*dreck.TINT*w))(dreck.dirt(p.v)[:,None]) for p in P if k=='tam' and p.name=='coat']; tv.setup(P); tv.bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.22
R=[];Z=float(os.environ.get('Z','2'))
for i,(v,yaw) in enumerate((('f',0),('s',90),('b',180))):
    if v not in vs: continue
    tv.V['B']=(yaw,0,0,cz,w*K,h*K); tv.shot('B',Z/K*1.0,f'/root/w/o_B{v}.png'); m=Image.open(f'/root/w/o_B{v}.png').convert('RGBA'); a=np.asarray(I.crop((c['cx'][i]-w//2,0,c['cx'][i]+w//2,h)).resize(m.size,3)); al=np.asarray(m)[...,3]>128
    b=Image.new('RGBA',m.size,(112,112,112,255)); b.alpha_composite(m); g=a.astype(float); bg=np.abs(gaussian_filter(g,(1.5,1.5,0))-np.median(g[:40],(0,1))).max(-1)>16; e=al&~binary_erosion(al,iterations=2); o=a.copy(); o[e]=(255,40,40); R.append((a,np.asarray(b.convert('RGB')),o))
    rows=[]
    for z in range(10,195,8):
        y=int((c['bot']-z/K)*m.height/h); f=lambda M:(lambda x:((x.min()-m.width/2)*K*w/m.width,(x.max()-m.width/2)*K*w/m.width) if len(x) else (0,0))(np.flatnonzero(M[y])); A_,B_=f(bg),f(al); rows.append(f'{z}: {A_[0]:.0f}/{B_[0]:.0f} {A_[1]:.0f}/{B_[1]:.0f}')
    print(v,'sheet/model left, right cm |',' | '.join(rows))
Image.fromarray(np.vstack([np.hstack([r[0] for r in R]),np.hstack([r[1] for r in R])])).save(f'blatt_{k}.png'); Image.fromarray(np.hstack([r[2] for r in R])).save(f'um_{k}.png')
