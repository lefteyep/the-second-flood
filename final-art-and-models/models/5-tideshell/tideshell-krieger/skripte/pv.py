"""python pv.py painted.pkl out.png dirs.. : quick look at painted parts without baking (no weapons), sheet scale"""
import sys,pickle,view,tide; from sd import *; from PIL import Image
P=[p for p in pickle.load(open(sys.argv[1],'rb')) if not str(p.bone).startswith('item')]
s,c=view.scene(P,spp=12); I=[]
for d in sys.argv[3:]: i=view.shot(s,c,[float(v) for v in d.split(',')],(0,0,855-490),420,780,1.3,'/tmp/pv.png'); b=Image.new('RGBA',i.size,(110,110,110,255)); b.alpha_composite(i); I.append(b.convert('RGB'))
m=Image.new('RGB',(sum(i.width for i in I),I[0].height)); x=0
for i in I: m.paste(i,(x,0)); x+=i.width
m.save(sys.argv[2])
