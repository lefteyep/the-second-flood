"""Reiter: Koerper des Tideshell-Kriegers (tide.py) in den Sattel gesetzt. Teile behalten ihre Farbe, Gelenke werden mitgedreht."""
import sys,os,pickle,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import rkrab as k
from ek import *
def soldier():
    """Teile + Skelett des Kriegers; painted.pkl des Krieger-Threads, sobald vorhanden"""
    wd=os.getcwd(); os.chdir(HERE+'/t'); sys.path.insert(0,HERE+'/t')
    for m in('egame','kit','ek'): sys.modules.pop(m,None)
    import game_tide as g,egame,tide
    f='/root/r/t/mann.pkl'
    if not os.path.exists(f):
        import gzip; D=pickle.load(gzip.open('/mnt/project-files/footmen/modelle/tideshell-krieger/quelle/teile-gemalt.pkl.gz')); pickle.dump([d for d in D if not str(d['bone']).startswith('item')],open(f,'wb'),4)
    P=[]
    for d in pickle.load(open(f,'rb')):
        p=k.ek.Part(d['v'],d['f'],(1,1,1),bone=d['bone'],name=d['name']); p.col=np.asarray(d['col'],float).copy(); p.rough=np.asarray(d['rough'],float).copy(); p.metal=np.asarray(d['metal'],float).copy(); p.team=np.asarray(d['team'],float).copy(); P.append(p)
    os.chdir(wd); sys.path.remove(HERE+'/t'); return g,egame,[p for p in P if not str(p.bone).startswith('item')]
S=.87; KR=1/S      # Krabbe in Blatteinheiten, der Mann passt mit .87 aufs Blatt; am Ende alles mal KR, dann ist er genau so gross wie der Fusssoldat
SEAT=A(-.24,0,k.Z0+.125)
def rot(ax,d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1.]])}[ax]
def pose(g):
    p=g.Pose(g.R); H=g.R.head; inv=lambda t:SEAT+(A(*t)-SEAT)/S; hip=SEAT+A(0,0,.09); p.shift('hips',*(hip-H['hips'])); p.turn('hips',rot('y',11)); p.turn('spine',rot('y',20)); p.turn('chest',rot('y',18)); p.turn('neck',rot('y',-12)); p.turn('head',rot('y',-22))      # leans far forward as painted
    for n,s in(('L',1),('R',-1)):
        an=inv((.12,s*.60,1.36)); p.reach('thigh'+n,'shin'+n,'foot'+n,an,A(1.,s*.55,.75),rot('z',s*24)@rot('x',s*8)); p.turn('pad'+n,rot('x',s*3))
    p.reach('armR','foreR','handR',inv((.70,-.36,1.98)),A(-.9,-.75,-.15),rot('y',-28)); p.reach('armL','foreL','handL',inv((.38,.10,1.73)),A(-.1,.95,-.5),rot('z',-28)@rot('y',-52))
    p.turn('skirtF',rot('y',-66)); p.turn('skirtB',rot('y',32)); p.turn('capeA',rot('y',-8)); p.turn('capeB',rot('y',-9)); return p
def kopf(o,p,g):
    """own helmet (helm.py) instead of the soldier's; thorns and barnacles on shoulders and chest become blunt knobs as painted"""
    import helm; sys.modules['ek']=k.ek; from scipy.spatial import cKDTree
    nm=list(g.R.names); one=lambda n,b:np.eye(len(nm),dtype='f')[np.full(n,nm.index(b))]; R_,H=p.world('head'); H=SEAT+(H-SEAT)*S; new=[]; keep=[]; base={}
    for q in o:
        if q.name in('pad','chest'): base[q.name,int(q.W.sum(0).argmax())]=(cKDTree(q.v[::3]),q.normals()[::3],q.v[::3])
    n_=0; orte=[]
    for q in o:
        b=int(q.W.sum(0).argmax())
        if nm[b] in('head','jaw') and q.name in('helm','visor','spike','barn','rivet'): continue
        if q.name=='rivet' and nm[b][:3]=='pad': continue      # hung in the air below the smaller shoulder plates
        if q.name in('spike','barn') and nm[b][:3] in('pad','che'):
            n_+=1
            if q.name=='barn' and n_%3: continue
            T=base.get(('pad' if nm[b][:3]=='pad' else 'chest',b)) or next(iter(base.values())); d,i=T[0].query(q.v); i=i[d.argmin()]; r_=.0135+.004*((n_*5)%4)/3; c=T[2][i]
            if any(np.linalg.norm(c-z)<.042 for z in orte): continue
            orte.append(c); w=helm.knob(T[2][i],T[1][i],r_,r_*1.25,nm[b],n_); w.W=one(len(w.v),nm[b]); new.append(w); continue
        keep.append(q)
    for w in helm.build(): w.v=H+w.v@R_.T; w.W=one(len(w.v),'head'); new.append(w)
    for w in new: w.team=np.zeros(len(w.v)); w.glow=np.zeros(len(w.v)); w.rough=np.broadcast_to(w.rough,(len(w.v),)).copy(); w.metal=np.broadcast_to(w.metal,(len(w.v),)).copy()
    return keep+new
