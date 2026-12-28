"""python show.py out.jpg Q only|- yaw[:el[:z:h]],... [res]"""
import sys, time, numpy as np; t=time.time()
import maelis, ek, bpy, rend; from PIL import Image
out,q,only,vs=sys.argv[1:5]; R=int(sys.argv[5]) if len(sys.argv)>5 else 1000; only=None if only=='-' else only.split(',')
P=maelis.make(float(q),only,'sheet'); 
if 'bow' in sys.argv: a,b,X=maelis.bow(np.array([0,.95,1.15]),(0,0,1),(0,1,0)); maelis.bowstring(a,b,'itemL'); maelis.arrow(np.array([0,1.25,.6]),(0,0,1),'itemR'); P=maelis.parts
print('parts',len(P),'faces',sum(len(p.f) for p in P),round(time.time()-t,1))
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P,team=(.0140,.0365,.0232)); rend.studio(); T=[]
for i,v in enumerate(vs.split(',')):
    a=[float(x) for x in v.split(':')]; yaw=a[0]; el=a[1] if len(a)>1 else 2; z,h=(a[2],a[3]) if len(a)>3 else (1.05,2.3); y=a[4] if len(a)>4 else 0
    w=int(R*(.62 if h>1.5 else 1.)); f=f'/tmp/s_{i}.jpg'; rend.shot(f,yaw,z,h,el,(w,R),tgt=(0,y)); T.append(Image.open(f).copy())
X=Image.new('RGB',(sum(t.width for t in T),R)); x=0
for t_ in T: X.paste(t_,(x,0)); x+=t_.width
X.save(out,quality=90); print(round(time.time()-t,1))
