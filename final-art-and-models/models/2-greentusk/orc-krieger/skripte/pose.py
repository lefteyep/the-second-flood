"""python pose.py out.png clip t yaw el [w h] : the sculpt in a pose, sun light"""
import sys,game_orc as g,rend,bpy
from flat import *
def posed(P,clip,t,W=None):
    A_=g.Moves(g.R).frame(clip,t).skin(); import egame; o=[]
    for p in P: w=egame.weights(p,g.R,g.special); T=np.einsum('nb,bij->nij',w,A_); o.append(p.copy(np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3]))
    return o
if __name__=='__main__':
    P=posed(g.make(1),sys.argv[2],float(sys.argv[3])); s,c=scene(P); a=[float(x) for x in sys.argv[4].split(',')]; e=np.radians(float(sys.argv[5])); L=[shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(40,0,330),900,900,.8) for y in a]
    im=Image.new('RGB',(720*len(L),720),(118,)*3); [im.paste(q,(720*i,0),q) for i,q in enumerate(L)]; im.save(sys.argv[1])
