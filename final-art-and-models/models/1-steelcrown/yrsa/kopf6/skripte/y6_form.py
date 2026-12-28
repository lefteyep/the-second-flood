"""Yrsa 6: after the fit, bring the silhouette of the side view exactly onto the sheet, then even out left/right, open the eyes a touch"""
import numpy as np, sys; from fit2 import *; from fit3v import contour; from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as g1
sst=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def main(auge=.09,n='y6'):
    d=np.load('ict.npz'); c=np.load('corr.npz'); q=dict(np.load(n+'_fit.npz')); s=dict(np.load(n+'_s_fit.npz')); v=q['v'].copy(); M=d['M'];F=d['F']; ey=np.zeros(len(v),bool); i=np.unique(F[np.isin(M,[4,5,6,7,8,9,10])]); ey[i[i>=0]]=1; skin=np.zeros(len(v),bool); i=np.unique(F[np.isin(M,[0,11])]); skin[i[i>=0]]=1; skin&=~ey
    C=contour(n+'_s_ref.png',110,1390,(440,570),25); U=np.array([(330,1423),(380,1434),(440,1424),(500,1412),(560,1398),(600,1390),(640,1391),(668,1402)],float)
    p=s['pose']; f=float(s['f']); rot=R.from_euler('yxz',p[:3])
    def pr(v): a=rot.apply(v)+[p[3],p[4],0]; z=p[5]*10-a[:,2]; return 750+f*a[:,0]/z,750-f*a[:,1]/z,z
    v0=d['v']; mir=cKDTree(v0).query(v0*[-1,1,1])[1]; v=np.where(ey[:,None],v,.35*v+.65*(.5*v+.5*v[mir]*[-1,1,1]))
    LM=lambda:(v[c['idx']]*c['w'][...,None]).sum(1)
    for it in range(5):
        x,y,z=pr(v); k=np.where(skin)[0]; L=LM(); chin=L[152]
        ys=np.arange(110,1400,10.); mx=np.array([x[k][np.abs(y[k]-t)<9].min() if (np.abs(y[k]-t)<9).any() else np.nan for t in ys]); at=np.array([k[np.where(np.abs(y[k]-t)<9)[0][np.argmin(x[k][np.abs(y[k]-t)<9])]] for t in ys]); ok=(ys<440)|(ys>570); tx=np.interp(ys,C[:,1],C[:,0]); dx=np.where(ok,tx-mx,np.nan); g=~np.isnan(dx); dx=np.interp(ys,ys[g],dx[g]); dx=g1(np.clip(dx,-45,45),1.2)
        # picture right is towards the back: move along -z of the head
        cm=z[at].mean()/f; dep=-dx*cm; Y=v[:,1]; ord_=np.argsort(ys); vy=np.interp(y,ys,dep,left=dep[0],right=dep[-1]); mid=np.exp(-(v[:,0]/1.55)**2); front=sst(3.0,1.0,np.interp(y,ys,v[at,2])-v[:,2])*skin*sst(1470,1390,y); v[:,2]+=vy*mid*front*.8
        # under the chin
        x,y,z=pr(v); m=skin&(np.abs(v[:,0])<.35)&(x>330)&(x<668)&(y>1250); xs=np.arange(340,668,12.); lo=np.array([y[m&(np.abs(x-t)<16)].max() if (m&(np.abs(x-t)<16)).any() else np.nan for t in xs]); g=~np.isnan(lo); dy=g1(np.interp(xs,xs[g],(np.interp(xs,U[:,0],U[:,1])-lo)[g]),1.0)
        up=-np.interp(x,xs,dy,left=dy[0],right=0)*z/f; under=skin*sst(1290,1400,y)*np.exp(-(v[:,0]/3.0)**4)*sst(790,660,x)*sst(200,330,x); v[:,1]+=up*under*.8
        print(it,'profile px',np.abs(dx).mean().round(1),np.abs(dx).max().round(1),'under',dy.round()[::4])
    L=LM()
    for o,i in((33,133),(263,362)):
        co=.5*(L[o]+L[i]); r=np.sqrt((((v-co)/[1.75,1.15,2.])**2).sum(1)); g=np.exp(-r**4)*skin; v[:,1]+=g*auge*(v[:,1]-co[1])*2.4
    # calm the nose tip and the corner between chin and throat; ear a touch larger as in the side picture
    e=F[(F>=0).all(1)&np.isin(M,[0,1])]; from scipy.sparse import coo_matrix
    a=np.concatenate([e[:,[0,1]],e[:,[1,2]],e[:,[2,3]],e[:,[3,0]]]); a=np.r_[a,a[:,::-1]]; A=coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(len(v),)*2).tocsr(); A.data[:]=1; dg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    x,y,z=pr(v); w=np.maximum(np.exp(-(((v-L[4])/[1.0,.7,.8])**2).sum(1))*.35,skin*np.exp(-((x-668)/60)**2-((y-1410)/70)**2-(v[:,0]/3.5)**2)*.9)[:,None]*(dg>1)[:,None]
    for _ in range(14): v=v*(1-w)+w*(A@v)/dg[:,None]
    # ear: size and place of the side picture; the pull fades out over the skin around it, along the mesh
    x,y,z=pr(np.where(v[:,:1]>0,v,v*[-1,1,1])); ax=np.abs(v[:,0]); core=(ax>6.9)&(x>1050)&(x<1400)&(y>430)&(y<960)&~ey; far=~((x>930)&(x<1520)&(y>300)&(y<1130)&(ax>4)); w=core*1.
    for _ in range(80): w=np.where(core,1,np.where(far,0,(A@w)/dg))
    bx=[x[core].min(),x[core].max(),y[core].min(),y[core].max()]; print('ear box',np.round(bx)); kx=1.14; ky=1.13; tx=1190+(x-(bx[0]+bx[1])/2)*kx; ty=746+(y-(bx[2]+bx[3])/2)*ky; cm=z/f
    v[:,2]-=w*(tx-x)*cm; v[:,1]-=w*(ty-y)*cm
    # neck: a slim column as on the sheet, leaning forward, instead of the scan's shoulders
    z0=-8.2; body=np.isin(np.arange(len(v)),np.unique(F[np.isin(M,[0,1])&(F>=0).all(1)]))&~ey; c0=np.array([0,-.1]); dd=v[:,[0,2]]-c0; rr=np.linalg.norm(dd,axis=1)+1e-9; ph=np.arctan2(dd[:,0],dd[:,1]); low=body&(v[:,1]<z0)&(np.arange(len(v))<21451); rk=body&(np.abs(v[:,1]-z0)<.7)&(rr>3.2); gg=np.linspace(-np.pi,np.pi,73); ring=np.array([np.average(rr[rk],weights=np.exp(-(np.angle(np.exp(1j*(ph[rk]-g)))/.12)**2)+1e-9) for g in gg]); print('ring',ring[::9].round(1),'low',low.sum(),'lowest',v[low][:,1].min().round(1))
    R0=np.interp(ph,gg,ring); s_=np.hypot(np.maximum(rr-R0,0),z0-v[:,1]); S_=s_/s_[low].max()*9.0; yy=z0-S_; h=np.clip(S_/6.5,0,1); el=1/np.sqrt((np.sin(ph)/5.15)**2+(np.cos(ph)/(4.6+.5*h))**2); t=np.clip(S_/3.5,0,1); t=t*t*(3-2*t); Rn=R0*(1-t)+el*t; cz=c0[1]-1.8*t*h
    v=np.where(low[:,None],np.stack([np.sin(ph)*Rn,yy,cz+np.cos(ph)*Rn],1),v)
    w=(body&(np.abs(v[:,1]-z0)<1.6)&(np.arange(len(v))<21451))[:,None]*.6*(dg>3.5)[:,None]
    for _ in range(12): v=v*(1-w)+w*(A@v)/dg[:,None]
    L=LM(); print('eye line',L[[33,133,263,362],1].mean().round(2),'nose tip',v[:,2].max().round(2),'eye',(q['v'][ey][:,1].mean()).round(2))
    q['v']=v; s['v']=v; np.savez(n+'f_fit.npz',**q); np.savez(n+'f_s_fit.npz',**s); np.save(n+'f_lm.npy',np.load(n+'_lm.npy'))
if __name__=='__main__': main()
