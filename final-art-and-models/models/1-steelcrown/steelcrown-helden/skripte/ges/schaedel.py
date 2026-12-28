"""skull: smooth surface whose outline follows the painted front, side and back view. Called after form2."""
import sys,numpy as np,cv2; from sicht import *; import kfit; from scipy.ndimage import gaussian_filter1d as g1; import scipy.sparse as sp
def mund(k,q,v):
    """closes the gap between the lips along the painted mouth line"""
    L=dict(tam=[(213,506),(240,499),(262,495),(283,496),(305,495),(328,499),(354,505)],orv=[(222,536),(245,532),(262,530),(275,532),(290,530),(308,532),(335,536)])[k]; L=np.array(L,float); mi=np.ones(len(v))
    T0=tri(F[M==0]); box=(int(L[0,0])-6,int(L[:,1].min())-26,int(L[-1,0]-L[0,0])+12,60); K=4; ys=box[1]+(np.arange(60*K)+.5)/K
    for it in range(6):
        p=proj(q,v); Z=zbuf(p,np.r_[FS],box,K); xs=box[0]+(np.arange(Z.shape[1])+.5)/K; ml=np.interp(xs,L[:,0],L[:,1]); u=[];o=[]
        for i,x in enumerate(xs):
            z=Z[:,i]; r_=np.median(z[np.abs(ys-ml[i])<14]); lo=(z<r_-14); c=np.abs(ys-ml[i])<14; j=np.flatnonzero(lo&c)
            u.append(ys[j[0]]-ml[i] if len(j) else 0.); o.append(ys[j[-1]]-ml[i] if len(j) else 0.)
        u,o=[cv2.GaussianBlur(np.array(a,np.float32)[None],(0,0),5)[0] for a in(u,o)]; print('mouth gap px',round(float((o-u).mean()),2),end=' ')
        X,Y=p[:,0],p[:,1]; m_=np.interp(X,L[:,0],L[:,1]); near=(X>xs[0])&(X<xs[-1])&(p[:,2]>np.percentile(p[np.unique(FS),2],99.9)-75); side=np.minimum(kfit.sst(xs[0],xs[0]+8,X),kfit.sst(xs[-1],xs[-1]-8,X)); up=Y<m_+(np.interp(X,xs,u)+np.interp(X,xs,o))/2
        skin=np.zeros(len(v),bool); skin[np.unique(FS)]=1; p[:,1]+=near*skin*side*np.where(up,-(np.interp(X,xs,u)-.5)*kfit.sst(20,4,m_-Y),-(np.interp(X,xs,o)+.5)*kfit.sst(20,4,Y-m_))*.8; v=np.where((near&skin)[:,None],unproj(q,p),v)
    print(); return v
