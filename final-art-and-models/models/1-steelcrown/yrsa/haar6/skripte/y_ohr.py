"""eyes: upper lid 1.1 mm lower, gaze straight; head 6b: ears 1.25 cm further back and .5 cm higher, as in the profile of the sheet; everything else unchanged (same points, faces, UV)"""
import numpy as np,os; LID,GZ=.09,7.5; S=np.array([0,1.698,.0075]); os.makedirs('haar6',exist_ok=True)
for l in('voll','0','1','2'):
    d=dict(np.load(f'kopf6/kopf6_{l}.npz')); P=(d['P']-S)*100; x,z,y=P[:,0],P[:,1],-P[:,2]; t=np.clip((np.abs(x)-4.2)/2.2,0,1); w=np.exp(-(np.abs(y-.4)/3.4)**2.4-(np.abs(z+.2)/5.2)**2.4)*t*t*(3-2*t); P[:,2]-=1.25*w; P[:,1]+=.5*w; 
    lo=np.clip((-P[:,1]-.6)/1.4,0,1)*np.clip((P[:,1]+4.5)/.8,0,1)*((-P[:,2]>-2)&(-P[:,2]<5)); ax=np.abs(P[:,0]); P[:,0]=np.sign(P[:,0])*np.where(ax>6.5,6.5+(ax-6.5)*(1-.2*lo),ax)
    n=d['N']; n=np.c_[n[:,0],n[:,1],n[:,2]]; ctr=np.array([6.95,-1.75,-.3]); dl=(np.c_[np.abs(P[:,0]),P[:,1],P[:,2]]-ctr)/[1.0,1.0,1.1]; wl=np.exp(-(dl**2).sum(1)**1.5)*np.clip((np.abs(P[:,0])-6.1)/.4,0,1); P+=n*(.20*wl)[:,None]; t_=(np.abs(P[:,0])>6.35)&(P[:,1]<-1.9)&(P[:,2]>-3)&(P[:,2]<2.5); P[t_,1]=-1.9+(P[t_,1]+1.9)*.4
    LX,LZ=3.05,2.55
    def lid(Q,g=1.):
        X,Z,Y=Q[:,0],Q[:,1],-Q[:,2]; dx=(np.abs(X)-LX)/1.75; up=np.clip((Z-(LZ+.05))/.28,0,1)*np.exp(-np.clip((Z-LZ-.55)/.55,0,9)**2); Q[:,1]-=LID*g*up*np.exp(-np.abs(dx)**3)*(Y<-5.5); return Q
    P=lid(P); d['P']=(P/100+S).astype(d['P'].dtype)
    if 'lP' in d: d['lP']=(lid((d['lP']-S)*100)/100+S).astype(d['lP'].dtype)
    E=(d['eP']-S)*100
    for sg in(1,-1):
        i=E[:,0]*sg>0; c=np.array([(E[i][:,0].min()+E[i][:,0].max())/2,(E[i][:,1].min()+E[i][:,1].max())/2,E[i][:,2].max()-1.35]); print(l,c.round(2)); a=np.radians(GZ)*sg; q=E[i]-c; E[i]=np.c_[q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+c
    d['eP']=(E/100+S).astype(d['eP'].dtype)
    np.savez_compressed(f'haar6/kopf6b_{l}.npz',**d)
