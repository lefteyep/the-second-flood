import maelis, ek, bpy, rend, numpy as np, sys
from PIL import Image
ek.Q=.5; maelis.parts.clear(); maelis.staff(np.array([0,0,1.2]),(0,0,1),(0,1,0)); bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(maelis.parts); rend.studio(.17); T=[]
for i,(y,z,h,w) in enumerate(((0,1.18,2.5,130),(0,2.02,.9,400),(120,2.02,.9,400),(0,1.2,.5,250))): f=f'/tmp/t_{i}.jpg'; rend.shot(f,y,z,h,1,(w,900)); T.append(Image.open(f).copy())
X=Image.new('RGB',(sum(t.width for t in T),900)); x=0
for t in T: X.paste(t,(x,0)); x+=t.width
X.save('d.jpg',quality=92)
