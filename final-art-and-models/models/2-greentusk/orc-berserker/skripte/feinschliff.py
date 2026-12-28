"""feinschliff.fix(P): corrections on the painted warrior: light tusks, iron with worn edges and rust, greener skin, anvil further out, skin under the cape pulled back"""
import umhang2,numpy as np; from scipy.spatial import cKDTree
from sd import noise,K,fbm; import maler
HORN=np.array([.50,.36,.17])
def worn(p):
    """big edges only: slightly smoothed shape against a strongly smoothed one, so hammer marks don't count"""
    import copy; a=copy.copy(p); a.v=p.v.copy(); a.smooth(12); n=np.nan_to_num(a.normals()); b=copy.copy(a); b.v=a.v.copy(); b.smooth(90); h=((a.v-b.v)*n).sum(1); return np.clip(h/(np.percentile(np.abs(h),97)+1e-6),-1,1)
def fix(P):
    print({p.name:(str(p.bone),len(p.v)) for p in P if p.name in('anvil','band','tusk','strap','plate')})
    import amboss,neukopf,ruestung; P[:]=amboss.new(neukopf.swap(umhang2.tausch(P))); A=[p for p in P if p.name=='anvil']; av=np.concatenate([p.v for p in A]); c=np.array([av[:,0].mean(),av[:,1].max(),av[:,2].min()]); a=np.radians(-9); R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); lo,hi=av.min(0),av.max(0); print('anvil',lo.round(2),hi.round(2))
    for p in P:      # everything that belongs to the anvil: the block, its rivets
        q=p.v.mean(0)
        if p.name=='anvil' or (p.name=='rivet' and str(p.bone)==str(A[0].bone) and (q>lo-.02).all() and (q<hi+.02).all()): p.v=(p.v-c)@R.T+c+np.array([0,-.075,.0])
    P[:]=ruestung.dazu(P,lambda v:(v-c)@R.T+c+np.array([0,-.075,.0])); return ruestung.schild(ruestung.warp(umhang2.axt(tuch(farben(umhang(P))))))
def kragen(P):
    """cape around the collar: spots the painted views never saw are grey; they get cloth from their neighbours"""
    for p in P:
        if p.name=='cape':
            t=np.asarray(p.team); b=(t<.75)&(p.v[:,0]>.15); g=t>.9; T=cKDTree(p.v[g]); d,i=T.query(p.v[b],40); q=np.random.default_rng(4).integers(0,40,b.sum()); C=p.col[g]; p.col=p.col.copy(); p.team=t.copy(); p.col[b]=.6*C[i].mean(1)+.4*C[i[np.arange(len(i)),q]]; p.team[b]=1.; print('collar repaired',int(b.sum()),'of',len(b))
    return P
def umhang(P):
    """skin under the cape goes back a little, so nothing shows through in movement"""
    CP=[p for p in P if p.name=='cape']; cv=np.concatenate([p.v[::4] for p in CP]); T=cKDTree(cv)
    for p in P:
        if p.name in('body','arm'):
            n=np.nan_to_num(p.normals()); d,i=T.query(p.v,6,distance_upper_bound=.06); ok=np.isfinite(d); i=np.where(ok,i,0); over=(((cv[i]-p.v[:,None])*n[:,None]).sum(-1)>-.004)&ok; w=over.mean(1)
            nb,j=cKDTree(p.v[::7]).query(p.v,8); w=w[::7][j].mean(1); p.v=p.v-n*(.016*w*w)[:,None]; print(p.name,'pulled back',round((w>.5).mean(),2))
    return P
def tuch(P):
    """team cloth: the painted folds ran from nearly black to white and read as stripes from behind (yellow looked like a bee); folds stay, but calmer, with one clear run from light shoulders to a darker, dirty hem"""
    for p in P:
        k={'cape':.36,'loinF':.55,'loinB':.5,'tail':.5,'knot':.6,'sash':.6}.get(p.name)
        if not k: continue
        torn=getattr(p,'torn',False); k=.95 if torn else k
        t=np.asarray(p.team)*np.ones(len(p.v)); m=t>(.5 if torn else .25); l=np.maximum(p.col.mean(1),1e-3); g=np.log(l[m]).mean(); g=np.log(.30) if torn else max(g,np.log(.3)) if p.name=='cape' else g; n=np.exp(np.clip(g+k*(np.log(l)-np.log(l[m]).mean()),np.log(.07),np.log(.62)))
        z=p.v[:,2]; a,b=np.percentile(z,[3,97]); run=.62+.38*np.clip((z-a)/max(b-a,1e-6)*1.25,0,1) if p.name=='cape' else 1.
        p.col=p.col.copy(); p.col[m]=(p.col*(n*run/l)[:,None])[m]; p.team=np.where(m,np.maximum(t,.9),t if not torn else 0); print('cloth calmer',p.name,np.percentile(p.col.mean(1)[m],[10,50,90]).round(3))
    return P
