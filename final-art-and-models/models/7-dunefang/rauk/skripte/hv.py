"""python hv.py OUT.jpg [clay] : head in the pose of the head sheet, front and left profile at the sheet's scale, sheet above, model below. HAIR=0 leaves the locks out"""
import sys,os,rauk,sicht,bpy,numpy as np,schnauze as sn; from sdr import *; from PIL import Image
clay='clay' in sys.argv; G=['head']+(['fur','scarf','pad','body'] if os.environ.get('HAIR','1')=='1' else []); P=sn.openj(rauk.load(G),float(os.environ.get('AUF','5')))
for p in P:
    L=(p.v/K-sn.EYE)@sn.T; p.v=L*K
    if hasattr(p,'nn') and p.nn is not None: p.nn=p.nn@sn.T
    if clay: p.col=np.full((len(p.v),3),.32); p.metal=np.zeros(len(p.v)); p.rough=np.full(len(p.v),.7); p.team=np.zeros(len(p.v)); p.glow=np.zeros(len(p.v))
s,c=sicht.scene(P); L=bpy.data.lights
if clay: L['l'].energy=3.6; L['l'].color=(1,1,1); L['r'].energy=4.; L['r'].color=(1,1,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.3
sh=Image.open('/mnt/project-files/footmen/bilder/v4/dune/paulo/koepfe-rauk.png').convert('RGB'); k=float(os.environ.get('Z','1.5')); o=[]
B=[('f',(1,0,0),(288-245,-8,288+245,552)),('s',(0,1,0),(515,-8,1005,552))]
if 'zoom' in sys.argv: B=[('f',(1,0,0),(288-120,230,288+120,530)),('s',(0,1,0),(530,230,770,530))]; k*=2
for n,d,b in B:
    w,h=b[2]-b[0],b[3]-b[1]; y=(b[1]+b[3])/2; cen=(0,(b[0]+b[2])/2-288,280-y) if n=='f' else (700-(b[0]+b[2])/2,0,280-y); a=sicht.shot(s,c,d,A(*cen)/sn.SC,w/sn.SC,h/sn.SC,sn.SC*k,f'/tmp/hv{os.getpid()}.png'); i=Image.new('RGB',(a.width,a.height*2),(112,110,109)); i.paste(a,(0,a.height),a); i.paste(sh.crop(b).resize(a.size,Image.LANCZOS),(0,0)); o.append(i)
if 'q' in sys.argv: a=sicht.shot(s,c,(1,.8,.15),A(0,0,-30)/1.,480/sn.SC,540/sn.SC,sn.SC*k*2 if False else sn.SC*k,f'/tmp/hv{os.getpid()}.png'); i=Image.new('RGB',(a.width,a.height*2),(112,110,109)); i.paste(a,(0,a.height),a); a=sicht.shot(s,c,(.64,.25,.77),A(0,0,-10),480/sn.SC,540/sn.SC,sn.SC*k,f'/tmp/hv{os.getpid()}.png'); i.paste(a,(0,0),a); o.append(i)
r=Image.new('RGB',(sum(i.width for i in o),max(i.height for i in o))); x=0
for i in o: r.paste(i,(x,0)); x+=i.width
r.save(sys.argv[1],quality=90)
