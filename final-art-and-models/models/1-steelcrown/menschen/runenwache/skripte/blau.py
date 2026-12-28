"""Colour of the crossbowman straight from his model sheet (front, left side, back; the side also mirrored for equal parts).
Every material only takes pixels of its own kind, so a small shift never puts blue cloth on leather or grey background on the figure."""
import numpy as np
from PIL import Image
from scipy.ndimage import label,map_coordinates,minimum_filter,distance_transform_edt,binary_opening,binary_fill_holes,binary_erosion,binary_dilation,gaussian_filter
import view,gemalt,arm
from ek import *
KS=arm.KS; SHEET='/root/w/ab/blatt.png'; LIGHT=1.0; W_L=A(.2126,.7152,.0722)
BLUEP=('hood','cowl','sash'); SKINP=('face','hand','neck'); SYM=('hood','cowl','jacket','sleeve','vambrace','trouser','boot','sole','strap','buckle','belt','face','hand','hair','eye')
CFG={'sheet':SHEET,'front':255.,'side':621.-3/.97,'back':998.,'art':'crossbow','rel':{'vambrace':.18,'quiver':.25,'boot':.6,'trouser':.7,'cowl':.7,'hood':.8}}
def load():
    raw=np.asarray(Image.open(CFG['sheet']).convert('RGB').resize((1672,941))).astype(np.float32)/255; im=gemalt.lin(raw); bg=np.median(raw[:10].reshape(-1,3),0); fg=np.abs(raw-bg).max(2)>.045; full=binary_fill_holes(fg); lb,_=label(full&~fg); gr=np.bincount(lb.ravel()); fg=fg|((lb>0)&(gr[lb]<60)); fg=binary_opening(fg,iterations=2); fg=binary_erosion(fg,iterations=2); fg[:,1235:]=fg[:,1235:]&bool(CFG.get('wide'))
    bl=(raw[...,2]>raw[...,0]*1.12)&(raw[...,2]>.10); yy=np.arange(raw.shape[0])[:,None]*np.ones((1,raw.shape[1])); xx=np.arange(raw.shape[1])*np.ones((raw.shape[0],1)); box=lambda x0,x1,y0,y1:(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)
    if CFG['art']=='crossbow':
        sk=(raw[...,0]>.36)&(raw[...,0]>raw[...,2]*1.25)&(raw[...,0]>raw[...,1]*1.10); head=yy<165; hands=(yy>408)&(yy<505); skin=np.where(head,(fg&~bl),hands&sk)&(head|hands)
        steel=(box(303,404,146,262)|box(588,692,146,262)|box(853,957,140,262))&fg&~bl; steel=binary_opening(steel,iterations=2); br=~steel&~(sk&(hands|head))&~box(562,630,408,508)&~(head&(box(205,312,0,165)|box(555,605,0,140)))
        M={'blue':fg&bl&~binary_dilation(steel,iterations=7),'skin':binary_erosion(fg&skin,iterations=2),'steel':steel,'rest':fg&~bl&br,'alles':fg}
    else: M=CFG['masks'](raw,fg,bl,box)
    out={}
    for k,m in M.items():
        d,ix=distance_transform_edt(~m,return_indices=True); q=im[ix[0],ix[1]]; out[k]=(np.where((d>0)[...,None],np.stack([gaussian_filter(q[...,a],1.) for a in range(3)],-1),im),d)
    return out
