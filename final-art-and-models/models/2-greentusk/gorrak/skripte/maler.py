"""Painted sheets -> colours of the sculpted orc. paint(parts): every point takes its colour from the views that see it best (facing, not covered, not at an outline);
points no view sees take the colour of the nearest painted points of the same kind of part. Red paint becomes grey x team colour, the share of red is the team mask."""
import os,json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,minimum_filter,distance_transform_edt,gaussian_filter
from scipy.spatial import cKDTree
from gemalt_splat import splat
DIR=os.environ.get('BLATT_DIR','/root/w/bl'); SHEETS=(('blatt1-koerper',1.),('blatt3-schraeg-von-oben',1.),('blatt2-schild-axt',1.),('blatt4-kopf',4.)); LIGHT=1.15; CLOTH=float(os.environ.get('CLOTH','.30')); RELIEF=.55*.0031
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
SKIP=lambda p,l: False      # parts that only cover others in this view, but take no paint from it
def group(P,l):
    b=lambda p:str(p.bone)
    if l.startswith('schild'): return [p for p in P if b(p)=='itemL']
    if l.startswith('axt'): return [p for p in P if b(p)=='itemR']
    if l.startswith('kopf'): return [p for p in P if b(p) in('head','jaw')]
    return [p for p in P if not b(p).startswith('item')]
KIND=dict(head='haut',body='haut',arm='haut',cape='tuch',loinF='tuch',loinB='tuch',sash='tuch',knot='tuch',tail='tuch',wrap='tuch',anvil='eisen',plate='eisen',chain='eisen',shield='eisen',strip='eisen',rivet='eisen',axehead='eisen',axeblade='eisen',griff='eisen',mane='haar',beard='haar',fur='fell',claw='kralle',strap='leder',band='leder')
def project(P,log=print):
    acc=[[np.zeros((len(p.v),3)),np.zeros(len(p.v)),np.zeros(len(p.v))] for p in P]; ix_={id(p):i for i,p in enumerate(P)}; nor=[np.nan_to_num(p.normals()) for p in P]
    for sh,gain in SHEETS:
        f=f'{DIR}/{sh}-gemalt.png'
        if not os.path.exists(f): log('missing',sh); continue
        im=Image.open(f).convert('RGB'); k=im.width/1672; im=lin(np.asarray(im).astype(np.float32)/255); H,W=im.shape[:2]; lum=im.mean(2); hp=np.log(lum+.01)-gaussian_filter(np.log(lum+.01),5*k)
        for c in json.load(open(f'{DIR}/{sh}-kameras.json')):
            r,u,d=(np.array(c[x]) for x in('rechts','hoch','blick')); S=c['px_je_m']*k; X0,Y0=np.array(c['mitte_px'])*k; ca,cb=c['mitte_m']; pos={}; zb=np.full((H,W),-1e9,np.float32); G=group(P,c['name'])
            for p in G:
                x=X0+(p.v@r-ca)*S-.5; y=Y0-(p.v@u-cb)*S-.5; z=p.v@d; pos[id(p)]=(x,y,z); splat(zb,p.f,x,y,z)
            hit=zb>-1e8; edge=distance_transform_edt(hit); jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.05)&hit; dj=distance_transform_edt(~jump)
            for p in G:
                if SKIP(p,c['name']): continue
                i=ix_[id(p)]; x,y,z=pos[id(p)]; a,b=np.clip(np.rint(x).astype(int),0,W-1),np.clip(np.rint(y).astype(int),0,H-1); thin=p.name in('mane','beard','fur','chain')
                vis=np.clip(1-(zb[b,a]-z-(.012 if thin else .006))/.010,0,1); face=np.clip((nor[i]@d-.12)/.88,0,1)**2.2; face=face*.7+.3*vis if thin else face
                w=vis*face*np.clip((edge[b,a]-1)/3,.05 if thin else 0,1)*np.clip((dj[b,a]-.5)/2.5,.10,1); w=gain*w**1.5; col=np.stack([map_coordinates(im[...,q],[y,x],order=1,mode='nearest') for q in range(3)],-1)/LIGHT
                if KIND.get(p.name)=='haut' and not c['name'].startswith('kopf'): sat=(col.max(1)-col.min(1))/np.maximum(col.max(1),1e-3); w=w*np.clip((sat-.30)/.15,.03,1)      # nails painted where the shape has none
                acc[i][0]+=col*w[:,None]; acc[i][1]+=w; acc[i][2]+=w*map_coordinates(hp,[y,x],order=1,mode='nearest')
    return acc
