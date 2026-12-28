"""Painted strand strips: 16 columns, root at the top row. 0-6 cream (0 bright .. 6 shaded), 7-13 dark brown (light tips .. deep), 14 short face hair, 15 worn red-brown wool"""
import numpy as np
from base import *
S=2048; NC=16; W=S//NC
def strip(rg,root,mid,tip,var,W=W,H=S,curl=1.):
    s=(np.arange(W)+.5)/W; t=((np.arange(H)+.5)/H)[:,None]; h=np.zeros((H,W)); c=np.zeros((H,W)); from numpy import interp
    for n,a,wv in((9,.9,.05),(23,.7,.03),(61,.5,.012)):      # clumps, strand groups, single hairs
        ph=rg.uniform(0,6.28,4); x=s+curl*wv*np.sin(t*rg.uniform(6,11)+ph[0]+s*4)+curl*wv*.5*np.sin(t*rg.uniform(17,26)+ph[1]+s*9)
        i=np.floor(x*n).astype(int); fr=x*n-i; hs=rg.random(4096); q=hs[i%4096]; le=.55+.6*hs[(i+99)%4096]; ridge=np.sqrt(np.clip(1-(2*fr-1)**2,0,1)); on=st(le+.08,le-.05,t); h+=a*ridge*(.6+.4*q)*(.55+.45*on); c+=a*(q-.5)*(.6+.4*on)
    h=(h-h.min())/np.ptp(h); c/=1.05
    g=lambda k:root[k]+(mid[k]-root[k])*st(.02,.42,t)+(tip[k]-mid[k])*st(.50,1.,t); col=np.stack([g(k)*np.ones((H,W)) for k in range(3)],-1); col*=(1+var*c)[...,None]*(.42+.75*h**.8)[...,None]; col*=1+np.array([.10,0,-.12])*(c[...,None]*.8); return np.clip(col,0,1),h
def atlas():
    rg=np.random.default_rng(5); C=np.zeros((S,S,3)); H=np.zeros((S,S)); A=np.array
    for k in range(NC):
        if k<7: b=1.12-.115*k; r,m,t=A((.21,.125,.062))*b,A((.66,.50,.315))*b,A((.88,.74,.52))*b; v=.55
        elif k<14: b=1.3-.13*(k-7); r,m,t=A((.020,.013,.010))*b,A((.070,.043,.028))*b,A((.190,.120,.072))*b; v=.75
        elif k==14: r,m,t=A((.022,.014,.011)),A((.058,.037,.026)),A((.120,.078,.052)); v=.7
        else: r,m,t=A((.10,.05,.03)),A((.34,.22,.13)),A((.55,.42,.28)); v=.6
        c,h=strip(rg,r,m,t,v,curl=1.2 if k<7 else .7); C[:,k*W:(k+1)*W]=c; H[:,k*W:(k+1)*W]=h
    gx=np.gradient(gaussian_filter(H,(1,.6)),axis=1)*9; gy=np.gradient(gaussian_filter(H,(1,.6)),axis=0)*3; N=nrm(np.dstack([-gx,gy,np.ones_like(H)]))*.5+.5
    srgb=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-8)**(1/2.4)-.055); return srgb.astype(F),N.astype(F),H.astype(F)
if __name__=='__main__':
    from PIL import Image; c,n,h=atlas(); np.savez('/root/w/strips.npz',c=c,n=n,h=h); Image.fromarray((np.hstack([c,n])*255).astype('u1')).resize((1600,800)).save('/root/w/out/strips.jpg')
