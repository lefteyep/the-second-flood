"""Painted light and dark of the model sheet on the figure: every point takes the paint of the view it faces (front, side, back), only from its own class (fur, red cloth, dark leather); locks get the tone of the painted curl they lie on. Units: sheet pixels."""
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter as gf, map_coordinates, grey_dilation
K=.00243; BL='/mnt/project-files/footmen/bilder/v4/ember/paulo-entwuerfe/'
FUR={'collar','furC','furB','furA','furL','trimL','trimR','trimM','furC0','furB0','furA0','trimL0','trimR0','trimM0','furK','band0','kapuze'}; TUCH={'cape','lang','rock','sash','zunge','fahne','aermel'}; LED={'stiefel','hose','tunic','lappen','unter','schurz','tasche','haarkern','haarL','haar','zopfV','zopfH','bart','schiene','kappe','gurt','riemen'}; HOLZ={'maske'}
_C={}
def blatt(name):
    if name in _C: return _C[name]
    a=cv2.imread(BL+name)[:,:,::-1].astype(np.float32)/255.; bg=np.median(np.r_[a[:20].reshape(-1,3),a[-10:].reshape(-1,3)],0); m=np.abs(a-bg).max(-1)>.045; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0; l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); y=l@np.array([.3,.59,.11],np.float32); rg=l[...,0]/np.maximum(l[...,1],1e-4); kl=np.where(~m,-1,np.where((rg>3.2)&(l[...,0]>.03),1,np.where(y>.11,0,2))); D=[]
    for k in range(3):
        q=(kl==k).astype(np.float32); q=cv2.erode(q,np.ones((2,2))); n=lambda s:gf(q,s)+1e-4; s0=np.log(np.maximum(y,.004)); f=lambda s:gf(s0*q,s)/n(s); ref=np.average(s0[q>0]) if (q>0).any() else 0; D.append((q,np.clip((s0*q+f(1.5)*(1-q))-f(16),-.9,.8),np.clip(f(16)-ref,-.7,.6)*np.clip(n(16)*8,0,1)))
    _C[name]=(m,D); return _C[name]
def grenze(P,cx,dirs,m,row,z=(.94,1.06),ab=None,schr=.02):
    """best scale and shift of the figure on the sheet, by overlap of the outlines"""
    best=(-1,)
    H,W=m.shape; s2=m[::4,::4]
    for sc in np.arange(z[0],z[1]+.001,schr):
        for dz in range(-24,25,8):
            t=0; c=[]
            for c0,(h,_) in zip(cx,dirs):
                b=(-1,)
                for dx in range(-24,25,8):
                    u=np.round((c0+dx+h(P)*sc)/4).astype(int); v=np.round((row+dz-P[:,2]*sc)/4).astype(int); k=(u>=0)&(v>=0)&(u<s2.shape[1])&(v<s2.shape[0]); a=np.zeros(s2.shape,bool); a[v[k],u[k]]=1; x0,x1=max(int((c0-150)/4),0),int((c0+150)/4); lo=max(int((row+dz-P[:,2].max()*sc)/4)-3,0); hi=None if ab is None else int((row+dz-ab*sc)/4); A_,B_=a[lo:hi,x0:x1],s2[lo:hi,x0:x1]; o=(A_&B_).sum()/max((A_|B_).sum(),1); b=max(b,(o,dx))
                t+=b[0]; c.append(c0+b[1])
            if t>best[0]: best=(t,sc,row+dz,c)
    return best
DIRS=((lambda P:P[:,1],0),(lambda P:-P[:,0],1),(lambda P:-P[:,1],2))
def malen(parts,name,cx,row,skip=('itemR','itemL','flag'),fit=None,staerke=.85,sag=True,tief=14.,no=(),z=(.94,1.06),ab=None):
    m,D=blatt(name); L=[p for p in parts if p.bone not in skip]; P=np.concatenate([p.v[::max(1,len(p.v)//20000)] for p in L])/K
    if fit is None: q=grenze(P,cx,DIRS,m,row,z,ab); fit=q[1:]; print('blatt',name,'deckung',round(q[0]/3,3),'mass',[round(float(x),2) for x in np.hstack(q[1:])]) if sag else None
    sc,rw,c=fit; tiefe=[]; H,W=m.shape; al=np.concatenate([p.v for p in L])/K
    dep=(lambda P:P[:,0],lambda P:np.abs(P[:,1]),lambda P:-P[:,0])
    for i in range(3):
        u=np.clip(((c[i]+DIRS[i][0](al)*sc)/2).astype(int),0,W//2-1); v=np.clip(((rw-al[:,2]*sc)/2).astype(int),0,H//2-1); z=np.full((H//2,W//2),-1e4,np.float32); np.maximum.at(z,(v,u),dep[i](al)); tiefe.append(grey_dilation(z,(3,3)))
    def hole(P,N,k):
        w=np.stack([np.clip(N[:,0],0,1),np.abs(N[:,1]),np.clip(-N[:,0],0,1)],1)**2; w=w/np.maximum(w.sum(1,keepdims=True),1e-6); d=np.zeros(len(P)); g=np.zeros(len(P)); s=np.zeros(len(P))
        for i in range(3):
            Q=P if i!=1 else P*[1,1,1]; u=c[i]+DIRS[i][0](Q)*sc; v=rw-Q[:,2]*sc; b=tiefe[i][np.clip((v/2).astype(int),0,H//2-1),np.clip((u/2).astype(int),0,W//2-1)]; vis=np.clip(1-(b-dep[i](P)-tief)/8,0,1); q,de,gr=D[k]; f=lambda a:map_coordinates(a,[v,u],order=1,mode='nearest'); a=w[:,i]*vis*np.clip(f(q)*1.5-.2,0,1); d+=a*f(de); g+=w[:,i]*vis*f(gr); s+=a
        return d*staerke+g*.45,s
    for p in L:
        n=p.name; k=0 if n in FUR|HOLZ else 1 if n in TUCH else 2 if n in LED else None
        if k is None or n in no: continue
        if hasattr(p,'lk'):
            a,b,s=p.lk; V=p.v.reshape(a,b,s,3)[:,b//2].mean(1)/K; N=(p.sn.reshape(a,b*s,3)[:,0] if hasattr(p,'sn') else p.up); p.ton=np.exp(hole(V,N,k)[0]); continue
        N=p.normals(); d,_=hole(p.v/K,N,k)
        if k==1: d=np.where(p.team>.5,d*.8,d*.25)
        if n in HOLZ: d=d*.6
        p.col=np.clip(p.col*np.exp(np.clip(d,-1.1,.7))[:,None],.002,1.)
    return parts