def paint(P,log=print):
    acc=project(P,log); K_={}
    for i,p in enumerate(P): K_.setdefault(KIND.get(p.name,p.name),[]).append(i)
    n=g=0
    for kind,I in K_.items():
        V=np.concatenate([P[i].v for i in I]); C=np.concatenate([acc[i][0] for i in I]); w=np.concatenate([acc[i][1] for i in I]); h=np.concatenate([acc[i][2] for i in I]); old=np.concatenate([P[i].col for i in I]); s=w>.02; n+=len(s); g+=s.sum()
        if s.sum()<30: log('unpainted kind',kind); continue
        C=C/np.maximum(w,1e-6)[:,None]; h=h/np.maximum(w,1e-6)*np.clip(w/.05,0,1); f=np.clip(w/.05,0,1)[:,None]; q=np.flatnonzero(s); q=q[::max(1,len(q)//60000)]; far=np.flatnonzero(f[:,0]<1); D,J=cKDTree(V[q]).query(V[far],12); W=1/(D+.01)**2; fill=(C[q][J]*W[...,None]).sum(1)/W.sum(1)[:,None]
        # keep the own fine shading of unseen points
        ol=old[far].mean(1); m=np.clip((ol/max(np.median(old.mean(1)),1e-4)),.6,1.5)[:,None] if kind in('haar','fell') else 1.; C[far]=C[far]*f[far]*s[far,None]+fill*m*(1-f[far]*s[far,None]); a=0
        for i in I:
            p=P[i]; b=a+len(p.v); c=C[a:b].copy()
            if kind=='tuch':
                red=np.clip(((c[:,0]-c[:,1:].max(1))/np.maximum(c[:,0],1e-3)-.30)/.35,0,1); lu=c@np.array([.75,.15,.10]); lm=np.median(lu[red>.5]) if (red>.5).any() else .05; lu=lm*np.clip(lu/lm,.05,4)**1.45; p._lu=lu; c=c*(1-red)[:,None]+lu[:,None]*red[:,None]; p.team=red
            if kind=='haut':      # arms back from brown to olive, head and body the same green
                r,gr,bl=c[:,0],c[:,1],c[:,2]; q=r/np.maximum(gr,1e-4); t=np.where(q>.80,.80+(q-.80)*.35,q); t=np.where(t<.70,.70-(.70-t)*.4,t); hn=c.mean(1); c[:,0]=np.where(q<1.5,gr*t,r); c*=(hn/np.maximum(c.mean(1),1e-4))[:,None]
            if kind=='haut': p.v=p.v+p.normals()*(np.clip(h[a:b],-.7,.5)*RELIEF)[:,None]
            p.col=np.clip(c,0,1.5); a=b
    L=[P[i] for i in K_.get('tuch',[])]; k=CLOTH/max(np.median(np.concatenate([p._lu for p in L])),1e-3)
    for p in L: p.col=np.clip(p.col*(1-p.team+p.team*k)[:,None],0,1)
    log(f'painted points {g/n:.0%}, cloth gain {k:.2f}'); finish(P); return P
def edges(p,it=14):
    import copy; q=copy.copy(p); n=np.nan_to_num(p.normals()); q.v=p.v.copy(); q.smooth(it); h=((p.v-q.v)*n).sum(1); s=np.percentile(np.abs(h),88)+1e-6; return np.clip(h/s,-1,1)
def finish(P):
    for p in P:
        kd=KIND.get(p.name,p.name)
        if kd in('haar','fell','eye','tooth'): p.rough=0*p.rough+(.25 if kd=='eye' else .75); continue
        c=edges(p); up,dn=np.clip(c,0,1),np.clip(-c,0,1)
        if kd=='eisen': p.col=p.col*((1+.45*up)*(1-.40*dn))[:,None]; p.rough=np.clip(.62-.16*up+.2*dn,.42,.95); p.metal=0*p.metal+.45
        elif kd=='haut': p.col=p.col*(1+.14*up-.30*dn)[:,None]; p.rough=np.clip(.66-.08*up+.12*dn,.5,.9)
        else: p.col=p.col*(1+.16*up-.32*dn)[:,None]; p.rough=np.clip(p.rough,.75,1)
