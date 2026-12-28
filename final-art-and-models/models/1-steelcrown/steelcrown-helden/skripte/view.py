import sys,os,time,bpy,numpy as np,rend,foot,math
from ek import hexc
TEAM=np.minimum(3,hexc('#2c55b0')*2.6)
def setup(P):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in P: t=p.team[:,None]; p.col=p.col*(1-t+t*TEAM); p.team0=p.team; p.team=0*p.team
    if 'CLAY' in os.environ:
        for p in P: p.col=np.full_like(p.col,.32); p.metal=0*p.metal; p.rough=np.full(len(p.v),.75); p.glow=0*p.glow; p.mat='clay'
    o=rend.build(P); rend.studio(.17); return o
V={'hl':dict(yaw=90,el=0,z=1.5,h=.95,res=(1000,1000)),'rs':dict(yaw=-90,el=0,z=1.27,h=2.7,tgt=(.2,0),res=(1100,1100)),'rl':dict(yaw=90,el=0,z=1.27,h=2.7,tgt=(.2,0),res=(1100,1100)),'rf':dict(yaw=0,el=0,z=1.27,h=2.7,res=(700,1100)),'rb':dict(yaw=180,el=0,z=1.27,h=2.7,res=(700,1100)),'rq':dict(yaw=35,el=12,z=1.25,h=2.9,tgt=(.2,0),res=(1100,1100)),'rt':dict(yaw=-40,el=50,z=1.2,h=3.,tgt=(.2,0),res=(1100,1100)),'rn':dict(yaw=40,el=6,z=1.75,h=1.3,tgt=(.1,0),res=(1100,1100)),'xs':dict(yaw=-90,el=0,z=1.05,h=2.25,tgt=(.2,0),res=(1250,1100)),'xf':dict(yaw=0,el=0,z=1.05,h=2.25,res=(700,1100)),'xb':dict(yaw=180,el=0,z=1.05,h=2.25,res=(700,1100)),'xq':dict(yaw=-40,el=14,z=1.05,h=2.7,tgt=(.2,0),res=(1100,1100)),'xt':dict(yaw=-60,el=50,z=1.05,h=2.7,tgt=(.2,0),res=(1100,1100)),'xk':dict(yaw=-75,el=4,z=1.7,h=.85,tgt=(1.05,0),res=(1100,1100)),'xl':dict(yaw=-60,el=4,z=.35,h=.9,tgt=(.45,0),res=(1100,1100)),'xh':dict(yaw=-110,el=8,z=1.3,h=.9,tgt=(0,0),res=(1100,1100)),'pad':dict(yaw=50,el=8,z=1.5,h=.55,res=(1000,1000)),'bow':dict(yaw=-50,el=20,z=.75,h=1.1,tgt=(.25,-.4),res=(1000,1000)),'hip':dict(yaw=70,el=5,z=.85,h=.9,res=(1000,1000)),'hipr':dict(yaw=-60,el=5,z=.85,h=.9,res=(1000,1000)),'waden':dict(yaw=200,el=8,z=.4,h=.9,res=(1000,1000)),'gs':dict(yaw=15,el=3,z=1.72,h=.42,res=(1000,1000)),'hx':dict(yaw=0,el=0,z=1.45,h=.95,res=(1000,1000)),'hs':dict(yaw=-90,el=0,z=1.45,h=.95,res=(1000,1000)),'f':dict(yaw=0,el=0),'s':dict(yaw=-90,el=0),'b':dict(yaw=180,el=0),'q':dict(yaw=32,el=6),'bq':dict(yaw=212,el=10),'t':dict(yaw=30,el=52,z=1.0,h=2.5,res=(900,900)),'head':dict(yaw=25,el=3,z=1.66,h=.62,res=(900,900)),'chest':dict(yaw=20,z=1.35,h=.95,res=(1000,1000)),'arm':dict(yaw=-60,z=1.15,h=.95,res=(1000,1000)),'legs':dict(yaw=25,z=.42,h=1.0,res=(1000,1000)),'sh':dict(yaw=35,z=.85,h=1.15,tgt=(.2,.35),res=(900,1000))}
if __name__=='__main__':
    q=float(sys.argv[1]); t=time.time(); only=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3]!='-' else None; FIG=__import__(os.environ['FIG']) if 'FIG' in os.environ else foot; P=FIG.voll(q) if 'voll' in sys.argv else FIG.make(q,only,'sheet' in sys.argv or 'paint' in sys.argv); print('made',round(time.time()-t,1),len(P),sum(len(p.v) for p in P))
    if 'blau' in sys.argv: blau=FIG.cfg() if hasattr(FIG,'cfg') else __import__('blau'); blau.project(P); blau.relief(P)
    if 'paint' in sys.argv: import paint; paint.transfer(P)
    if 'paint' in sys.argv and 'sheet' not in sys.argv: foot.parts.clear(); foot.sword(foot.FI*[1,-1,1],foot.SWA,(0,1,0)); P=P+list(foot.parts)
    bad=[p.name for p in P if not np.isfinite(p.v).all()]; print('bad',bad); setup(P)
    for v in sys.argv[2].split(','): rend.shot(f'/root/w/o_{v}.jpg',**{**dict(z=.985,h=2.1,res=(800,1050)),**V[v]})
