import sys,shezra as orc; sys.modules['orc_']=orc
from flat import scene,shot; import pickle; from PIL import Image
P=pickle.load(open('shezra/glaive.pkl','rb')); s,c=scene(P,team=(.42,.06,.04)); W=[shot(s,c,(.02,0,1),(312,-100,231),150,240,4.6),shot(s,c,(.5,.35,.8),(312,-100,231),150,240,4.6),shot(s,c,(.02,0,1),(85,-100,231),130,640,1.8)]
o=Image.new('RGB',(sum(w.width for w in W),max(w.height for w in W)),(118,)*3); x=0
for w in W: o.paste(w,(x,0),w); x+=w.width
o.save('/tmp/p/gl.jpg',quality=92); print(o.size)