def rider():
    g,eg,P=soldier(); p=pose(g); M=p.skin(); o=[]
    for q in P:
        if q.name=='cape': top=q.v[:,2].max(); d=top-q.v[:,2]; q.v[:,2]=top-d*(1+.42*np.clip((d-.10)/.25,0,1)); u_=np.clip((d-.22)/.12,0,1); q=k.holes(q,u_,31,20.,.50); yy=q.v[:,1]; q.v[:,0]-=u_*(.028*np.sin(yy*23+1.7*np.sin(yy*11))+.016*np.sin(yy*47+2)); q.v[:,2]+=u_**2*.05*k.noise(np.stack([yy*9,0*yy,0*yy],-1),1.,3)      # Umhang laenger als beim Fusssoldaten, wie auf dem Blatt
        W=eg.weights(q,g.R,g.special); V=np.zeros_like(q.v)
        for j in np.flatnonzero(W.max(0)>1e-4): V+=W[:,j:j+1]*(q.v@M[j][:,:3].T+M[j][:,3])
        r=q.copy(SEAT+(V-SEAT)*S); r.W=W.astype('f'); o.append(r)
    o=kopf(o,p,g)
    sc=lambda v:SEAT+(v-SEAT)*S; heads={b:sc(p.world(b)[1]) for b in g.R.names}; hands={n:p.world('hand'+n)+(g.R.head['hand'+n],g.HAFT(-1 if n=='R' else 1)*g.K) for n in 'LR'}
    grip={n:sc(p.point('hand'+n,h[3])) for n,h in hands.items()}; return o,heads,grip
def lance(at):
    """Stosslanze mit doppelten Widerhaken, liegt waagerecht in der rechten Faust"""
    from skimage.draw import polygon2mask
    X0,X1=-.62,1.62; b='lance'; o=[]; Rz=rot('y',-2.0)@rot('z',4.)
    o.append(k.wood(tube([(X0,0,0),((X0+X1)/2,0,0),(X1,0,0)],lambda t:.038+.008*np.exp(-((t-.12)/.05)**2)-.004*t,520,40,bone=b,name='haft'),0,12))
    for x,w in((X0,.05),(X1-.03,.10)): o.append(k.iron(tube([(x-w,0,0),(x+w,0,0)],lambda t:.042+.010*np.sin(np.pi*t),30,36,bone=b,name='ring'),.15))
    for x,n,w,e,h in((X1-.34,17,1.5,.045,.009),(-.155,48,.7,.049,.0030)): o.append(k.rope([(x+h*w*i,e*np.cos(i*w),e*np.sin(i*w)) for i in range(n)],.0095,b,16))
    pr=np.array([(1.62,.030),(1.70,.034),(1.575,.150),(1.565,.180),(1.79,.066),(1.83,.056),(1.715,.175),(1.705,.205),(1.93,.085),(1.985,.072),(2.13,.046),(2.30,.002)])
    vx=.0032; gx=np.arange(1.54,2.34,vx); gy=np.arange(-.23,.23,vx); mk=polygon2mask((len(gx),len(gy)),(np.r_[pr,pr[::-1]*[1,-1]]-[1.54,-.23])/vx); D=k.distance_transform_edt(mk)*vx-k.distance_transform_edt(~mk)*vx
    ek=k.ek; q=ek.Q; ek.Q=1; gg=G((1.54,-.23,-.045),(2.34,.23,.045),vx); ek.Q=q; D=D[:gg.n[0],:gg.n[1]]; D=np.pad(D,((0,gg.n[0]-D.shape[0]),(0,gg.n[1]-D.shape[1])),constant_values=-.1); th=np.clip(D,-1,.06)*.62; gg.d=(np.abs(gg.Z)-th[:,:,None]).astype(F); bl=k.iron(gg.mesh(bone=b,name='blade'),.30,hexc('#4c4843'),.45,8); o.append(bl); o.append(bl.copy((bl.v*[1,1.05,1])@rot('x',90).T))      # vierfluegelig, Widerhaken aus jeder Richtung sichtbar
    return [p.xf(Rz,at) for p in o]
def tack(heads,grip):
    """Zuegel zu beiden Riemen, Steigbuegel mit Riemen"""
    o=[]; g_=grip['L']
    for s in(1,-1): e=A(.62,s*.36,k.topz(.62,.36)+.065); o.append(k.rope([g_-[.10,-s*.02,.02],g_+[.02,0,0],g_+(e-g_)*.35+[0,s*.01,-.03],g_+(e-g_)*.72+[0,0,-.01],e],.0115,'rein',18)); o.append(k.iron(tube([e+[.03*np.cos(a),0,.03*np.sin(a)] for a in np.linspace(0,2*np.pi,13)],.007,60,10,bone='hips',name='ring'),.2))
    for n,s in(('L',1),('R',-1)):
        f=heads['foot'+n]; b=f+A(.03,0,-.085); t=A(-.10,s*.27,k.dome(-.10,.27)+.10); P=[b+rot('z',s*24)@A(0,y,z) for y,z in((-.075,0),(.075,0),(.085,.05),(.06,.12),(0,.16),(-.06,.12),(-.085,.05),(-.075,0))]; o.append(k.iron(tube(P,.010,120,14,bone='hips',name='ring'),.25))
        p=tube([t,(t+P[4])/2+[0,s*.05,.05],P[4]],.022,90,16,flat=.3,up=A(0,s*.6,1.),col=k.LEA*1.5,rough=.62,bone='hips',name='strap'); o.append(p.mott(.4,9))
    return o
BACK=A(-.12,0,0)      # lance held nearer its end, as painted
def build():
    P,h,gr=rider(); sys.modules['ek']=k.ek
    for p in P: p.__class__=k.ek.Part
    return P,lance(gr['R']+BACK)+tack(h,gr),h,gr
if __name__=='__main__':
    P,E,h,gr=build(); print('Reiter',len(P),sum(len(p.v) for p in P),'Griff',{n:v.round(2) for n,v in gr.items()},'Kopf',h['head'].round(2),'Fuss',h['footL'].round(2),'Knie',h['shinL'].round(2),'Schulter',h['armR'].round(2)); C=pickle.load(open('teile.pkl','rb')); pickle.dump(dict(P=P,E=E,h=h,gr=gr),open('reiter.pkl','wb')); pickle.dump(C+P+E,open('alles.pkl','wb'))
