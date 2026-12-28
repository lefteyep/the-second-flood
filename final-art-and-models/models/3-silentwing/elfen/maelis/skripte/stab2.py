import sys,numpy as np,maelis,ek,bpy,rend
ek.Q=.5; maelis.parts.clear(); maelis.staff(np.array([0,0,1.2]),np.array([0,0,1.]),(0,1,0)); P=[p for p in maelis.parts]
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); rend.studio(); rend.shot('/tmp/st.jpg',20,2.05,.8,10,(450,900))
