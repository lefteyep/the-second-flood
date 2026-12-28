"""Gorrak: lay the painted sheets onto the frozen shape, tune the colours for the game light, save /root/w/painted_g.pkl. PLAIN=1: without paint, own colours"""
import os; os.environ.setdefault('BLATT_DIR','/root/w/bg')
import maler,pickle,copy,numpy as np,gorrak as w,feinschliff; from scipy.spatial import cKDTree
from ek import hexc,lerp,sst; from sd import noise,K,fbm
PLAIN=os.environ.get('PLAIN')
maler.SHEETS=(('blatt1-koerper',1.),('blatt3-schraeg-von-oben',.7),('blatt2-hackmesser-eisen',4.),('blatt4-kopf',5.)); b_=lambda p:str(p.bone)
def group(P,l):
    if l.startswith('axt'): return [p for p in P if b_(p)=='itemR']
    if l.startswith('kopf'): return [p for p in P if b_(p) in('head','jaw') and p.name!='mane']
    if l=='tuer': return [p for p in P if p.name in('ofentuer','glut') or (p.name=='rivet' and b_(p)=='belly')]
    if l.startswith('amboss'): return [p for p in P if p.name=='anvil' and b_(p)=='armL']
    if l=='scherbe': return [p for p in P if p.name=='anvil' and b_(p)=='armR']
    return [p for p in P if not b_(p).startswith('item')]
maler.group=group; maler.SKIP=lambda p,l: p.name in('anvil','ofentuer') and not l.startswith(('tuer','amboss','scherbe')); maler.KIND.update(capelang='tuch',ofentuer='eisen',schiene='eisen',knauf='eisen',haft='holz',band='eisen',stud='eisen',schaedel='knochen')
def clean(p):
    """faces that use a point twice make the simplifier hang"""
    f=p.f; 
    if f.shape[1]==4:
        s=np.sort(f,1); bad=(s[:,1:]==s[:,:-1]).any(1); L=[]
        for q in f[bad]:
            u=list(dict.fromkeys(q.tolist())); len(u)==3 and L.append(u+[u[-1]])
        f=np.concatenate([f[~bad],np.array(L,int).reshape(-1,4)])
    else: s=np.sort(f,1); f=f[(s[:,1:]!=s[:,:-1]).all(1)]
    z=p.v[f]; a=np.linalg.norm(np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]),axis=1)+(np.linalg.norm(np.cross(z[:,2]-z[:,0],z[:,3]-z[:,0]),axis=1) if f.shape[1]==4 else 0); p.f=f[a>1e-13]; return p
