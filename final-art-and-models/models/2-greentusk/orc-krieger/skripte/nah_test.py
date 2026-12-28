import pickle,feinschliff,numpy as np; from flat import *
P=feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb'))); s,c=scene(P); L=[]
for y,el in((20,20),(-30,35)): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(-300,0,640),900,900,2.6) if 0 else shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(225,0,470-170),340,340,2.6))
im=Image.new('RGB',(1768,884),(118,)*3); [im.paste(q,(884*i,0),q if q.mode=='RGBA' else None) for i,q in enumerate(L)]; im.save('/root/w/nah.png')
