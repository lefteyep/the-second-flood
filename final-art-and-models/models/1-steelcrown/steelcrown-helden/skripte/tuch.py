"""Cloth straight from the painted model sheet: colour (relative to its own middle tone) and folds as height, for the front, side and back view.
A Tuch holds one kind of cloth in one view; places covered by hands, belts or panels are filled from their neighbours."""
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as G,map_coordinates as mc,binary_opening,binary_closing,binary_erosion,label
from ek import A,sst,lerp
W_=A(.2126,.7152,.0722); lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); K=195/872.; UP=3
class Blatt:
    def __init__(s,f,bot,cx):
        I=Image.open(f'/root/w/bl/{f}.png').convert('RGB'); s.raw=np.asarray(I).astype(np.float32)/255; s.w,s.h=I.size; s.lin=lin(s.raw); s.bot,s.cx=bot,cx; s.lum=s.raw@W_; r,g,b=np.moveaxis(s.raw,-1,0); s.sat=(r-b)/np.maximum(r,.02); s.blue=(b>r*1.12)&(b>.10); bg=np.median(s.raw[:8].reshape(-1,3),0); s.fg=np.abs(s.raw-bg).max(-1)>.05; s.yy,s.xx=np.mgrid[:s.h,:s.w]
    def box(s,x0,x1,y0,y1): return (s.xx>=x0)&(s.xx<x1)&(s.yy>=y0)&(s.yy<y1)
class Tuch:
    """mask: clean pixels. big: height in cm of the broad folds, fine: of creases and weave; vert: how far folds run downwards (px)"""
    def __init__(s,B,mask,big=1.5,fine=.12,vert=10.,stain=1.2,wide=13.,box=None,nar=1.6):
        y,x=np.nonzero(mask); s.x0,s.x1,s.y0,s.y1=(max(x.min()-30,0),min(x.max()+30,B.w),max(y.min()-30,0),min(y.max()+30,B.h)) if box is None else box; sl=np.s_[s.y0:s.y1,s.x0:s.x1]; m=mask[sl]; im=B.lin[sl]; s.med=np.median(im[m],0); d,ix=edt(~m,return_indices=True); q=im[ix[0],ix[1]]; soft=np.stack([G(q[...,i],2.) for i in range(3)],-1); q=np.where((d>0)[...,None],soft,q); s.B=B; s.d=d
        L=np.log(np.maximum(q@W_,.002)); c=np.log(np.maximum(q[...,0],.002)/np.maximum(q[...,2],.002)); L=L+stain*np.clip(G(c,2.)-np.median(c[m]),0,2.)      # brown stains are no valleys
        ga=lambda a,sy,sx:G(a,(sy,sx)); A_=ga(L,vert,nar)-ga(L,vert*1.5,wide); s.big=np.tanh(A_/.30)*big; F=ga(L,.7,.7)-ga(L,3.,3.); s.fine=np.tanh(F/.25)*fine
        s.rel=q/s.med; s.q=np.concatenate([s.rel,s.big[...,None],s.fine[...,None]],-1); hh,ww=m.shape; up=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((ww*UP,hh*UP),Image.LANCZOS)); s.U=[up(s.q[...,i]) for i in range(5)]
    def __call__(s,x,y):
        """x, y sheet pixels -> relative colour (n,3), broad folds cm, fine cm"""
        px=(np.asarray(x,float)-s.x0+.5)*UP-.5; py=(np.asarray(y,float)-s.y0+.5)*UP-.5; L=[mc(u,[py,px],order=1,mode='nearest') for u in s.U]; return np.stack(L[:3],-1).clip(.02),L[3],L[4]
def ypx(B,z): return B.bot-np.asarray(z,float)/K
def rand(m,y0,y1,x0,x1,dirn=1):
    """lowest masked pixel of every column: the torn hem"""
    c=m[y0:y1,x0:x1]; r=np.where(c.any(0),y1-1-np.argmax(c[::-1],0),np.nan); i=np.arange(len(r)); g=np.isfinite(r); return np.interp(i,i[g],r[g])
