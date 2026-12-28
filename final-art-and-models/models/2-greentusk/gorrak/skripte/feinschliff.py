"""feinschliff.fix(P): corrections on the painted warrior: light tusks, iron with worn edges and rust, greener skin, anvil further out, skin under the cape pulled back"""
import numpy as np; from scipy.spatial import cKDTree
from sd import noise,K,fbm; import maler
HORN=np.array([.50,.36,.17])
def worn(p):
    """big edges only: slightly smoothed shape against a strongly smoothed one, so hammer marks don't count"""
    import copy; a=copy.copy(p); a.v=p.v.copy(); a.smooth(12); n=np.nan_to_num(a.normals()); b=copy.copy(a); b.v=a.v.copy(); b.smooth(90); h=((a.v-b.v)*n).sum(1); return np.clip(h/(np.percentile(np.abs(h),97)+1e-6),-1,1)
def worn_(p):
    """like worn, for very fine meshes: distance from the mean of a 5 cm surrounding, itself averaged, so only real edges and corners get light and hammer marks don't turn into white dots"""
    q=p.v[::max(1,len(p.v)//40000)]; T=cKDTree(q); n=np.nan_to_num(p.normals())[::max(1,len(p.v)//40000)]; r=.05; L=T.query_ball_point(q,r,workers=4); m=np.array([q[i].mean(0) for i in L]); nn=np.array([n[i].mean(0) for i in T.query_ball_point(q,.012,workers=4)]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6); h=((q-m)*nn).sum(1)
    d,i=T.query(p.v,10,workers=4); h=h[i].mean(1); c=np.median(h); return np.clip((h-c)/(np.percentile(np.abs(h-c),97)+1e-6),-1,1)
def fix(P):
    print({p.name:(str(p.bone),len(p.v)) for p in P if p.name in('anvil','band','tusk','strap','plate')})
    import amboss,neukopf; P[:]=amboss.new(neukopf.swap(P)); A=[p for p in P if p.name=='anvil']; av=np.concatenate([p.v for p in A]); c=np.array([av[:,0].mean(),av[:,1].max(),av[:,2].min()]); a=np.radians(-9); R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); lo,hi=av.min(0),av.max(0); print('anvil',lo.round(2),hi.round(2))
    for p in P:      # everything that belongs to the anvil: the block, its rivets
        q=p.v.mean(0)
        if p.name=='anvil' or (p.name=='rivet' and str(p.bone)==str(A[0].bone) and (q>lo-.02).all() and (q<hi+.02).all()): p.v=(p.v-c)@R.T+c+np.array([0,-.075,.0])
    return farben(umhang(P))
def umhang(P):
    """skin under the cape goes back a little, so nothing shows through in movement"""
    CP=[p for p in P if p.name=='cape']; cv=np.concatenate([p.v[::4] for p in CP]); T=cKDTree(cv)
    for p in P:
        if p.name in('body','arm'):
            n=np.nan_to_num(p.normals()); d,i=T.query(p.v,6,distance_upper_bound=.06); ok=np.isfinite(d); i=np.where(ok,i,0); over=(((cv[i]-p.v[:,None])*n[:,None]).sum(-1)>-.004)&ok; w=over.mean(1)
            nb,j=cKDTree(p.v[::7]).query(p.v,8); w=w[::7][j].mean(1); p.v=p.v-n*(.016*w*w)[:,None]; print(p.name,'pulled back',round((w>.5).mean(),2))
    return P
def farben(P,haut=1.):
    """painted colours tuned for the game's light"""
    k=0
    for p in P:
        kd=maler.KIND.get(p.name,p.name); n3=lambda f,s:noise(p.v/K,f,s)
        if getattr(p,'neu',False) and (p.name in('tusk','tooth') or p.name=='band' and np.mean(p.metal)<.3):      # painted bone: keep the drawing, lift it to light horn
            y=p.col.mean(1); f=np.clip((np.maximum(y,1e-4)/np.median(y))**.75,.3,1.7); p.col=HORN*(1. if p.name!='tooth' else .7)*f[:,None]; p.rough=0*p.rough+.45; p.metal=0*p.metal; p.name='tusk' if p.name=='band' else p.name
        elif getattr(p,'neu',False) and p.name in('band','stud'): p.col=np.clip(p.col*(2.4 if p.v[:,2].max()<1.40 or p.name=='stud' else 7.),0,.42); p.rough=np.clip(p.rough,.62,1)
        elif p.name=='tusk': p.col=HORN*np.clip(1+.25*n3(.25,1)+.2*n3(.9,2),.55,1.5)[:,None]; p.rough=0*p.rough+.45
        elif p.name=='band':
            if k%2==1: t=(p.v[:,2]-p.v[:,2].min())/np.ptp(p.v[:,2]); p.col=HORN*np.clip(1.15+.25*t+.25*n3(.25,3)+.2*n3(.9,4),.6,1.7)[:,None]; p.metal=0*p.metal; p.rough=0*p.rough+.42; p.name='tusk'
            else: p.col=np.array([.10,.10,.105])*np.clip(1+.4*n3(.5,5),.5,1.6)[:,None]; p.metal=0*p.metal+.45; p.rough=0*p.rough+.7
            k+=1
        elif kd=='eisen':
            e=(worn(p) if not getattr(p,'grob',0) else worn_(p)) if len(p.v)>400 else np.zeros(len(p.v)); up,dn=np.clip((e-.25)/.75,0,1),np.clip(-e-.1,0,1); y=p.col.mean(1); g=np.median(y); y=g*(np.maximum(y,1e-4)/g)**.75*(.040/g); ru=np.clip((fbm(p.v/K,.035,4,9)+.35*n3(.3,8)-.10)*2.2,0,1)*(1-.8*up)*.60
            if p.name=='anvil':      # broad top face: darker, more rust in broad patches and dark pits, so it doesn't read as a pale board
                top=np.clip((np.nan_to_num(p.normals())[:,2]-.3)*2,0,1); y=y*(1-.66*top)*np.clip(1+.55*n3(.10,21)+.3*n3(.35,22),.35,1.6); ru=np.clip(ru+np.clip(fbm(p.v/K,.018,4,23)*1.9,0,.5)*(1-.7*up),0,.85)*(.5 if getattr(p,'grob',0) else 1); up=up*(1-.35*top)
            w_=getattr(p,'grob',0); y=y*(.85 if w_ else 1); ru=np.clip(ru*(1.35 if w_ else 1),0,.8); c=y[:,None]*(np.array([1.12,1.,.86]) if w_ else np.array([.95,1.,1.08])); c=c+(np.array([.135,.122,.105]) if w_ else np.array([.15,.152,.16]))*(up**1.3)[:,None]; c=c*(1-.35*dn)[:,None]; p.col=c*(1-ru)[:,None]+np.array([.095,.036,.014])*(1 if p.name!='anvil' else (1-.62*top)[:,None])*ru[:,None]*np.clip(1+.4*n3(.6,7),.5,1.5)[:,None]; p.metal=.48*(1-.7*ru); p.rough=np.clip(.86-.12*up+.08*ru,.6,.95)
        elif kd=='haut': p.col=np.clip(p.col*np.array([1.62,1.86,1.45])*haut,0,.6)
    return P
