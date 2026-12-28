"""the crab rider's own helmet after the painting: round shell dome with blunt golden knobs, brow edge, dark eye slit, pointed iron visor with breathing holes. Metres in rider size, origin = head joint, X forward, Z up."""
import numpy as np, rkrab as k
from ek import *
IVO=hexc('#a8957a'); GOL=hexc('#b07a38'); IR=hexc('#6a5d50')
def knob(c,n,r,h,bone,seed=0):
    """blunt golden knob on a surface"""
    n=nrm(A(*n)); p=tube([A(*c)-n*r*.5,A(*c)+n*h*.55,A(*c)+n*h],lambda t:r*np.sqrt(np.maximum(1-np.clip((t-.30)/.70,0,1)**2.4,.002))*(1+.22*(t<.30)*(1-t/.30)),18,18,bone=bone,name='knob'); p.col=lerp(IVO*1.15,GOL*.85,np.clip(.45+.5*noise(p.v,60,seed),0,1)[:,None]); p.rough[:]=.5; p.metal[:]=0; return p
CX,CZ,RX_,RY_,RZ_=.000,.115,.146,.126,.172
def ell(X,Y,Z,g=0.):
    a,b,c=RX_+g,RY_+g,RZ_+g; q=np.sqrt(((X-CX)/a)**2+(Y/b)**2+((Z-CZ)/c)**2); return (q-1)*np.minimum(np.minimum(a,b),c)*1.05