def run(k,glatt=60):
    f=f'{k}k_fit.npz'; q=dict(np.load(f)); v=q['v'].copy(); v0=d['v']; C=kfit.CFG[k]; sst=kfit.sst; s=float(q['s']); sk=np.unique(F[M<=1]); sk=sk[sk>=0]; head=np.zeros(len(v),bool); head[sk]=1
    x,y,z=v0.T; lim=np.interp(z,[-12,-7,-3,1,5,8,10],[-5.,-4.,3.8,4.6,6.2,7.4,7.8]); W=sst(lim,lim+2.6,y)*head*(1-kfit.earmask(v0))
    f_=F[np.isin(M,[0,1])]; f_=f_[(f_>=0).all(1)]; e=np.r_[f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]; n=len(v); 
    # seam twins count as one point
    _,wi=np.unique(v0.round(4),axis=0,return_inverse=True); wi=wi.reshape(-1); m=wi.max()+1; ew=wi[e]; A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[ew[:,0],ew[:,1]],np.r_[ew[:,1],ew[:,0]])),(m,m)).tocsr(); A.data[:]=1; D=sp.diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A; D_=D; cnt=np.maximum(np.bincount(wi,minlength=m),1); grp=lambda a:np.stack([np.bincount(wi,a[:,i],m)/cnt for i in range(3)],1); Ww=(np.bincount(wi,W,m)/cnt)[:,None]
    O=kfit.outline(k); rows=np.arange(941.); cx=C['cxF']; r0=R.from_euler('yxz',q['pose'][:3]); s0=float(q['side']); fe=lambda a:g1(a,9,mode='nearest')
    top_im=np.array([np.nan]*1672); I=kfit.img(k).astype(float); bg=np.median(I[:20].reshape(-1,3),0); mk=(np.abs(cv2.GaussianBlur(I,(0,0),1.)-bg).max(2)>17); cols=np.arange(1672); top_im=mk.argmax(0).astype(float); hair=0. if k=='tam' else 0.
    for it in range(14):
        V=grp(v)
        for _ in range(glatt if it==0 else 6): V=V+(D@V-V)*Ww*.6
        v=np.where(W[:,None]>0,V[wi],v); p=proj(q,v); X,Y,Z=p[:,0],p[:,1],s0-p[:,2]; kr=head&(W>.0); err=[]
        ys=np.arange(C['top']+8,C['skip'][0]-20,4.); dX={}
        for sg,j in((1,1),(-1,0)):
            aa=[]
            for yy in np.arange(ys[0]-6,ys[-1]+14,13.):
                g=np.flatnonzero(kr&(np.abs(Y-yy)<11))
                if len(g): aa.append(g[np.argmax(X[g]*sg)])
            aa=np.unique(aa); aa=aa[np.argsort(Y[aa])]; o=(np.interp(ys,Y[aa],np.interp(Y[aa],rows,O['F'][:,j])-X[aa])*sg).clip(-40,40); err.append(np.abs(o).mean()); dX[sg]=g1(o,2.5,mode='nearest')
        ys2=np.arange(C['top']+22,470,5.)
        def kante(sel,col,fr):
            g=np.flatnonzero(head&sel); u_,i=np.unique(wi[g],return_index=True); g=g[i]; yb=np.arange(C['top']+6,500,14.); aa=[]
            for t0 in yb:
                h=g[np.abs(Y[g]-t0)<12]
                if len(h): aa.append(h[np.argmin(Z[h]) if fr else np.argmax(Z[h])])
            aa=np.unique(aa); aa=aa[np.argsort(Y[aa])]; return np.interp(ys2,Y[aa],np.interp(Y[aa],rows,O['S'][:,col])-Z[aa]).clip(-40,40)
        dF=kante((np.abs(x)<.8)&(z>0),0,True); dB=kante((np.abs(x)<.8)&(z<0),1,False)
        u=ys2<C['skip'][0]-85; err+= [np.abs(np.array(dF)[u]).mean(),np.abs(dB).mean()]; dF=g1(np.where(u,dF,0),2.,mode='nearest'); dB=g1(dB,2.,mode='nearest'); zs=np.arange(O['S'][C['top']+40,0]+0,O['S'][C['top']+40,1],8.); dT=[]
        for t in zs: g=np.flatnonzero(head&(np.abs(x)<1.)&(np.abs(Z-t)<8)); a=g[np.argmin(Y[g])]; dT.append(np.interp(Z[a],cols,top_im)-Y[a])
        err.append(np.abs(dT).mean()); dT=g1(dT,2.,mode='nearest')
        zm=np.median(Z[kr]); hw=np.interp(Y,ys,(np.interp(ys,rows,O['F'][:,1])-np.interp(ys,rows,O['F'][:,0]))/2); rx=np.clip((X-cx)/np.maximum(hw,25),-1,1); fz=np.clip((zm-Z)/250,-1,1); c2=np.clip((Y-C['top'])/210,0,1); up=np.sqrt(np.clip(1-c2**2,0,1))
        P=p.copy(); P[:,0]+=W*.8*np.where(rx>0,np.interp(Y,ys,dX[1])*rx,np.interp(Y,ys,dX[-1])*rx)*1.; P[:,2]-=W*.8*np.where(fz>0,np.interp(Y,ys2,dF)*sst(.35,.95,fz),np.interp(Y,ys2,dB)*sst(.35,.95,-fz)); P[:,1]+=W*.8*np.interp(Z,zs,dT)*up**2
        v=np.where(W[:,None]>0,unproj(q,P),v)
        if it%3==0 or it==13: print(k,it,'front r/l, forehead, back, top px',np.round(err,1))
    P=proj(q,v); ew=kfit.earmask(v0); Z=s0-P[:,2]
    EB=dict(tam=dict(z=(877,984),y=(333,490),rx=(462,93),ax=(497,58)),orv=dict(z=(868,972),y=(312,482),rx=(455,102),ax=(495,58)))[k]
    for sg,ri,ao in((1,EB['rx'][0],EB['ax'][0]),(-1,EB['rx'][1],EB['ax'][1])):
        co=(ew>.9)&((P[:,0]-cx)*sg>0); w=ew*((P[:,0]-cx)*sg>0); bz=[Z[co].min(),Z[co].max(),P[co,1].min(),P[co,1].max()]; X=P[:,0]; xi,xo=np.percentile(X[co]*sg,[3,99.8])*sg
        nz=EB['z'][0]+(Z-bz[0])/(bz[1]-bz[0])*(EB['z'][1]-EB['z'][0]); ny=EB['y'][0]+(P[:,1]-bz[2])/(bz[3]-bz[2])*(EB['y'][1]-EB['y'][0]); t_=np.clip((nz-EB['z'][0])/(EB['z'][1]-EB['z'][0]),0,1); rel=np.clip((X-xi)/(xo-xi),-.3,1)
        nx=ri+(ao-ri)*np.clip(.45*rel+.62*t_**.9*sst(-.2,.35,rel),-.2,1.); print('ear',np.round(bz),round(xi),round(xo)); P[:,2]-=w*(nz-Z); P[:,1]+=w*(ny-P[:,1]); P[:,0]+=w*(nx-X)
    v=np.where(ew[:,None]>0,unproj(q,P),v)
    ring=(np.bincount(wi,(4*ew*(1-ew))**.5*head,m)/cnt)[:,None].clip(0,1); V=grp(v)
    for _ in range(25): V=V+(D_@V-V)*ring*.7
    v=np.where((ew[:,None]>0)&head[:,None],V[wi],v)
    v=mund(k,q,v)
    # folds left over around the lids and on the middle line of the lips are smoothed
    from form2 import AUGE
    P=proj(q,v); X,Y=P[:,0],P[:,1]; g=np.zeros(len(v)); vor=np.zeros(len(v),bool); vor[np.unique(FS)]=1; vor&=P[:,2]>np.percentile(P[np.unique(FS),2],99.9)-120
    for up,lo,_ in AUGE[k]:
        sd_=sst(up[0][0]-8,up[0][0]+4,X)*sst(up[0][-1]+8,up[0][-1]-4,X); a=np.interp(X,*up); b=np.interp(X,*lo); g=np.maximum(g,sd_*np.maximum(sst(a-26,a-18,Y)*sst(a-4,a-8,Y),sst(b+20,b+14,Y)*sst(b+4,b+7,Y)))
    my=dict(tam=496,orv=530)[k]; lp=sst(11,5,np.abs(X-cx))*sst(26,18,np.abs(Y-my-6)); g=np.maximum(g,lp)*vor; G=(np.bincount(wi,g,m)/cnt)[:,None]; V=grp(v)
    for _ in range(12): V=V+(D_@V-V)*G*.6
    v=np.where(g[:,None]>0,V[wi],v); q['v']=v; np.savez(f,**q); kfit.view(k)
if __name__=='__main__': run(sys.argv[1])