def farben(P,haut=1.):
    """painted colours tuned for the game's light"""
    k=0
    for p in P:
        kd=maler.KIND.get(p.name,p.name); n3=lambda f,s:noise(p.v/K,f,s)
        if getattr(p,'fertig',False): continue
        if getattr(p,'neu',False) and (p.name in('tusk','tooth') or p.name=='band' and np.mean(p.metal)<.3):      # painted bone: keep the drawing, lift it to light horn
            y=p.col.mean(1); f=np.clip((np.maximum(y,1e-4)/np.median(y))**.75,.3,1.7); p.col=HORN*(1. if p.name!='tooth' else .7)*f[:,None]; p.rough=0*p.rough+.45; p.metal=0*p.metal; p.name='tusk' if p.name=='band' else p.name
        elif getattr(p,'neu',False) and p.name in('band','stud'): p.col=np.clip(p.col*(2.4 if p.v[:,2].max()<1.40 or p.name=='stud' else 7.),0,.42); p.rough=np.clip(p.rough,.62,1)
        elif p.name=='tusk': p.col=HORN*np.clip(1+.25*n3(.25,1)+.2*n3(.9,2),.55,1.5)[:,None]; p.rough=0*p.rough+.45
        elif p.name=='band':
            if k%2==1: t=(p.v[:,2]-p.v[:,2].min())/np.ptp(p.v[:,2]); p.col=HORN*np.clip(1.15+.25*t+.25*n3(.25,3)+.2*n3(.9,4),.6,1.7)[:,None]; p.metal=0*p.metal; p.rough=0*p.rough+.42; p.name='tusk'
            else: p.col=np.array([.10,.10,.105])*np.clip(1+.4*n3(.5,5),.5,1.6)[:,None]; p.metal=0*p.metal+.45; p.rough=0*p.rough+.7
            k+=1
        elif p.name in('gurt','lame1','lame2'):
            e=worn(p); up=np.clip((e-.3)/.7,0,1); dn=np.clip(-e-.1,0,1); p.col=np.array([.030,.0155,.0085])*(np.clip(1+.35*n3(.05,31)+.25*n3(.25,32),.45,1.7)*(1-.6*dn))[:,None]+np.array([.055,.036,.022])*(up*np.clip(.6+.8*n3(.3,33),0,1))[:,None]; p.rough=np.full(len(p.v),.62)+.12*n3(.2,34)*0-.1*up; p.metal=np.zeros(len(p.v))
        elif p.name in('lame0','ring') or p.name=='strip' and str(p.bone)=='chest' or p.name=='rivet' and str(p.bone)=='chest':
            e=worn(p) if len(p.v)>400 else np.full(len(p.v),.55); up=np.clip((e-.15)/.7,0,1); ru=np.clip((fbm(p.v/K,.04,4,9)-.05)*2.,0,1)*(1-up)*.5; c=np.array([.055,.057,.062])*np.clip(1+.4*n3(.12,35)+.25*n3(.5,36),.4,1.7)[:,None]+np.array([.34,.34,.35])*(up**1.2)[:,None]; p.col=c*(1-ru)[:,None]+np.array([.09,.036,.015])*ru[:,None]; p.metal=.85*(1-.7*ru); p.rough=.66-.26*up+.15*ru
        elif kd=='eisen':
            e=worn(p) if len(p.v)>400 else np.zeros(len(p.v)); up,dn=np.clip((e-.25)/.75,0,1),np.clip(-e-.1,0,1); y=p.col.mean(1); g=np.median(y); y=g*(np.maximum(y,1e-4)/g)**.75*(.040/g); ru=np.clip((fbm(p.v/K,.035,4,9)+.35*n3(.3,8)-.10)*2.2,0,1)*(1-.8*up)*.60
            if p.name=='anvil':      # broad top face: darker, more rust in broad patches and dark pits, so it doesn't read as a pale board
                top=np.clip((np.nan_to_num(p.normals())[:,2]-.3)*2,0,1); y=y*(1-.66*top)*np.clip(1+.55*n3(.10,21)+.3*n3(.35,22),.35,1.6); ru=np.clip(ru+np.clip(fbm(p.v/K,.018,4,23)*1.9,0,.5)*(1-.7*up),0,.85); up=up*(1-.35*top)
            c=y[:,None]*np.array([.95,1.,1.08]); c=c+np.array([.15,.152,.16])*(up**1.3)[:,None]; c=c*(1-.35*dn)[:,None]; p.col=c*(1-ru)[:,None]+np.array([.095,.036,.014])*(1 if p.name!='anvil' else (1-.62*top)[:,None])*ru[:,None]*np.clip(1+.4*n3(.6,7),.5,1.5)[:,None]; p.metal=.48*(1-.7*ru); p.rough=np.clip(.86-.12*up+.08*ru,.6,.95)
            if p.name=='anvil': ru=ru*.45; p.col=(y*1.05)[:,None]*np.array([.88,1.,1.16])*(1-.4*dn)[:,None]*(1-ru)[:,None]+np.array([.075,.030,.013])*ru[:,None]+np.array([.36,.36,.37])*(up**2.4)[:,None]; p.metal=.82*(1-.55*ru); p.rough=np.clip(.68-.30*up+.14*ru,.36,.9)
        elif kd=='haut': p.col=np.clip(p.col*np.array([1.62,1.86,1.45])*haut*(1.18 if getattr(p,'neu',False) else 1.),0,.6)
    return P
