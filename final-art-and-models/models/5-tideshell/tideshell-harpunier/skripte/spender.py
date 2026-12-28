"""Colours for a Tideshell figure without its own painted sheets: from the painted soldier (same parts: nearest painted point; new parts: patches of his painted sheet laid on from three sides)
and, for the claws, straight from the close-up on the claw fighter's sheet. Writes the same data as maler_t.paint, so painted sheets can take its place at any time (malt_*.py)."""
import pickle,numpy as np,maler_t
from maler_t import KIND,lin,CLOTH,LIGHT,RELIEF
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
from sd import noise,fbm,K
S0=472.7
def img(f): return lin(np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255).astype(np.float32)
B1=img('/root/w/bl/blatt1-koerper-gemalt.png'); SK=img('/root/w/paket_k/vorlage-scherenkaempfer.png')
def flat(a,s,much=1.):      # takes the painted light out of a patch, keeps the detail
    l=a.mean(2); g=np.stack([gaussian_filter(l,s,mode='mirror')]*3,-1); return a*(np.median(l)/g)**much
def patch(a,box,s=22,much=.8): x0,y0,x1,y1=box; return flat(a[y0:y1,x0:x1],s,much)/LIGHT
PA={'schale':[patch(B1,(236,232,384,318)),patch(B1,(702,474,762,562)),patch(B1,(138,712,232,786))],'leder':[patch(B1,(936,738,1008,812)),patch(B1,(976,398,1172,420))],'wolle':[patch(B1,(1146,628,1226,670))],
    'eisen':[patch(B1,(140,872,206,900)),patch(B1,(616,490,664,512))],'tuch':[patch(B1,(976,210,1160,320),30,.5)],'seil':[patch(B1,(976,430,1206,440))],'horn':[patch(B1,(938,474,966,560))]}
SKP=patch(SK,(1350,482,1480,538),14,1.)
from scipy.ndimage import maximum_filter,uniform_filter,binary_opening
_g=np.asarray(Image.open('/root/w/paket_k/vorlage-scherenkaempfer.png').convert('RGB')).astype(float); _b=binary_opening((np.ptp(_g,2)<9)&(np.abs(_g.mean(2)-118)<16)&(np.stack([uniform_filter(_g.mean(2)**2,5)-uniform_filter(_g.mean(2),5)**2])[0]<12),iterations=4); BG=gaussian_filter(maximum_filter(_b.astype(np.float32),15),2)      # grey background of the sheet and its rim
def wrap(x,n): x=np.mod(x,2*n-2); return np.where(x>n-1,2*n-2-x,x)
def lay(im,V,N,S,off,seed):
    """patch laid on from three sides, mirrored at its borders, slightly bent so that repeats don't line up"""
    h,w=im.shape[:2]; W=np.abs(N)**5+1e-6; W/=W.sum(1,keepdims=True); D=np.stack([noise(V/K,.012,seed+i) for i in range(3)],1)*.035; P=(V+D)*S+off; C=0
    for k,(a,b) in enumerate(((1,2),(0,2),(0,1))): u,v=wrap(P[:,a]+37*k,w),wrap(-P[:,b]+19*k,h); C=C+np.stack([map_coordinates(im[...,q],[v,u],order=1,mode='nearest') for q in range(3)],-1)*W[:,k:k+1]
    return C
def cover(kind,p,seed):
    L=PA[kind]; N=np.nan_to_num(p.normals()); C=[lay(q,p.v,N,S0,np.array([31.,17.,53.])*(i+1)+seed*11,seed+i) for i,q in enumerate(L)]
    m=np.median(C[0].mean(1)); C=[c*(m/np.median(c.mean(1))) for c in C]; w=np.stack([np.exp(4*noise(p.v/K,.028,90+seed+i)) for i in range(len(L))],1); w/=w.sum(1,keepdims=True); return sum(c*w[:,i:i+1] for i,c in enumerate(C))
# close-up of the great claw: points of the picture (crop at 1160,240, doubled) and where they lie on the claw (along, opening)
MK=[((12,274),(270,-50)),((36,450),(254,-108)),((612,352),(98,-26)),((965,330),(6,66)),((560,650),(24,-66)),((760,90),(60,86)),((540,60),(118,92)),((330,75),(180,72)),((150,150),(230,36)),((330,190),(176,22)),((480,250),(136,8)),((390,650),(88,-108)),((210,590),(152,-140)),((90,520),(214,-134)),((460,440),(128,-62)),((260,480),(188,-92)),((800,540),(-20,10)),((700,240),(86,40))]
def closeup():
    a=np.array([m[1] for m in MK],float); b=np.array([m[0] for m in MK],float)/2+np.array([1160.,240.]); return RBFInterpolator(a,b,smoothing=30.,kernel='thin_plate_spline')
