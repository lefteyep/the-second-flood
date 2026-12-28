"""python bild.py out.jpg [parts]: clay/colour views front, side, back, 3/4, head close"""
import sys,os,shezra as orc,numpy as np
sys.modules['orc_']=orc
import flat; from flat import scene,shot; from sd import A; from PIL import Image
import pickle; P=pickle.load(open(os.environ['PKL'],'rb')) if 'PKL' in os.environ else orc.load(sys.argv[2:] or None)
TEAM=(.42,.060,.040)
s,c=scene(P,team=TEAM); sc=float(os.environ.get('SC','1')); W=[]
if os.environ.get('KOPF'): W=[shot(s,c,d,(20,0,592),230,240,3.) for d in((1,0,0),(.75,.66,-.05),(0,1,0))]
elif os.environ.get('CAM'): W=[shot(s,c,d,(0,0,370),620,800,sc) for d in((.643,0,.766),(.455,.455,.766),(-.643,0,.766))]
else: W=[shot(s,c,d,(-10,0,390),w,820,sc) for d,w in(((1,0,0),400),((.7,.7,0),440),((0,1,0),440),((-1,0,0),400))]
o=Image.new('RGB',(sum(w.width for w in W),W[0].height),(118,)*3); x=0
for w in W: o.paste(w,(x,0),w); x+=w.width
o.save(sys.argv[1],quality=92)
