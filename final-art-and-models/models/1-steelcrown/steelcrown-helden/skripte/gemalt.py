"""Painted sheets back onto the figure. project(P, folder): for every sheet *-gemalt.png with camera json, each point takes the colour from
the views that see it best (facing, not covered by other parts, not at an outline); unseen points keep their own colour, matched in tone per part."""
import json,os,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,minimum_filter,distance_transform_edt
import view
SHEETS=('blatt1-koerper','blatt2-schild-schwert','blatt3-schraeg-von-oben'); LIGHT=1.15; TEAMGAIN=2.03; STEELGAIN=1.2
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def outline(folder,sheet):
    """overlap of the painted outline with ours (grey background): shared area / joined area"""
    im=np.asarray(Image.open(f'{folder}/{sheet}-gemalt.png').convert('RGB').resize((1672,941),Image.LANCZOS)).astype(int); m=np.asarray(Image.open(f'{folder}/{sheet}-maske.png'))>127
    from scipy.ndimage import binary_opening,binary_fill_holes; bg=np.median(im[:12].reshape(-1,3),0); g=binary_fill_holes(binary_opening(np.abs(im-bg).max(2)>16,iterations=1)); return (g&m).sum()/(g|m).sum()
def groups(P,label):
    if label.startswith('schild'): return [p for p in P if str(p.bone)=='itemL']
    if label.startswith('schwert'): return [p for p in P if str(p.bone)=='itemR']
    return [p for p in P if not(p.name in('mantle','shield','blade','guard','grip') or str(p.bone).startswith('item'))]
def splat(zb,p,x,y,z):
    """depth picture of whole faces, not only their corner points"""
    H,W=zb.shape; f=p.f if p.f.shape[1]==4 else np.c_[p.f,p.f[:,2]]; X,Y,Z=x[f],y[f],z[f]; n=np.maximum(np.ptp(X,1),np.ptp(Y,1)); n=np.clip(np.ceil(n*1.3).astype(int)+1,1,24)
    for k in np.unique(n):
        s=np.flatnonzero(n==k); t=(np.arange(k)+.5)/k if k>1 else np.array([.5])
        for a in t:
            for b in t:
                w=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]); ix=np.rint(X[s]@w).astype(int); iy=np.rint(Y[s]@w).astype(int); o=(ix>=0)&(ix<W)&(iy>=0)&(iy<H); np.maximum.at(zb,(iy[o],ix[o]),(Z[s]@w)[o].astype(np.float32))
