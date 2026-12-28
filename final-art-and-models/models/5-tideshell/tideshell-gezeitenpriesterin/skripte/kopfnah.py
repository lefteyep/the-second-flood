import sys,pickle,bpy,rend; bpy.ops.wm.read_factory_settings(use_empty=True)
from PIL import Image
import numpy as np
D=sys.argv[1] if len(sys.argv)>1 else 'gemalt.pkl'; P=[p for p in pickle.load(open(D,'rb')) if p.v[:,2].max()>1.25 and p.name not in('stab','auster','rock','wasser')]; rend.build(P,team=(.003,.105,.09)); rend.studio()
for n,y in(('a',8),('b',90),('c',40)): rend.shot(f'out/n_{n}.jpg',y,1.62,.62,4,(560,640))
S=Image.new('RGB',(1680+1100,640)); [S.paste(Image.open(f'out/n_{n}.jpg'),(i*560,0)) for i,n in enumerate('abc')]; S.paste(Image.open('out/kopf_blatt.jpg').resize((1100,564)),(1680,0)); S.save('out/nah.jpg',quality=90)
