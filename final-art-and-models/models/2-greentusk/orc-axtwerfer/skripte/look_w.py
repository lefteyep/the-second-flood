import pickle; from flat import *
P=pickle.load(open('/root/w/painted_w.pkl','rb')); s,c=scene(P); L=[]
for y,el,at,z in((0,5,(60,0,400),.62),(-70,15,(60,0,400),.62),(150,35,(60,0,400),.62),(0,3,(230,0,450),2.),(-60,10,(230,0,450),2.),(-15,50,(60,0,400),.62)): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),at,700,800,z))
im=Image.new('RGB',(2100,1600),(118,)*3); [im.paste(q,(700*(i%3),800*(i//3)),q if q.mode=='RGBA' else None) for i,q in enumerate(L)]; im.save('/root/w/lw.png')
