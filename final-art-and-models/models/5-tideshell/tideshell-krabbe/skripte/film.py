"""python film.py OUT.jpg yaw el clip:t clip:t ... : Bilderstreifen der Bewegungen (Teile starr je Gelenk)"""
import sys,os,pickle,bau,rend,bpy,numpy as np
from PIL import Image
P=pickle.load(open('teile_klein.pkl','rb')); M=bau.Moves(bau.R); ix=bau.R.names.index; out,yaw,el=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); ims=[]
bpy.ops.wm.read_factory_settings(use_empty=True)
for n,a in enumerate(sys.argv[4:]):
    c,t=a.split(':'); A=M.frame(c,float(t)).skin(); L=[]
    for p in P: T=A[ix(p.bone)]; L.append(p.copy(p.v@T[:3,:3].T+T[:3,3]))
    for o in [o for o in bpy.data.objects if o.name.startswith('fig')]: bpy.data.objects.remove(o)
    rend.build(L,team=(.004,.135,.135)); n==0 and rend.studio(); f=f'f/{n}.jpg'; rend.shot(f,yaw,1.8,6.2,el,(700,560),8,(.4,0)); ims.append(Image.open(f).copy())
w,h=ims[0].size; k=min(4,len(ims)); o=Image.new('RGB',(w*k,h*((len(ims)+k-1)//k)))
for n,i in enumerate(ims): o.paste(i,(n%k*w,n//k*h))
o.save(out,quality=88)
