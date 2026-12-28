"""clay pictures: python ton.py out.jpg view[:scale] ... ; grey, no textures, key front left, fill right, rim behind (Paulo's tips 5 and 6). NOFUR=1 leaves the locks out"""
import sys,os,rauk,sicht,numpy as np,bpy; from sdr import *; from PIL import Image
P=rauk.load([k for k in rauk.GROUPS if not(os.environ.get('NOFUR') and k=='fur')])
for p in P: p.col=np.full((len(p.v),3),.32); p.metal=np.zeros(len(p.v)); p.rough=np.full(len(p.v),.75); p.team=np.zeros(len(p.v)); p.glow=np.zeros(len(p.v))
s,c=sicht.scene(P); L=bpy.data.lights; L['l'].energy=3.6; L['l'].color=(1,1,1); L['r'].energy=4.5; L['r'].color=(1,1,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.3; ims=[]
for q in sys.argv[2:]:
    v,k=(q.split(':')+['1'])[:2]; d,cen,w,h,_=sicht.VW[v]; a=sicht.shot(s,c,d,cen,w,h,float(k),f'/tmp/ton{v}{os.getpid()}.png'); i=Image.new('RGB',a.size,(112,110,109)); i.paste(a,(0,0),a); ims.append(i)
o=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),(112,110,109)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[1],quality=90)