def claws(P,sh):
    import kralle as k; f=closeup(); I=flat(SK,16,.85)/LIGHT
    for p in P:
        if p.name not in('claw','finger'): continue
        L=str(p.bone)[-1]; q=k.loc_(L)(p.v/K); N=np.nan_to_num(p.normals())@np.linalg.inv(k.fr(L)); G=np.mgrid[-70:290:5.,-170:120:5.]; X=f(G.reshape(2,-1).T); X=X.reshape(*G.shape[1:],2); ij=[(q[:,0]+70)/5,(q[:,1]+170)/5]; xy=[map_coordinates(X[...,j],ij,order=1,mode='nearest') for j in(0,1)]
        c=np.stack([map_coordinates(I[...,j],[xy[1],xy[0]],order=1,mode='nearest') for j in range(3)],-1); bad=map_coordinates(BG,[xy[1],xy[0]],order=1,mode='nearest')
        s=lay(SKP,p.v,np.nan_to_num(p.normals()),584.*(1.15/k.SC[L])**.35,np.array([11.,5.,23.]),7); w=np.clip((np.abs(N[:,2])-.35)/.35,0,1)*(1-bad); s*=np.median(c.mean(1))/max(np.median(s.mean(1)),1e-4)
        t=np.clip((q[:,0]-185)/70,0,1)[:,None]; s=s*(1-t)+s*np.array([1.05,.80,.55])*t; c=c*(np.clip(c.mean(1),1e-4,9)/np.median(c.mean(1)))[:,None]**-.38; h=(1-t*.55)*c+t*.55*np.median(c.mean(1))*np.array([1.32,.98,.62]); p.col=h*w[:,None]+s*(1-w[:,None]); p.col=p.col*sh/np.median(p.col.mean(1))
def paint(P,unwarp=None,log=print,keep=()):
    donor=pickle.load(open('/root/w/roh.pkl','rb')); D={}
    for p in donor: D.setdefault(p.name,[]).append(p)
    T={k:(cKDTree(np.concatenate([p.v for p in L])),np.concatenate([p.col for p in L]),np.concatenate([p.team for p in L])) for k,L in D.items() if k not in('ring',)}; ring=np.median(np.concatenate([p.col for p in D['ring']]),0); del donor,D; how={}
    sh=np.median(cover('schale',next(p for p in P if p.name=='chest'),1).mean(1))
    for i,p in enumerate(P):
        kd=KIND.get(p.name,p.name); Q=p.v if unwarp is None else unwarp(p.v); old=p.col
        if p.name in keep or kd in('auge','haut','haar','holz'): how[p.name]='own'; continue
        if p.name in('claw','finger'): how[p.name]='close-up'; continue
        if p.name in T and p.name!='boss':
            t,c,te=T[p.name]; d,j=t.query(Q,3,workers=-1); far=np.median(d[:,0])
            if far<(.004 if kd=='schale' else .012) or (len(p.v)<4000 and kd not in('schale','tuch','pocken','horn')):
                w=1/(d+.0008)**2; w/=w.sum(1,keepdims=True); p.col=(c[j]*w[...,None]).sum(1); p.team=(te[j]*w).sum(1) if kd=='tuch' else p.team; how[p.name]=f'soldier {far*1000:.0f} mm'
                g=np.clip((d[:,0]-.012)/.02,0,1); c_=p.col; g=np.maximum(g,0 if kd=='tuch' else np.clip(((np.minimum(c_[:,1],c_[:,2])-c_[:,0])/np.maximum(c_[:,1],1e-3)-.15)/.2,0,1))      # cloth paint that had slipped onto other parts
                if g.max()>0 and kd in PA and kd!='tuch' and len(p.v)>500: p.col=p.col*(1-g[:,None])+cover(kd,p,i%7)*g[:,None]
                continue
        if kd=='ring': p.col=np.broadcast_to(ring,p.v.shape)*(old.mean(1)/np.median(old.mean(1)))[:,None]; how[p.name]='tone'; continue
        if kd in('pocken','horn') or kd not in PA: how[p.name]='own'; continue
        c=cover(kd,p,i%7); tm=p.team.copy()
        if kd=='tuch': l=c.mean(1); p.col=(CLOTH*np.clip(l/np.median(l),.05,4)**1.25)[:,None]*np.ones(3); p.team=np.clip(tm,0,1); how[p.name]='patch'; continue
        p.col=c; how[p.name]='patch'
        if p.name in maler_t.BAND: b=np.clip(tm,0,1)[:,None]; l=c.mean(1); p.col=c*(1-b)+(CLOTH*1.7*np.clip(l/np.median(l),.2,3))[:,None]*b; p.team=tm
    if any(p.name=='claw' for p in P): claws(P,sh)
    log(how); return P
def light(P,pk):
    pickle.dump(P,open(pk,'wb'),4); maler_t.finish(P)
    for p in P:      # claws: lighter than the plates, tips and teeth turn to ochre horn as on the sheet
        if p.name in('knob','limb','spike'): m=p.col.mean(1)[:,None]; p.col=np.clip(m*np.array([1.30,.99,.66])*(1.1 if p.name!='spike' else 1.),0,1)
        if KIND.get(p.name,p.name)=='tuch':      # calmer wool: no white threads, no grey specks in the team colour
            tm=np.broadcast_to(np.asarray(p.team,float).ravel(),len(p.v)); w=np.clip((tm-.25)/.2,0,1); m=p.col.mean(1); r=np.clip(m/np.median(m[tm>.6]),.05,9); g=np.where(r>1,r**-.55,r**-.22); p.col=np.clip(p.col*(1+w*(g-1))[:,None],0,1); p.team=np.maximum(tm,w*.94)
        if p.name=='barn': p.col=p.col*np.array([1.08,1.,.86])
        if p.name=='blade': p.col=np.clip(p.col*1.9,0,.5); p.rough=np.clip(p.rough-.12,.5,1)
        if p.name in('claw','finger'):
            import kralle as k; u=k.loc_(str(p.bone)[-1])(p.v/K)[:,0]; t=np.clip((u-112+18*noise(p.v/K,.05,78))/88,0,1)[:,None]; m=p.col.mean(1); p.col=np.clip(p.col*np.array([1.20,1.09,.96])*(1-t)+t*(.18*p.col*1.2+.98*np.median(m)*np.clip(m/np.median(m),.5,1.5)[:,None]*np.array([1.62,1.12,.62])),0,1)
    return P
