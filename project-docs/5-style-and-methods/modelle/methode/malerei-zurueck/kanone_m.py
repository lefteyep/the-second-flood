"""Fire cannon with its two men (HU_Cannon): kanone.py plus the bodies of halberdier (left rope) and crossbowman (right rope), without weapons. One mesh, 56 joints: 0-7 cannon, 8-31 a_*, 32-55 b_*."""
import numpy as np, ek, kanone, game
from ek import *
OA,OB=A(1.75,.72,0),A(1.75,-.72,0); QM=.75
def rig():
    from kit import Rig; k=kanone.rig(); g=game.rig(); B={n:(k.parent[n],tuple(k.head[n])) for n in k.names}
    for p,o in(('a_',OA),('b_',OB)):
        for n in g.names: B[p+n]=(None if g.parent[n] is None else p+g.parent[n],tuple(np.asarray(g.head[n],float)+o))
    B={n:(('root' if q is None and n!='root' else q),h) for n,(q,h) in B.items()}; return Rig(B)
def mann(mod,pre,o,q):
    P=mod.voll(q,weapon=False); L=[]
    for p in P:
        if getattr(p,'xb',0) or p.name in('quiver','bolt','nock','string','stock','prod'): continue
        w=getattr(p,'wfun',None)
        if w is not None: p.wfun=(lambda w:lambda V:{pre+k:v for k,v in w(V-o).items()})(w)
        b=game.special(p) if w is None else p.bone
        if w is None and callable(b): p.wfun=(lambda b:lambda V:{pre+k:v for k,v in b(V-o).items()})(b)
        elif w is None and isinstance(b,list): raise ValueError(p.name)
        p.bone=pre+p.bone; p.v=p.v+o; p.mann=pre; L.append(p)
    return L
def seil(s,pre,o,fist):
    """from the loop at the sled to the man's inner fist"""
    import arm; h=np.asarray(fist)+o; a=kanone.W(204,s*222,668); m=(a+h)/2-A(0,0,.10); C=np.stack([a-A(.02,0,-.02),lerp(a,m,.5)-A(0,0,.03),m,lerp(m,h,.5)-A(0,0,.02),h,h+A(.02,s*.03,-.10),h+A(.0,s*.05,-.24)]); p=tube(C,.0165,520,30,name='seil',bone='seilL' if s>0 else 'seilR',disp=lambda t,x:.0022*(np.abs(np.cos((x*3+t*170)/2))**.7-.6)); arm.rope(p,12); l=p.col@A(.2126,.7152,.0722); p.col=A(.150,.098,.058)*(np.clip(l/np.median(l),.25,2.2)**1.1)[:,None]*(1+.3*fbm(p.v,30,3,77))[:,None]; d=h-a; L=d@d; n0=p.bone; n1=pre+('handR' if s>0 else 'handL'); p.wfun=lambda V:(lambda t:{n0:1-t,n1:t})(np.clip((V-a)@d/L,0,1)); return p
