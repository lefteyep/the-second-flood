import pickle,feinschliff,numpy as np; from flat import *
P=feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb'))); P=[p for p in P if p.name!='cape']; s,c=scene(P); L=[]
for y,el,c0 in((35,35,(120,0,560)),(150,35,(-60,0,520)),(200,50,(-60,0,520))): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),c0,620,620,1.1))
im=Image.new('RGB',(2046,682),(118,)*3); [im.paste(q,(682*i,0),q) for i,q in enumerate(L)]; im.save('/root/w/ohne.png')
