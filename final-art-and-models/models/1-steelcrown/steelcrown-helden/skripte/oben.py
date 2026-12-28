"""python3 oben.py tam|orv q z0 z1 [px per cm] [f,s,b]: part of the figure beside the sheet, enlarged"""
import sys,importlib,numpy as np; from PIL import Image; import tv
from tuch import K
S={'tam':('tamrin-modellblatt-b',908,(285,665,1031)),'orv':('orvell-modellblatt',912,(301,665,1052))}
k=sys.argv[1]; F=importlib.import_module(k); P=F.make(float(sys.argv[2]),None,False); tv.setup(P); tv.bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.22
z0,z1=map(float,sys.argv[3:5]); S_=float(sys.argv[5]) if len(sys.argv)>5 else 7.; W=108; f,bot,cx=S[k]; I=Image.open(f'bl/{f}.png').convert('RGB'); T=[]; vs=sys.argv[6].split(',') if len(sys.argv)>6 else 'fsb'
for i,(v,yaw) in enumerate((('f',0),('s',90),('b',180))):
    if v not in vs: continue
    w=W if v!='s' else 70; tv.V['B']=(yaw,0,0,(z0+z1)/2,w,z1-z0); tv.shot('B',S_,f'o_O{v}.png'); m=Image.open(f'o_O{v}.png').convert('RGBA'); b=Image.new('RGBA',m.size,(112,112,112,255)); b.alpha_composite(m); a=I.crop((int(cx[i]-w/2/K),int(bot-z1/K),int(cx[i]+w/2/K),int(bot-z0/K))).resize(m.size,3); T.append(np.vstack([np.asarray(a),np.asarray(b.convert('RGB'))]))
Image.fromarray(np.hstack(T)).save('oben.png')