klass=lambda p:'alles' if p.name=='padstrap' else 'steel' if p.name=='feather' else 'blue' if p.name in BLUEP else 'skin' if p.name in SKINP else 'rest'
VIEWS=[('f',A(0,1,0),A(1,0,0),258.,None),('s',A(-1,0,0),A(0,1,0),621.-3/.97,None),('r',A(-1,0,0),A(0,-1,0),621.-3/.97,SYM),('b',A(0,-1,0),A(-1,0,0),995.,None)]
VIEWS0=list(VIEWS)
def fill(p,ac):
    """places the sheet never shows (under the arm, behind the feathers) borrow the paint of the same part: first mirrored, then further round the body"""
    from scipy.spatial import cKDTree
    if p.name not in('cowl','hood','jacket','trouser','sash','belt','boot'): return
    c,w=ac; good=np.flatnonzero(w>.10); need=np.flatnonzero(w<.05)
    if len(good)<300 or not len(need): return
    cx=np.median(p.v[:,0]) if p.bone[-1] in 'LR' else arm.P3(0,0,0)[0]; cy=np.median(p.v[:,1]) if p.bone[-1] in 'LR' else 0.; al=p.v-A(cx,cy,0); rr=np.hypot(al[:,0],al[:,1])+1e-6; nn=np.nan_to_num(p.normals()); io=.04*np.sign((nn[:,:2]*al[:,:2]).sum(1)); al[:,:2]*=(.10/rr)[:,None]; good=good[::max(1,len(good)//60000)]; T=cKDTree(np.c_[al,io][good]); q=al[need]; io=io[need]; left=np.ones(len(need),bool); newc=np.zeros((len(need),3))
    for m,ang in [(-1,0)]+[(m,a*g) for a in (30,45,60,80,100,130,160) for g in(1,-1) for m in(1,-1)]:
        i=np.flatnonzero(left)
        if not len(i): break
        a=np.radians(ang); x=q[i]*A(1,m,1); x=np.stack([x[:,0]*np.cos(a)-x[:,1]*np.sin(a),x[:,0]*np.sin(a)+x[:,1]*np.cos(a),x[:,2],io[i]],1); d,j=T.query(x,k=3,workers=-1,distance_upper_bound=.008); ok=np.isfinite(d[:,2]); g=good[j[ok]]; e=1/(d[ok]+1e-4)**2; e/=e.sum(1,keepdims=True); newc[i[ok]]=((c[g]/w[g][...,None])*e[...,None]).sum(1); left[i[ok]]=False
    i=np.flatnonzero(left)
    k=1-w[need]/.05; k[i]=0; c[need]=c[need]+newc*(k*.05)[:,None]; w[need]=w[need]+k*.05
def project(P,log=print):
    global VIEWS; KS=CFG.get('KS',arm.KS); GY=CFG.get('ground',908.); VIEWS=CFG.get('views') or [(v[0],v[1],v[2],CFG[{'f':'front','b':'back'}.get(v[0],'side')],v[4]) for v in VIEWS0]; I=load(); H,W=941,1672; k=2; acc={}
    nor={id(p):np.nan_to_num(p.normals()) for p in P}
    for p in P: acc[id(p)]=[np.zeros((len(p.v),3)),np.zeros(len(p.v))]
    for vn,r,d,X0,only in VIEWS:
        zb=np.full((H*k,W*k),-1e9,np.float32); pos={}
        for p in P:
            x,y=[q*k for q in r(p.v)] if callable(r) else ((X0+(p.v@r)/KS)*k,(GY-p.v[:,2]/KS)*k) if r is not None else [q*k for q in CFG['topf'](p.v)]; z=p.v@d; pos[id(p)]=(x,y,z); gemalt.splat(zb,p,x,y,z)
        hit=zb>-1e8; jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.05)&hit; dj=distance_transform_edt(~jump)
        for p in P:
            if only and p.name not in CFG.get('sym',only): continue
            if p.name in('inner','eye','padstrap','padstud','faden') or p.name in CFG.get('skip',()): continue
            x,y,z=pos[id(p)]; ix,iy=np.clip(np.rint(x).astype(int),0,W*k-1),np.clip(np.rint(y).astype(int),0,H*k-1); vis=np.clip(1-(zb[iy,ix]-z-.006)/.008,0,1); face=np.clip((nor[id(p)]@d-.18)/.82,0,1)**2.2
            im,dd=I[CFG.get('klass',klass)(p)]; x=x/k; y=y/k; c=np.stack([map_coordinates(im[...,a],[y,x],order=1,mode='nearest') for a in range(3)],-1); ds=map_coordinates(dd.astype(np.float32),[y,x],order=1,mode='nearest')
            w=(vis*face*np.clip((dj[iy,ix]-.5)/5,.10,1)*np.exp(-(ds/9.)**2))**1.5
            if p.name in('feather',) and vn=='s': w=w*3
            acc[id(p)][0]+=c/LIGHT*w[:,None]; acc[id(p)][1]+=w
    for p in P: fill(p,acc[id(p)])
    G={}
    for p in P: G.setdefault('metal' if p.name in('buckle','rivets') else 'leather' if p.name in('strap','belt','vambrace','pouch','quiver') else p.name,[]).append(p)
    tot=got=0
    for n,L in G.items():
        O=[];N=[]
        for p in L:
            c,w=acc[id(p)]; s=w>.01; c=np.where(s[:,None],c/np.maximum(w,1e-6)[:,None],0); f=np.clip(w/.05,0,1); t=p.team
            if p.name in BLUEP: b_=np.clip(((c[:,2]-c[:,0])/np.maximum(c[:,2],1e-3)-CFG.get('bl',(.18,.34))[0])/CFG.get('bl',(.18,.34))[1],0,1); t=p.team*(1-f)+b_*f; g=(c@W_L/(view.TEAM@W_L))[:,None]*1.15; c=c*(1-b_)[:,None]+np.repeat(g,3,1)*b_[:,None]
            p._t,p._c,p._w=t,c,f; O.append(p.col[s]); N.append(c[s]); tot+=len(s); got+=s.sum()
        O,N=np.concatenate(O),np.concatenate(N); N=N if len(N) else np.ones((1,3)); O=O if len(O) else np.ones((1,3)); k_=np.ones(3) if n[:3]=='pad' else np.clip(np.median(N,0)/np.maximum(np.median(O,0),1e-3),.2,4) if len(O)>200 else np.ones(3)
        for p in L: w=p._w[:,None]; p.col=np.clip(p.col*k_*(1-w)+p._c*w,0,1.5); p.team=p._t
        log(n,len(L),'seen %.0f%%'%(100*len(O)/sum(len(p.v) for p in L)),'tone',np.round(k_,2))
    global TONE; TONE={n:p for n,p in ((p.name,p) for p in P)}
    log('from the sheet %.0f%%'%(100*got/tot))
def relief(P,px_=1.6):
    """what is painted light stands out, what is painted dark lies deep: the creases of the sheet become real shape"""
    import copy
    for p in P:
        if p.name not in('hood','cowl','sash','jacket','sleeve','trouser','boot','vambrace','tunic','coat','kopf','decke','sattel'): continue
        l=np.log(np.maximum(p.col@W_L,.004)); q=copy.copy(p); q.v=np.stack([l,l,l],1); q.smooth(3); a=q.v[:,0].copy(); q.smooth(60); h=np.clip((a-q.v[:,0])/.5,-1,1); n=np.nan_to_num(p.normals()); p.v=p.v+n*(h*px_*CFG.get('rel',{}).get(p.name,1.)*CFG.get('KS',KS)*np.clip(p._w,0,1))[:,None]

def bogen(P):
    """the crossbow has its own two pictures on the sheet: from above and from the side"""
    raw=np.asarray(Image.open(SHEET).convert('RGB')).astype(np.float32)/255; im=gemalt.lin(raw); fg=np.abs(raw-np.median(raw[:10].reshape(-1,3),0)).max(2)>.045; fg=binary_erosion(binary_opening(fg,iterations=1),iterations=1); d_,ix=distance_transform_edt(~fg,return_indices=True); im=im[ix[0],ix[1]]; at=arm.FI*[1,-1,1]; ax,up,rt=arm.SWA,arm.UPV,arm.RTV
    B=[p for p in P if getattr(p,'xb',0)]; L=[(p,(p.v-at)@ax/arm.KB+arm.GRIP[0],(p.v-at)@rt/arm.KB,(p.v-at)@up/arm.KB+arm.GRIP[1],np.nan_to_num(p.normals())) for p in B]; acc=[[np.zeros((len(p.v),3)),np.zeros(len(p.v))] for p in B]
    for d,fx,fy in ((up,lambda s,r,u:1436+r*1.03,lambda s,r,u:448-s),(rt,lambda s,r,u:1245+.943*s,lambda s,r,u:505-.943*u),(-rt,lambda s,r,u:1245+.943*s,lambda s,r,u:505-.943*u)):
        zb=np.full((941*2,1672*2),-1e9,np.float32)
        for p,s,r,u,n in L: gemalt.splat(zb,p,fx(s,r,u)*2,fy(s,r,u)*2,p.v@d)
        for (p,s,r,u,n),a in zip(L,acc):
            x,y=fx(s,r,u),fy(s,r,u); iy,ix_=np.clip(np.rint(y*2).astype(int),0,1881),np.clip(np.rint(x*2).astype(int),0,3343); vis=np.clip(1-(zb[iy,ix_]-p.v@d-.004)/.006,0,1); w=vis*np.clip((n@d-.25)/.75,0,1)**2*np.exp(-(map_coordinates(d_.astype(np.float32),[y,x],order=1,mode='nearest')/4.)**2); c=np.stack([map_coordinates(im[...,k],[y,x],order=1,mode='nearest') for k in range(3)],-1); a[0]+=c*w[:,None]; a[1]+=w
    G={}
    for (p,*_),a in zip(L,acc): G.setdefault('wood' if p.name=='stock' else 'metal' if p.metal.mean()>.3 else p.name,[]).append((p,a))
    for n,Q in G.items():
        s=[a[1]>.03 for _,a in Q]; N=np.concatenate([a[0][i]/a[1][i][:,None] for (_,a),i in zip(Q,s)]); O=np.concatenate([p.col[i] for (p,_),i in zip(Q,s)]); k=np.clip(np.median(N,0)/np.median(O,0),.1,4) if len(N)>50 else 1.; print('crossbow',n,np.round(k,2))
        for (p,a),i in zip(Q,s): f=np.clip(a[1]/.12,0,1)[:,None]*(p.name not in('string','bolt')); p.col=p.col*k*(1-f)+a[0]/np.maximum(a[1],1e-6)[:,None]*f
