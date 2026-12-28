import pickle,feinschliff,egame,game_orc as g,numpy as np; from flat import *; from kit import pitch,yaw,Pose
P=pickle.load(open('/root/w/painted.pkl','rb')); P=feinschliff.fix(P); w=[(p,egame.weights(p,g.R,g.special)) for p in P]; L=[]
for y,el,m in((0,8,0),(-60,15,0),(-12,50,0),(20,10,1),(70,15,1),(150,40,1)):
    q=Pose(g.R)
    q.turn('neck',pitch(-16)); q.turn('head',pitch(-16))
    if m: q.turn('jaw',pitch(20)); q.turn('head',yaw(20))
    A_=q.skin(); o=[]
    for p,k in w: T=np.einsum('nb,bij->nij',k,A_); o.append(p.copy(np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3]))
    s,c=scene(o); e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(190,0,465),700,700,1.9))
im=Image.new('RGB',(2100,1400),(118,)*3); [im.paste(q,(700*(i%3),700*(i//3)),q if q.mode=='RGBA' else None) for i,q in enumerate(L)]; im.save('/root/w/kopf.png')
