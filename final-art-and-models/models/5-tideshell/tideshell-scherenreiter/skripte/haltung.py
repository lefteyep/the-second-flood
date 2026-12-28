"""python haltung.py out.jpg clip:t[:yaw] ... : Haltungen als Blatt aus klein.pkl"""
import sys,pickle,bpy,rend,numpy as np,rbau as b
from PIL import Image,ImageDraw
K=pickle.load(open('klein.pkl','rb')); M=b.Moves(b.R); Q=[a.split(':') for a in sys.argv[2:]]; I=[]
class O: pass
def pose(c,t):
    A=M.frame(c,t).skin(); o=[]
    for q in K:
        T=np.einsum('nb,bij->nij',q['W'],A); p=O(); p.__dict__.update({k:v for k,v in q.items() if k!='W'}); p.v=np.einsum('nij,nj->ni',T[...,:3],q['v'])+T[...,3]; o.append(p)
    return o
for a in Q:
    c,t=a[0],float(a[1]); y=float(a[2]) if len(a)>2 else 60
    bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(pose(c,t),team=(.004,.135,.135)); rend.studio(); z,h=(1.9,6.6) if c.startswith('swept') else (1.45,5.0)
    rend.shot('out/_h.jpg',y,z,h,14,(750,600),tgt=(0,0)); i=Image.open('out/_h.jpg').convert('RGB'); ImageDraw.Draw(i).text((8,8),f'{c} {t}',fill=(255,255,255)); I.append(i.copy())
n=3; S=Image.new('RGB',(750*n,600*((len(I)+n-1)//n))); [S.paste(i,(750*(k%n),600*(k//n))) for k,i in enumerate(I)]; S.save(sys.argv[1],quality=88)
