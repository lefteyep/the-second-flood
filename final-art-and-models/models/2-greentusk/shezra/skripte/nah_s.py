import sys,os,pickle,shezra; sys.modules['orc_']=shezra
from flat import scene,shot; from PIL import Image
P=pickle.load(open(os.environ['PKL'],'rb')) if 'PKL' in os.environ else shezra.load(sys.argv[2].split(',')); s,c=scene(P,team=(.42,.060,.040)); W=[shot(s,c,eval(a.split('@')[0]),eval(a.split('@')[1]),700,700,float(a.split('@')[2])) for a in sys.argv[3:]]
o=Image.new('RGB',(sum(w.width for w in W),W[0].height),(118,)*3); x=0
for w in W: o.paste(w,(x,0),w); x+=w.width
o.save(sys.argv[1],quality=90)
