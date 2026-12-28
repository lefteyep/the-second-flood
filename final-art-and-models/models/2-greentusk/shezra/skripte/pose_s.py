"""python pose_s.py out.jpg clip yaw:el[:w[:cx,cy,cz]] ... : painted figure in a pose; REF=1 puts the menu painting above"""
import sys,os,game_shezra as g,egame; from flat import *
def posed(P,clip,t=0.):
    A_=g.Moves(g.R).frame(clip,t).skin(); o=[]
    for p in P: W=egame.weights(p,g.R,g.special); T=np.einsum('nb,bij->nij',W,A_); q=p.copy(np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3]); o.append(q)
    return o
if __name__=='__main__':
    P=posed(g.make(1),sys.argv[2]); s,c=scene(P,team=(.30,.036,.024)); L=[]; import bpy; bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=.42; bpy.data.lights['l'].energy=4.2; bpy.data.lights['l'].angle=.12; h=900
    for a in sys.argv[3:]:
        q=a.split(':'); y,e=np.radians(float(q[0])),np.radians(float(q[1])); w_=float(q[2]) if len(q)>2 else 620; ce=[float(x) for x in q[3].split(',')] if len(q)>3 else (10,0,380); L.append(shot(s,c,(np.cos(y)*np.cos(e),np.sin(y)*np.cos(e),np.sin(e)),ce,w_,w_*1.4,h/1.4/w_))
    im=Image.new('RGB',(sum(q.width for q in L),h),(118,)*3); x=0
    for q in L: im.paste(q,(x,0),q); x+=q.width
    if os.environ.get('REF'): r=Image.open('/root/w/ref/shez.png').convert('RGB').resize((643,900),3); o=Image.new('RGB',(im.width+643,900)); o.paste(r,(0,0)); o.paste(im,(643,0)); im=o
    im.save(sys.argv[1],quality=92)
