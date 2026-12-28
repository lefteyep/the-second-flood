import sys,shezra as orc; sys.modules['orc_']=orc
from flat import scene,shot; import pickle; from PIL import Image
P=pickle.load(open('shezra/crest.pkl','rb'))+pickle.load(open('shezra/hair.pkl','rb'))+pickle.load(open('shezra/head.pkl','rb')); s,c=scene(P,team=(.42,.06,.04)); W=[shot(s,c,(.02,1,0),(-40,0,670),260,240,3.6),shot(s,c,(.6,.7,.5),(-40,0,670),220,240,3.6)]
o=Image.new('RGB',(sum(w.width for w in W),W[0].height),(118,)*3); x=0
for w in W: o.paste(w,(x,0),w); x+=w.width
o.save('/tmp/p/km.jpg',quality=92)