brow=lambda X,Y:.135-.060*sst(.06,-.10,X)-.018*np.exp(-(Y/.030)**2)*(X>0)
def build(bone='head'):
    o=[]; vx=.0024; ek_=k.ek; q=ek_.Q; ek_.Q=1
    g=G((-.175,-.155,.02),(.175,.155,.315),vx); d=ell(g.X,g.Y,g.Z); e=g.Z-brow(g.X,g.Y); rim=.0045*np.exp(-((e-.012)/.009)**2); crest=.005*np.exp(-(g.Y/.007)**2)*(g.Z>.12); g.d=np.maximum(np.abs(d+.001-(rim+crest)*.5)-(.0065+(rim+crest)*.5),-e).astype(F); p=g.mesh(bone=bone,name='helm'); p.smooth(1); v=p.v; N=p.normals()
    big=fbm(v,9,4,3); fine=fbm(v,70,3,4); w=v+.02*np.stack([fbm(v,16,3,50+i) for i in range(3)],-1); rg=np.random.default_rng(4); from scipy.spatial import cKDTree
    dd,_=cKDTree(v[rg.permutation(len(v))[:34]]).query(w,k=2,workers=-1); cr=(.35+.65*(noise(v,14,9)>.0))*(1-sst(0,.0045,dd[:,1]-dd[:,0])); e=v[:,2]-brow(v[:,0],v[:,1]); ed=sst(.022,.004,e); c=IVO*(1.05+.35*big+.30*fine)[:,None]; c=lerp(c,GOL*.75,(cr*.45)[:,None]); c=lerp(c,GOL,(ed*.55)[:,None]); c=lerp(c,hexc('#4a3420'),(np.clip(noise(v,55,8)*2.4-1.5,0,1)*.6)[:,None]); c=np.where((ell(*v.T)<-.004)[:,None],hexc('#1d1815'),c)
    p.v=v+N*(.0016*fine+.0012*big-.0022*cr)[:,None]; p.col=np.clip(c,0,1); p.rough=np.clip(.55+.15*fine+.2*cr,.35,.9); p.metal=np.zeros(len(v)); p.team=np.zeros(len(v)); p.glow=np.zeros(len(v)); o.append(p)
    for i,(az,el) in enumerate([(0,28),(0,58),(38,22),(-38,22),(34,50),(-34,50),(75,18),(-75,18),(80,46),(-80,46),(118,20),(-118,20),(125,50),(-125,50),(180,22),(180,52),(152,8),(-152,8),(0,86)]):
        a,l=np.radians([az,el]); u=A(np.cos(a)*np.cos(l),np.sin(a)*np.cos(l),np.sin(l)); t=1/np.sqrt((u[0]/RX_)**2+(u[1]/RY_)**2+(u[2]/RZ_)**2); s=A(CX,0,CZ)+u*t; n=nrm((s-A(CX,0,CZ))/A(RX_,RY_,RZ_)**2)
        if s[2]<brow(s[0],s[1])+.022: s[2]=brow(s[0],s[1])+.024
        r=.0165+.0040*((i*7)%5)/4; o.append(knob(s,n,r,r*1.25,bone,i))
    # visor: keel in front, V-shaped lower edge, two rows of holes
    g=G((-.03,-.145,-.095),(.20,.145,.16),vx*.9); ay=np.abs(g.Y); X=g.X+.30*ay-.020; f=lambda X,Y,Z:(np.sqrt((X/.150)**2+(Y/.128)**2+((Z-.05)/.215)**2)-1)*.128
    d=f(X,g.Y,g.Z); top=.100+.12*sst(.055,.13,ay)*1.-.0; bot=-.075+.62*np.maximum(ay-.008,0); h=np.full(g.n,1.,F)
    for yy,zz in((.022,.055),(.045,.062),(.068,.071),(.030,.026),(.053,.036),(.034,.001)): h=np.minimum(h,np.sqrt((ay-yy)**2+(g.Z-zz)**2)-.0052)
    keel=.006*np.exp(-(ay/.007)**2); et=np.minimum(top-g.Z,g.Z-bot); lip=.0035*np.exp(-((et-.007)/.005)**2); g.d=np.maximum(np.maximum(np.maximum(np.abs(d-(keel+lip)*.5)-(.0050+(keel+lip)*.5),-et),-h*(g.X>.03)),.012-g.X).astype(F); p=g.mesh(bone=bone,name='visor'); p.smooth(1); v=p.v
    ay=np.abs(v[:,1]); top=.100+.12*sst(.055,.13,ay); bot=-.075+.62*np.maximum(ay-.008,0); et=np.minimum(top-v[:,2],v[:,2]-bot); gold=np.maximum(np.exp(-(ay/.006)**2),sst(.014,.006,et)); n1=fbm(v,28,4,5); c=IR*(1+.8*n1)[:,None]; c=lerp(c,hexc('#6a4526'),(np.clip(n1*1.8+.1,0,1)*.35)[:,None]); c=lerp(c,hexc('#a88552'),(gold*.65)[:,None]); p.col=np.clip(c,0,1); p.rough=np.clip(.55+.3*n1,.38,.85); p.metal=np.full(len(v),.45); p.team=np.zeros(len(v)); p.glow=np.zeros(len(v)); o.append(p)
    # black inside behind the slit
    g=G((-.13,-.12,-.05),(.13,.12,.17),.005); g.d=((np.sqrt((g.X/.118)**2+(g.Y/.100)**2+((g.Z-.06)/.105)**2)-1)*.10).astype(F); p=g.mesh(bone=bone,name='hood'); p.col=np.broadcast_to(hexc('#15110f'),p.v.shape).copy(); p.rough[:]=.95; p.metal[:]=0; o.append(p); ek_.Q=q; return o
if __name__=='__main__':
    import bpy,rend; from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); P=build(); print([(p.name,len(p.v)) for p in P if p.name!='knob'])
    for p in P: p.v=p.v+[0,0,1.]
    rend.build(P); rend.studio()
    for i,(y,e) in enumerate(((0,4),(90,4),(35,25))): rend.shot(f'out/h{i}.jpg',y,1.08,.5,e,(600,600),tgt=(0,0))
    S=Image.new('RGB',(1800,600)); [S.paste(Image.open(f'out/h{i}.jpg'),(600*i,0)) for i in range(3)]; S.save('out/helm.jpg')
