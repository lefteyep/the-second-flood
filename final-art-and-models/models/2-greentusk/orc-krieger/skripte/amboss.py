"""amboss.new(P): the painted anvil gets a horn on the outer side and chipped edges; paint is taken over from the nearest old point"""
import inspect,copy,numpy as np,orc; from scipy.spatial import cKDTree
def build(V=1.0):
    s=inspect.getsource(orc.anvil_sd).replace('A(140,140,90)','A(150,235,110)')
    add='''    g.cap(at(.86,2,-70),at(.93,2,-128),40,27,10); g.cap(at(.93,2,-128),at(1.02,2,-186),27,7,6); g.bx(at(1.0,0,0),(58,96,5),2,R,3)
    rg=np.random.default_rng(12)
    for l,f in [(x,sg*62) for x in(-52,-8,40,78) for sg in(1,-1)]+[(101,-34),(101,18)]:
        l=l+rg.uniform(-9,9); r=rg.uniform(7,15); out=nrm(fw*np.sign(f)*(abs(f)>50)+lat*(abs(f)<=50)+up*.55); c=at(1.06,f,l)+out*r*rg.uniform(.30,.62); g.ell(c,(r*rg.uniform(.9,1.7),r,r*.9),2.5,R,op='-')
'''
    k='    g.band(lambda P:dent(P,1.15,2),7)'; assert s.count(k)==1; s=s.replace(k,add+k.replace('1.15','1.5')); d=dict(orc.__dict__); exec(s.replace('def anvil_sd','def a2'),d); return d['a2'](orc.V*.9).mesh('anvil','chest',orc.IRON,1,1,rough=.72,metal=.6)
def new(P):
    old=[p for p in P if p.name=='anvil']; assert len(old)==1; o=old[0]; n=build(); d,i=cKDTree(o.v).query(n.v,8); w=1/(d+.002); w/=w.sum(1)[:,None]
    n.col=(o.col[i]*w[...,None]).sum(1)
    for a in('rough','metal','team'):
        q=getattr(o,a,None)
        if isinstance(q,np.ndarray) and len(q)==len(o.v): setattr(n,a,(q[i]*w).sum(1))
    print('anvil',len(o.v),'->',len(n.v),n.v.min(0).round(2),n.v.max(0).round(2)); return [n if p is o else p for p in P]
