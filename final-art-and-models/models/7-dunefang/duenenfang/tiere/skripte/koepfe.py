import sys; from bau import *; import kopf, szene as z
kind=sys.argv[1]; S=Sheet(.003,320,718 if kind=='wolf' else 678)
H=kopf.HeadFrame(S,(112,356) if kind=='wolf' else (140,360),28 if kind=='wolf' else 26,(-4,0,-24) if kind=='wolf' else (-6,0,-32),27 if kind=='wolf' else 30)
P,X,info=kopf.build(H,S,kind); F=Field(P,.0022,pad=.02); v,f=F.mesh(); c,r,_,_=kopf.paint(H,P,info,v,np.tile([.62,.45,.30],(len(v),1)))
z.reset((800,700),24); mt=z.mats(); [z.add(m,mt) for m in [M(v,f,c,r)]+[x for x,_ in X]]; z.light(); t=H([(40,0,0)])[0]
for i,d in enumerate(((0,3,0),(3,0,0),(2.4,1.6,.8))): z.cam(t,t+np.array(d),.62 if kind=='wolf' else .72); z.render(f'/root/w/t/h{i}.png')
from PIL import Image
o=Image.new('RGB',(2400,700),(128,)*3)
for i in range(3): a=Image.open(f'h{i}.png'); o.paste(a,(800*i,0),a)
o.save(f'k_{kind}.jpg')