def kante(p,r=.0075):
    """sharp outer edges: how far the surface directions around a point disagree, only where it bulges"""
    s=max(1,len(p.v)//60000); q=p.v[::s]; n=np.nan_to_num(p.normals()); T=cKDTree(q); m=n[::s]; L=T.query_ball_point(q,r,workers=4); a=np.array([m[i].mean(0) for i in L]); c=np.array([q[i].mean(0) for i in L]); sp=1-np.linalg.norm(a,axis=1); aus=((q-c)*a).sum(1)>.0006; e=np.clip((sp-.045)/.13,0,1)*aus; d,i=T.query(p.v,4,workers=4); e=e[i].mean(1); return np.clip(e*(.85+1.1*noise(p.v/K,.09,141)+.5*noise(p.v/K,.35,142)),0,1)
def load(): return sum((pickle.load(open(f'gorrak_frozen/{k}.pkl','rb')) for k in w.GROUPS),[])
if __name__=='__main__':
    P=pickle.load(open(os.environ['OWN'],'rb')) if 'OWN' in os.environ else load(); ROH=os.environ.get('ROH'); own_=P; own={id(p):(p.col.copy(),p.rough.copy(),p.metal.copy(),p.glow.copy(),p.team.copy()) for p in P}
    if ROH: P=pickle.load(open(os.environ['ROH'],'rb')); own={id(p):own[id(o)] for p,o in zip(P,own_)}
    elif not PLAIN: maler.paint(P); pickle.dump(P,open('/root/w/painted_g_roh.pkl','wb'),4)
    alt={id(p):p.name for p in P if p.name=='capelang'}
    for p in P: p.name='cape' if id(p) in alt else p.name
    'NOCAPE' in os.environ or feinschliff.umhang(P)
    for p in P: p.name=alt.get(id(p),p.name)
    for p in P:
        if p.name in('tusk','tooth'): p.neu=True
        p.grob=1
        if maler.KIND.get(p.name)=='haut': p.col=p.col*np.array([1.1,1.,.95])
        if PLAIN and maler.KIND.get(p.name)=='haut': p.col=p.col*.33
        if p.name=='wrap': p.col=p.col*.8
        if p.name=='schiene': y=p.col.mean(1); g=np.median(y); p.col=p.col*((np.maximum(y,1e-4)/g)**-.6)[:,None]      # the painted net of cracks reads as stone
    keep={id(p):p.name for p in P if p.name in('band',)}
    for p in P: p.name='plate' if id(p) in keep else p.name
    feinschliff.farben(P,float(os.environ.get('HAUT','.66')))
    for p in P: p.name=keep.get(id(p),p.name)
    for p in P:
        c,r,m,g,t=own[id(p)]
        if p.name in('glut','zunge'): p.col,p.rough,p.metal,p.glow=c,r,m,g
        if p.name=='eye':      # iris with dark rim and fine rays, small pupil; the left one blind and milky
            d=p.v-p.v.mean(0); R_=np.linalg.norm(d,axis=1).max(); ax=d[0]/np.linalg.norm(d[0]); q=np.arccos(np.clip(d@ax/np.linalg.norm(d,axis=1),-1,1)); blind=p.v[:,1].mean()>0; st=1+.35*noise(d/R_*[.3,1,1],3.,5); T_=[0,.14,.17,.24,.36,.46,.50,.60,.9,3.2]
            C_=[[.42,.42,.39]]*3+[[.36,.36,.33],[.30,.30,.27],[.20,.19,.17],[.16,.14,.12],[.20,.15,.11],[.07,.02,.012],[.03,.01,.008]] if blind else [[.002]*3,[.002]*3,[.30,.09,.008],[.85,.36,.03],[.62,.20,.014],[.20,.05,.006],[.03,.012,.006],[.26,.17,.10],[.09,.025,.014],[.03,.01,.008]]
            p.col=np.clip(np.stack([np.interp(q,T_,np.array(C_)[:,k]) for k in range(3)],1)*(st[:,None] if not blind else 1),0,1); p.rough=0*r+.16; p.metal=0*m; p.glow=0*g if blind else np.where((q>.17)&(q<.44),.35,0)
        for a,cc,s in(('bruch','#a89c8a',1.),('schneide','#a39d90',1.)):      # broken faces and the chipped edge stay pale raw metal
            k=getattr(p,a,None)
            if k is not None: n=np.clip(1+.35*noise(p.v/K,.25,5)+.25*noise(p.v/K,.8,6),.5,1.5); p.col=lerp(p.col,hexc(cc)*.62*n[:,None],(k*.85)[:,None]); p.metal=p.metal*(1-.6*k); p.rough=lerp(p.rough,.72,k)
        k=getattr(p,'dunkel',None)
        if k is not None: p.col=p.col*(1-.9*k)[:,None]
        if p.name=='schaedel':
            if PLAIN: p.col=p.col*np.clip(1+.3*noise(p.v/K,.12,3),.5,1.4)[:,None]
            n=np.nan_to_num(p.normals()); q=p.v/K-np.array([w.X0-600,0,w.G0-275]); inn=np.clip(-(n*q/np.linalg.norm(q,axis=1)[:,None]).sum(1)*2.2-.2,0,1); p.col=p.col*(1-.88*inn)[:,None]; p.rough=0*p.rough+.74; p.metal=0*p.metal; p.col=p.col*np.array([.93,1.,.98])
            q=p.v/K; y=np.maximum(p.col.mean(1,keepdims=True),1e-4); p.col=np.clip(y*np.array([1.17,1.,.74]),0,1)*.92; W_=q+np.stack([noise(q,.05,s) for s in(1,2,3)],-1)*6; cr=0      # worn ivory; cracks painted and cut in
            for f_,s_,w_ in((.016,111,.011),(.026,115,.013),(.045,121,.016)): cr=np.maximum(cr,np.exp(-(noise(W_,f_,s_)/w_)**2)*np.clip(noise(q,.025,s_+30)*3.2+.35,0,1))
            cr=cr*(1-inn); fl=np.clip(fbm(q,.03,4,131)*1.6+.1,0,1); p.col=p.col*(1-.38*fl)[:,None]*np.array([1.,1.,1.]); p.col=lerp(p.col,np.array([.030,.019,.010]),(cr*.85)[:,None]); p.v=(p.v-n*(cr*.0024)[:,None]).astype(p.v.dtype); p.rough=0*p.rough+.80
        if p.name=='claw': p.col=np.clip(p.col*1.25,0,1); p.rough=0*p.rough+.5; p.metal=0*p.metal
        if p.name in('tusk','tooth'):      # horn: brown and stained at the root, light at the tip, long streaks
            z=p.v[:,2]; t=(z-z.min())/np.ptp(z); q=p.v/K; st=1+.50*noise(q*[1,1,.10],.45,61)+.40*noise(q*[1,1,.12],1.1,62)+.15*noise(q,.15,63); a=np.clip((t-.0)/.95,0,1)**.8; p.col=np.clip(lerp(np.array([.13,.078,.040]),np.array([.46,.36,.225])*(1 if p.name=='tusk' else .8),a[:,None])*np.clip(st,.45,1.5)[:,None],0,1); p.rough=0*p.rough+.48
        if p.name=='mane': g_=p.col.mean(1,keepdims=True); p.col=1.15*g_*np.array([1.10,1.,.90]); p.team=0*p.team
        if p.name in('head','body','arm'): p.col=np.clip(p.col*np.array([1.0,1.,1.12]),0,1)
        if p.name=='head':      # ape nose and muzzle dark brown like leather
            q=(p.v/K-w.EG)/w.HSC+w.EW; y=q[:,1]-w.O.HC; r_=805-q[:,2]; x_=q[:,0]-w.H(484,0,0)[0]; na=np.clip(2.2*np.exp(-((x_/26)**2+(y/28)**2+((r_-338)/17)**2)),0,1); li=np.exp(-((r_-357)/9)**2-(y/34)**2)*(x_>-14)*.6; k=np.clip(np.maximum(na,li),0,1); g_=p.col.mean(1,keepdims=True); g_=.040*(g_/np.median(g_[k>.5]))**.8; p.col=lerp(p.col,np.clip(g_*np.array([1.42,1.,.66]),0,.16),(k*.95)[:,None]); p.col=p.col*(1-.85*np.clip(1.4*getattr(p,'loch',0*na),0,1))[:,None]; p.rough=np.maximum(p.rough,.72*na); ga=getattr(p,'gaumen',0*na); p.col=lerp(p.col,p.col.mean(1,keepdims=True)*np.array([1.05,.62,.50])*.75,(ga*.9)[:,None]); p.rough=p.rough-.15*ga
        if p.name in('arm','body'): import blattfarbe; fa=blattfarbe.tuch(p,p.v/K,'haut'); nb=getattr(p,'narbe',0*fa); po=noise(p.v/K,.55,71)*.6+noise(p.v/K,1.1,72)*.4; p.col=np.clip(p.col*np.exp(.38*fa+.10*po)[:,None],0,1); p.col=lerp(p.col,np.array([.30,.165,.085]),(nb*.8)[:,None]); p.rough=np.maximum(p.rough,.66); p.v=(p.v+np.nan_to_num(p.normals())*(.0009*fa+.0004*po)[:,None]).astype(p.v.dtype)
        if p.name=='anvil': y_=p.col.mean(1,keepdims=True); p.col=lerp(p.col,y_*np.array([.97,1.,1.03]),.55); e_=np.clip((feinschliff.worn_(p)-.45)/.5,0,1); p.col=p.col*.80+np.array([.05,.05,.048])*(e_**1.5)[:,None]; k=kante(p); p.col=lerp(p.col,np.array([.40,.385,.355]),(k*.62)[:,None]); p.metal=p.metal*(1-.4*k); p.rough=lerp(p.rough,.58,k)
        if p.name=='head': import blattfarbe; blattfarbe.kopf(p)
        if p.name in('cape','capelang','loinF'):      # old cloth: painted fibres, one calm tone, dirt dark brown towards the hem; team mask near 1, or the game mixes it to pastel
            import blattfarbe; q=p.v/K; fa=blattfarbe.tuch(p,q); y=p.col.mean(1); g_=np.median(y); y=.165*np.clip(np.maximum(y,1e-4)/g_,.25,2.6)**1.1; lo=np.clip((400-(q[:,2]-w.G0+850))/420,0,1); fl=np.clip(noise(q*[1,1,.35],.02,51)*1.4+.15,0,1); di=np.clip(lo*.75+.55*fl,0,1)*.75; y=y*np.exp(.85*fa)
            p.col=np.clip(lerp(y[:,None]*np.array([1.,.98,.95]),y[:,None]*np.array([.42,.38,.34]),di[:,None]),0,.7); p.team=(p.team>.3)*(1-.06*di); p.v=(p.v+np.nan_to_num(p.normals())*(.0016*fa)[:,None]).astype(p.v.dtype); p.rough=0*p.rough+.92
        if p.name=='ofentuer':      # firelight on the hole edges and on the inner rim, warmer below; no lamp, no rays
            q=p.v/K-w.HC_; d=np.full(len(q),99.); r_=np.hypot(q[:,1],q[:,2])
            for i,(a,b,c_) in enumerate(w.STARS): d=np.minimum(d,w.star2(q[:,1],q[:,2],(a,b),c_*1.05,.25*np.sin(i*7)))
            u=np.interp(q[:,2],[-90,0,90],[1.,.72,.42]); vorn=q[:,0]>-6; h=np.where(vorn&(r_<86),np.where(d<.4,.50,.20*np.exp(-np.maximum(d,0)/1.9)+.006),0)*u; h=np.maximum(h,.11*u*np.exp(-((r_-81)/3.2)**2)*vorn); g_=np.clip(h,0,1); p.glow=g_*3.; p.col=lerp(p.col,np.array([1.,.23,.028]),np.clip(g_*1.7,0,.93)[:,None]); p.metal=p.metal*(1-np.clip(g_*2,0,1))
        clean(p)
    print({p.name:tuple(np.median(p.col,0).round(3)) for p in P}); pickle.dump(P,open(os.environ.get('OUT','/root/w/painted_g.pkl'),'wb'),4); print('done')