def project(P,folder,suffix='-gemalt',log=print):
    acc={id(p):[np.zeros((len(p.v),3)),np.zeros(len(p.v))] for p in P}; nor={id(p):np.nan_to_num(p.normals()) for p in P}
    for sh in SHEETS:
        f=f'{folder}/{sh}{suffix}.png'
        if not os.path.exists(f): log('missing',sh); continue
        im=Image.open(f).convert('RGB'); k=im.width/1672; im=lin(np.asarray(im).astype(np.float32)/255); H,W=im.shape[:2]
        for c in json.load(open(f'{folder}/{sh}-kameras.json')):
            G=groups(P,c['name'])
            if not G: continue
            r,u,d=(np.array(c[x]) for x in('rechts','hoch','blick')); S=c['px_je_m']*k; X0,Y0=np.array(c['mitte_px'])*k; ca,cb=c['mitte_m']; pos={}; zb=np.full((H,W),-1e9,np.float32)
            for p in G:
                x=X0+(p.v@r-ca)*S-.5; y=Y0-(p.v@u-cb)*S-.5; z=p.v@d; pos[id(p)]=(x,y,z); ix,iy=np.clip(np.rint(x).astype(int),0,W-1),np.clip(np.rint(y).astype(int),0,H-1); np.maximum.at(zb,(iy,ix),z.astype(np.float32)); splat(zb,p,x,y,z)
            hit=zb>-1e8; edge=distance_transform_edt(hit)
            # depth jumps count as outlines too: painted lines there may sit a pixel off
            jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.05)&hit; dj=distance_transform_edt(~jump)
            for p in G:
                x,y,z=pos[id(p)]; ix,iy=np.clip(np.rint(x).astype(int),0,W-1),np.clip(np.rint(y).astype(int),0,H-1); vis=np.clip(1-(zb[iy,ix]-z-.006)/.008,0,1); face=np.clip((nor[id(p)]@d-.18)/.82,0,1)**2.2
                w=vis*face*np.clip((edge[iy,ix]-1)/3,0,1)*np.clip((dj[iy,ix]-.5)/2.5,.10,1); col=np.stack([map_coordinates(im[...,a],[y,x],order=1,mode='nearest') for a in range(3)],-1)/LIGHT; w=w**1.5; acc[id(p)][0]+=col*w[:,None]; acc[id(p)][1]+=w
    tot=got=0
    pass
    byname={}
    for p in P: byname.setdefault(p.name,[]).append(p)
    for n,L in byname.items():
        # tone of unseen points follows the painted ones of the same kind of part
        O=[];N=[]
        for p in L:
            c,w=acc[id(p)]; s=w>.01; c=np.where(s[:,None],c/np.maximum(w,1e-6)[:,None],0); f=np.clip(w/.05,0,1); t=p.team
            if p.team.max()>.5:   # blue paint becomes grey times team colour; how blue the paint is decides the mask, so that no blue is left on a red soldier
                b_=np.clip(((c[:,2]-c[:,0])/np.maximum(c[:,2],1e-3)-.25)/.40,0,1); t=p.team*(1-f)+b_*f; c=np.c_[c[:,:2],np.minimum(c[:,2],.80*c[:,1]*(1-b_)+c[:,2]*b_)]; g=(c/view.TEAM).mean(1,keepdims=True)*TEAMGAIN; c=c*(1-b_)[:,None]+np.repeat(g,3,1)*b_[:,None]; p._t=t
            else: p._t=None
            p._c,p._s,p._w=c,s,f; O.append(p.col[s]); N.append(c[s]); tot+=len(s); got+=s.sum()
        O,N=np.concatenate(O),np.concatenate(N); k=np.clip(np.median(N,0)/np.maximum(np.median(O,0),1e-3),.3,3) if len(O)>200 else np.ones(3)
        for p in L: w=p._w[:,None]; p.col=np.clip(p.col*k*(1-w)+p._c*w,0,1.5); p.team=p.team if p._t is None else p._t
    log(f'painted points {got/tot:.0%}'); return got/tot

def edges(p,it=14):
    """dirt that settles in hollows, metal worn bright on ridges: measured from the shape itself"""
    import copy; q=copy.copy(p); n=np.nan_to_num(p.normals()); q.v=p.v.copy(); q.smooth(it); h=((p.v-q.v)*n).sum(1); s=np.percentile(np.abs(h),88)+1e-6; return np.clip(h/s,-1,1)
def finish(P):
    steel=lambda p:p.mat=='steel' or p.name in('feather','scale','plate','helm','blade','guard','vambrace','buckle','rivets')
    for p in P:
        if p.name in('inner','suit','beak'): continue
        c=edges(p)
        if p.name=='helm':   # the grid of the helmet closes in one point at the crown: calm that spot
            import foot; r=np.hypot(p.v[:,0]-foot.px(foot.HC,0,0)[0],p.v[:,1]); hi=p.v[:,2]>foot.px(0,0,60)[2]; ring=hi&(r>.028)&(r<.05)
            if ring.sum()>50: k=np.clip((.034-r)/.016,0,1)*hi; c=c*(1-k); p.col=p.col*(1-k)[:,None]+np.median(p.col[ring],0)*k[:,None]
        up,dn=np.clip(c,0,1),np.clip(-c,0,1)
        if steel(p):
            m=p.metal>.4; k=np.where(m,STEELGAIN,1.)*(1+.30*up)*(1-.45*dn); p.col=p.col*k[:,None]; d=(.25*dn)[:,None]; p.col=p.col*(1-d)+np.array([.045,.030,.019])*d; p.rough=np.where(m,np.clip(.60-.14*up+.22*dn,.4,.95),np.clip(p.rough,.7,1)); p.metal=np.where(m,.45,0.)
        else: p.col=p.col*(1+.16*up-.34*dn)[:,None]; p.rough=np.clip(p.rough,.8,1)
