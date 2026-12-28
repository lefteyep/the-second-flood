import sys,time,bpy,numpy as np,rend,foot,math
from ek import hexc
TEAM=np.minimum(3,hexc('#2c55b0')*2.6)
def setup(P):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in P: t=p.team[:,None]; p.col=p.col*(1-t+t*TEAM); p.team0=p.team; p.team=0*p.team
    o=rend.build(P); rend.studio(.17); return o
V={'f':dict(yaw=0,el=0),'s':dict(yaw=-90,el=0),'b':dict(yaw=180,el=0),'q':dict(yaw=32,el=6),'bq':dict(yaw=212,el=10),'t':dict(yaw=30,el=52,z=1.0,h=2.5,res=(900,900)),'head':dict(yaw=25,el=3,z=1.66,h=.62,res=(900,900)),'chest':dict(yaw=20,z=1.35,h=.95,res=(1000,1000)),'arm':dict(yaw=-60,z=1.15,h=.95,res=(1000,1000)),'legs':dict(yaw=25,z=.42,h=1.0,res=(1000,1000)),'sh':dict(yaw=35,z=.85,h=1.15,tgt=(.2,.35),res=(900,1000))}
if __name__=='__main__':
    q=float(sys.argv[1]); t=time.time(); only=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3]!='-' else None; P=foot.make(q,only,'sheet' in sys.argv or 'paint' in sys.argv); print('made',round(time.time()-t,1),len(P),sum(len(p.v) for p in P))
    if 'paint' in sys.argv: import paint; paint.transfer(P)
    if 'paint' in sys.argv and 'sheet' not in sys.argv: foot.parts.clear(); foot.sword(foot.FI*[1,-1,1],foot.SWA,(0,1,0)); P=P+list(foot.parts)
    bad=[p.name for p in P if not np.isfinite(p.v).all()]; print('bad',bad); setup(P)
    for v in sys.argv[2].split(','): rend.shot(f'/root/w/o_{v}.jpg',**{**dict(z=.985,h=2.1,res=(800,1050)),**V[v]})
