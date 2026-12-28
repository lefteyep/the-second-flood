"""python3 mal.py tam|orv q : the hero in the pose of the painting, painting above / beside at the same scale -> /root/w/mal_<k>.png"""
import sys,os,numpy as np,importlib,srig,tv
from kit import Pose,yaw,pitch,roll
from foot import SH,EL,WR,FI
from ek import A,nrm
from scipy.spatial.transform import Rotation as Ro
k,q=sys.argv[1:3]; F=importlib.import_module(k); N=srig.names(k); r=srig.rig(k); a=np.asarray(srig.skirts(Pose(r)).skin())[:,:3].copy()
def fr(u,v): u=nrm(u); w=nrm(np.cross(u,v)); return np.stack([u,np.cross(w,u),w],1)
def put(b,R,p0,p1): a[N.index(b)]=np.c_[R,p1-R@p0]
def arm(s,T,axis,up,pole):
    """hand s (+1 left) with the fist middle at T, fist axis (rest) turned to `up`"""
    m=A(1,s,1); sh,el,wr,fi=SH*m,EL*m,WR*m,FI*m; l1,l2=np.linalg.norm(el-sh),np.linalg.norm(wr-el); W=T-A(.06,0,0)
    for _ in range(30):
        d=W-sh; L=min(np.linalg.norm(d),l1+l2-.004); e=nrm(d); x=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-x*x,0)); p=nrm(pole-e*(pole@e)); E=sh+e*x+p*h; f=nrm(sh+e*L-E); R=fr(up,f)@fr(axis,nrm(wr-el)).T; W=T-R@(fi-wr)
    n='L' if s>0 else 'R'; sw=lambda u,v:Ro.align_vectors([v,A(0,0,1e-6)],[u,A(0,0,1e-6)])[0].as_matrix()
    def swing(u,v): u,v=nrm(u),nrm(v); c=np.cross(u,v); t=np.arctan2(np.linalg.norm(c),u@v); return Ro.from_rotvec(nrm(c+1e-9)*t).as_matrix()
    Ra=swing(el-sh,E-sh); W=sh+nrm(W-sh)*min(np.linalg.norm(W-sh),l1+l2-.004); Rf=swing(Ra@(wr-el),W-E)@Ra; put('arm'+n,Ra,sh,sh); put('fore'+n,Rf,el,E); put('hand'+n,R,wr,W); H=srig.heads(k)['pad'+n][1]; put('pad'+n,Ro.from_rotvec(.5*Ro.from_matrix(Ra).as_rotvec()).as_matrix(),np.asarray(H),np.asarray(H)); print(n,'elbow',E.round(2),'wrist',W.round(2))
sw=nrm(A(*F.SWA)) if hasattr(F,'SWA') else nrm(A(.619,-.2,-.759)); st=A(-.711,-.554,-.434); st=nrm(st-sw*(st@sw)); g=FI*A(1,-1,1); up=A(0,0,1.)
if k=='tam':
    TR=A(.27,-.128,1.345); TL=A(.27,-.10,1.215); arm(-1,TR,sw,up,A(-.25,-.45,-.9)); arm(1,TL,nrm(A(.85,-.45,.1)),nrm(A(.0,.0,1.)),A(-.25,.35,-.9)); Rw=fr(up,A(0.12,-1,0))@fr(sw,st).T; dz=(1.62-.77)-0; put('itemR',Rw,g,A(.27,-.128,1.62-(F.HL-8.8*.86-F.GRIP)*.01)); cx,cw,cy0,ch,pic=1275,560,60,960,None
else:
    TR=A(.20,-.245,1.40); arm(-1,TR,sw,up,A(-.3,-.5,-.9)); arm(1,A(.03,.205,.915),A(1,0,0.),A(1,0,.1),A(-1,.0,0)); Rw=fr(up,A(0.05,-1,0))@fr(sw,st).T; put('itemR',Rw,g,A(.20,-.245,1.30)); cx,cw,cy0,ch=770,560,0,1020
P=F.make(float(q))
for p in P: T=np.einsum('nb,bij->nij',srig.weights(p,k),a); p.v=np.einsum('nij,nj->ni',T[...,:3],p.v)+T[...,3]
tv.setup(P); bpy=tv.bpy; bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value=.16; K=.1223; top=97 if k=='tam' else 95; w,h=cw*K,ch*K; cz=195-(cy0+ch/2-top)*K; tv.V['m']=(0,0,0,cz,w,h); tv.shot('m',float(os.environ.get('S','8')))
from PIL import Image
I=Image.open('/mnt/project-files/footmen/bilder/v6/menue/ergebnis/steelcrown-helden-c.png').convert('RGB').crop((cx-cw//2,cy0,cx+cw//2,cy0+ch)); m=Image.open('o_m.png').convert('RGBA'); b=Image.new('RGBA',m.size,(118,118,118,255)); b.alpha_composite(m); I=I.resize(m.size,3); o=Image.new('RGB',(m.width*2,m.height)); o.paste(I,(0,0)); o.paste(b.convert('RGB'),(m.width,0)); o.save(f'mal_{k}.png'); print(o.size)
