"""python pose_w.py out.png : axe thrower's skeleton in test poses, flat colours"""
import sys,types; sys.modules['maler']=types.SimpleNamespace(paint=lambda P:P)
import os; os.environ.setdefault('V','1.05')
import game_werfer as g,rend,bpy,egame; from flat import *; from kit import V,yaw,pitch,roll,Pose
P=g.make(1); ov=[(p,egame.weights(p,g.R,g.special)) for p in P]; print(len(P),flush=True)
def pose(k):
    p=Pose(g.R)
    if k==1:   # wind up for the throw
        [p.turn(*a) for a in(('chest',yaw(-25)),('spine',pitch(-14)),('neck',pitch(-10)),('head',yaw(18)),('armR',pitch(-135)),('armR',roll(-20)),('foreR',pitch(-50)),('armL',pitch(-55)),('foreL',pitch(-20)),('jaw',pitch(14)),('capeA',pitch(8)))]
    if k==2:   # after the throw, stride
        [p.turn(*a) for a in(('chest',yaw(28)),('spine',pitch(12)),('neck',pitch(-22)),('armR',pitch(-70)),('foreR',pitch(-10)),('armL',pitch(30)),('thighL',pitch(-28)),('thighR',pitch(30)),('shinR',pitch(15)),('skirtF',pitch(-14)),('skirtB',pitch(10)),('capeB',pitch(12)))]
    if k==3:   # arms wide, roar
        [p.turn(*a) for a in(('spine',pitch(-22)),('neck',pitch(-16)),('jaw',pitch(20)),('armL',roll(65)),('armR',roll(-65)),('foreL',pitch(-35)),('foreR',pitch(-35)))]
    return p.skin()
L=[]
for k,y in((1,-50),(1,130),(2,-35),(2,60),(3,-15),(3,165)):
    A_=pose(k); o=[]
    for p,w in ov: T=np.einsum('nb,bij->nij',w,A_); o.append(p.copy(np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3]))
    s,c=scene(o); e=np.radians(18); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(40,0,380),700,700,.62)); print(k,flush=True)
im=Image.new('RGB',(2100,1400),(118,)*3); [im.paste(q.resize((700,700)),(700*(i%3),700*(i//3)),q.resize((700,700)) if q.mode=='RGBA' else None) for i,q in enumerate(L)]; im.save(sys.argv[1])
