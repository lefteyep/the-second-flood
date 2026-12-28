"""free view for judging: python drei.py OUT yaw el height zc [spp]"""
import sys,os; sys.path.insert(0,'/root/v/r'); sys.path.insert(0,'/root/v/s'); import pickle,bpy,varga as V,rend
bpy.ops.wm.read_factory_settings(use_empty=True); P=V.load()+pickle.load(open(f'{V.CACHE}/fell_{V.V}.pkl','rb')); rend.build(P,team=(.44,.20,.028)); rend.studio()
for a in sys.argv[1:]: o,y,e,h,z,x,w=a.split(','); rend.shot(o,float(y),z=float(z),h=float(h),el=float(e),res=(int(w),1100),tgt=(float(x),0.))
