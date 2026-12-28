import pickle,feinschliff,numpy as np; from flat import *
P=feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb'))); s,c=scene(P); L=[]
for y,el,c0 in((170,40,(-20,-40,470)),(150,50,(-20,0,430)),(200,50,(-20,0,430))): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),c0,860,860,.8))
im=Image.new('RGB',(2064,688),(118,)*3); [im.paste(q,(688*i,0),q) for i,q in enumerate(L)]; im.save('/root/w/nah_h.png')
