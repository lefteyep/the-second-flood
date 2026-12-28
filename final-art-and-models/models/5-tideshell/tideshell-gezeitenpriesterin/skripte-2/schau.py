"""python schau.py out.jpg : schneller Blick auf gemalt.pkl, vier Ansichten"""
import sys,pickle,bpy,rend; bpy.ops.wm.read_factory_settings(use_empty=True)
from PIL import Image
P=[p for p in pickle.load(open('gemalt.pkl','rb')) if p.v[:,2].max()>.95]; rend.build(P,team=(.003,.105,.09)); rend.studio(); V=[('h',180,1.55,1.35,2),('r',35,1.55,1.25,8),('k',8,1.55,.75,4),('o',20,1.55,1.4,50)]
S=Image.new('RGB',(2800,700))
for i,(n,y,z,w,e) in enumerate(V): rend.shot('out/z.jpg',y,z,w,e,(700,700),tgt=(0,0)) if n!='k' else rend.shot('out/z.jpg',y,z,w,e,(700,700)); S.paste(Image.open('out/z.jpg'),(i*700,0))
S.save(sys.argv[1],quality=88)
