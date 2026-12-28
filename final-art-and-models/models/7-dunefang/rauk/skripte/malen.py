"""The painted head sheet laid onto Rauk's head: front and left profile, matched by landmarks (thin plate spline), as colour and as fine relief."""
import numpy as np,rauk
from sdr import *
from PIL import Image,ImageFilter
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import map_coordinates
SHEET='/mnt/project-files/footmen/bilder/v4/dune/paulo/koepfe-rauk.png'      # places in the sheet come straight from schnauze.back()
import schnauze as sn
_d=None; WARM=np.array([1.07,.98,.85])      # the game's cool shade turns the painted brown grey
def data():
    global _d
    if _d is None:
        im=Image.open(SHEET).convert('RGB'); a=np.asarray(im)/255.; lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); L=np.asarray(im.convert('L'),float); hp=(L-np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(7)),float))/40; from scipy.ndimage import binary_dilation,gaussian_filter; sat=lin.max(-1)-lin.min(-1); lm=lin.mean(-1); m=(sat<.02)&(lm>.15)&(lm<.33); from scipy.ndimage import binary_opening; m=binary_dilation(binary_opening(m,iterations=2),iterations=5); _d=(lin,hp,gaussian_filter(m.astype(float),1.))
    return _d
def look(P,N,relief=False):
    """P points, N normals (px, bind pose after hwarp): colour, trust 0..1, relief"""
    lin,hp,gr=data(); u_,y_,v_=sn.back(P); n=N@sn.T; uf=np.c_[288+np.clip(y_,-235,235),sn.vf(v_)]; us=np.c_[u_,v_]
    wf=np.clip(n[:,0]+.10,0,1)**2; ws=np.clip(np.abs(n[:,1])+.05,0,1)**2*1.1+.02; front=sst(690,640,u_)*sst(48,26,np.abs(y_)); wf=wf+front*.6
    def g(u,x0,y0,x1,y1): return ((u[:,0]>x0)&(u[:,0]<x1)&(u[:,1]>y0)&(u[:,1]<y1))*1.
    def smp(im,u): return map_coordinates(im,[u[:,1],u[:,0]],order=1,mode='nearest')
    def bg(u): c=np.stack([smp(lin[...,i],u) for i in range(3)],1); return c,(1-2*smp(gr,u)).clip(0,1)      # the grey ground of the sheet
    cf,bf=bg(uf); cs,bs=bg(us); wf=wf*g(uf,50,20,535,540)*bf; ws=ws*g(us,540,20,1125,545)*bs; yel=lambda c:1-((c[:,0]>c[:,2]*4.2)&(c[:,0]>.16)); wf*=yel(cf); ws*=yel(cs); t=wf+ws+1e-6
    ws*=1-sst(-4,4,v_-sn.vchin(u_))*(u_<768); mz=1-sst(422,430,v_)*sst(668,650,u_)*(np.abs(y_)<46)*sst(486,476,v_)*.97; wf*=mz; ws*=mz; t=wf+ws+1e-6      # painted teeth and the grey ground stay off the skin
    c=(cf*wf[:,None]+cs*ws[:,None])/t[:,None]; r=(smp(hp,uf)*wf+smp(hp,us)*ws)/t if relief else None; return c,np.clip(t*3.,0,1),r
def paint(p,gain=1.08):
    P=p.v/K; N=p.normals(); c,t,r=look(P,N,True); t=t*(1-p.inner)*sst(655,615,SX-P[:,0]); r=r*(1-sn.nosemask(*sn.back(P)))*lerp(.55,1.,sst(690,760,sn.back(P)[0])); p.col=np.clip(lerp(p.col,c*gain*WARM*lerp(.74,1.,sst(690,740,sn.back(P)[0]))[:,None],t[:,None]),.002,1); p.v=p.v+N*(np.clip(r,-1.2,1.2)*t*lerp(.25,.85,sst(168,182,FL-P[:,2]))*K)[:,None]; return p
def hair(p,gain=1.38,ramp=(.42,.70,.95,1.08,1.2,1.32),spread=(.8,1.25)):
    """colour of the locks: the sheet at each lock's own place, darker at the root, lighter at the tip"""
    n=len(p.v)//18; C=p.v.reshape(n,6,3,3)[:,:,1]/K; N=p.nn.reshape(n,6,3,3)[:,:,1]; R=p.root.reshape(n,18,3)[:,0]/K; mid=C[:,2]; c,t,_=look(mid,nrm(N[:,2]+0)); t=t*sst(660,620,SX-R[:,0]); ramp=np.array(ramp)*gain; rg=np.random.default_rng(3).uniform(*spread,n); T=(c*WARM*rg[:,None])[:,None]*ramp[None,:,None]; T=T[:,:,None]*np.array([.86,1.08,.86])[None,None,:,None]; o=p.col.reshape(n,6,3,3); p.col=np.clip(lerp(o,T,t[:,None,None,None]),.002,1).reshape(-1,3); return p
