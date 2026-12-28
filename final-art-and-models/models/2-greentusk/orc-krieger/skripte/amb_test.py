import pickle,feinschliff,rend,bpy; from flat import *
P=pickle.load(open('/root/w/painted.pkl','rb')); P=feinschliff.fix(P); s,c=scene(P); L=[]
for y,el in((-30,50),(-75,20),(-120,45)): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(40,-60,470),700,800,1.3))
im=Image.new('RGB',(2100,800),(118,)*3); [im.paste(q,(700*i,0),q if q.mode=='RGBA' else None) for i,q in enumerate(L)]; im.save('/root/w/amb.png')