def geraet():
    """linstock for man A (left fist), rammer for man B (right fist); straight poles along the grip line"""
    L=[]
    def stange(c,d,a,b,r,bone,seed):
        d=nrm(d); t=np.linspace(-a,b,14)[:,None]; w=.004*np.sin(np.linspace(0,5,14)+seed)[:,None]*A(0,1,0); p=tube(c+d*t+w,r,700,36,bone=bone,name='stange',disp=lambda t,x:.0008*np.sin(x*3+t*30)); g=p.v@d; h=fbm(np.c_[p.v@nrm(np.cross(d,A(0,1,0)))*60,p.v[:,1]*60,g*4],1.,4,seed); p.v=p.v+np.nan_to_num(p.normals())*(.0007*h)[:,None]; p.col=hexc('#5a3d28')*((1+.45*h)*(1-.45*sst(.16,.05,np.abs((p.v-c)@d))))[:,None].clip(.1); p.rough[:]=.74; p.metal[:]=0; p.mat='holz'; p.wear(hexc('#8d6a48'),.5,5.,.75,.4); L.append(p); return d
    def ring(c,d,z0,z1,r,bone,seed,n='eisen'): p=tube(c+d*np.linspace(z0,z1,8)[:,None],r,60,48,bone=bone,name=n); kanone.eis(p,seed); L.append(p); return p
    c=A(1.7146,1.2066,.9998); d=stange(c,A(.619,.200,-.759),.45,.86,.015,'a_itemL',501); B='a_itemL'; ring(c,d,.80,.86,.0195,B,502); ring(c,d,-.45,-.42,.0190,B,503); s=nrm(np.cross(d,A(0,1,0))); e=np.cross(d,s)
    for g in(-1,1): z=np.linspace(0,1,9)[:,None]; p=tube(c+d*(.85+.09*z)+s*g*(.034*np.sin(z*2.6)+.004),.0055,120,18,bone=B,name='eisen'); kanone.eis(p,505+g); L.append(p)
    import arm; t=np.linspace(0,1,60)[:,None]; w=c+d*(.52+.33*t)+(s*np.cos(t*30)+e*np.sin(t*30))*.021; p=tube(np.r_[w,(c+d*A(.89,.92,.95)[:,None]+s*A(.012,.004,0)[:,None])],.0065,700,20,bone=B,name='lunte'); arm.rope(p,14); g=(p.v-c)@d; k=sst(.905,.925,g); p.col=p.col*(1-.9*k)[:,None]+hexc('#ff6a1c')*(sst(.932,.945,g)*1.2)[:,None]; p.rough[:]=.9; L.append(p)
    c=A(1.7146,-1.2066,.9998); d=stange(c,A(.619,-.200,-.759),.85,.93,.017,'b_itemR',511); B='b_itemR'; p=tube(c+d*np.array([.90,.905,.915,.93,.99,1.035,1.045,1.05])[:,None],np.array([.020,.040,.051,.055,.055,.053,.046,.030]),160,64,bone=B,name='stange'); h=fbm(p.v,60,4,512); p.col=hexc('#4a3322')*(1+.5*h)[:,None].clip(.2); p.col=p.col*(1-.7*sst(.98,1.05,(p.v-c)@d))[:,None]; p.rough[:]=.85; p.metal[:]=0; p.mat='holz'; L.append(p); ring(c,d,.925,.945,.0572,B,513); ring(c,d,-.85,-.80,.021,B,514)
    kanone.nach([p for p in L if p.name=='eisen'])
    for p in L:
        if p.name=='stange': p.col=p.col*.62*A(.95,1,1.05)
    return L
def voll(q=1.):
    import hal,arm; import importlib
    K=kanone.voll(q)
    M=mann(hal,'a_',OA,q*QM)
    importlib.reload(arm) if 0 else None
    for m in(arm,): m.parts.clear()
    N=armbrust(q*QM); from foot import FI
    fL=A(*FI); fR=fL*[1,-1,1]; return K+M+N+geraet()+[seil(1,'a_',OA,fR),seil(-1,'b_',OB,fL)]
def armbrust(q):
    """the crossbowman in a fresh interpreter: hal.py changes the shared measures of arm.py for good"""
    import subprocess,sys,pickle,os; f='/root/w/tmp_b.pkl'; subprocess.run([sys.executable,'kanone_m.py','b',repr(q),f],check=True); P=pickle.load(open(f,'rb')); os.remove(f)
    for p in P:
        if hasattr(p,'WT'): tree=cKD(p.v[::p.st]); p.wfun=(lambda tree,W,N:lambda V:(lambda i:{n:W[i][:,k] for k,n in enumerate(N)})(tree.query(V)[1]))(tree,p.WT,p.WN)
    return P
def cKD(v): from scipy.spatial import cKDTree; return cKDTree(v)
class Bew(kanone.Bew):
    def spread(s):
        from kit import V,roll,pitch; p=kanone.Bew.spread(s)
        for pre,g in(('a_',1),('b_',-1)):
            p.shift(pre+'root',y=1.6*g)
            for b,t in(('armL',roll(22)),('armR',roll(-22)),('thighL',roll(5)),('thighR',roll(-5)),('capeA',pitch(30))): p.turn(pre+b,t)
        return p
if __name__=='__main__':
    import sys,pickle; sys.path.insert(0,'/root/w/meth')
    if sys.argv[1]=='b':
        import egame,arm; P=mann(arm,'b_',OB,float(sys.argv[2]))
        for p in P:   # weights as a table, functions do not travel between interpreters
            if hasattr(p,'wfun'): p.st=max(1,len(p.v)//40000); w=p.wfun(p.v[::p.st]); p.WN=list(w); p.WT=np.stack([np.broadcast_to(np.asarray(w[k],float),(len(p.v[::p.st]),)) for k in p.WN],1); del p.wfun
            for a in list(vars(p)):
                if callable(getattr(p,a)) and a in vars(p): delattr(p,a)
        pickle.dump(P,open(sys.argv[3],'wb'))
