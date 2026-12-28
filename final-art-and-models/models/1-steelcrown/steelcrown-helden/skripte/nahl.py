"""closed loop on the head itself: own picture against the painting, broad tones only -> ton_*.npz. python3 nahl.py tam|orv"""
import sys,os,numpy as np,cv2,ek,kopfk; from PIL import Image; from kopfk import sst,cKDTree
k=sys.argv[1]; T=kopfk.C[k]; ek.Q=.5; I8=cv2.imread(f'/root/w/bl/{T["sheet"]}.png'); I=kopfk.lin(I8[:,:,::-1].astype(np.float32)/255); g=lambda q:cv2.GaussianBlur(q.astype(np.float32),(0,0),9); h,p=kopfk.base(k); X,Y,Z=h.X_,h.Y_,h.Zs; w=h.w_; num=0; den=1e-3
for v,sx,U,W in(('f',T['cx'],X,w[0]),('s',830,Z,w[1]),('b',T['cxB'],T['cxB']+6-(X-T['cx']),w[2])):
    m=np.asarray(Image.open(f'/root/w/o_K{k}{v}.png').convert('RGBA').resize((560,700),Image.BOX)).astype(np.float32)/255; x=int(sx-280); X0=max(x,0); S=I[20:720,X0:x+560]; m=m[:,X0-x:][:,:S.shape[1]]; bg=np.abs(I8[20:720,X0:x+560].astype(int)-112).max(2)>17; ok=(m[...,3]>.98)&bg
    if v=='s': po=np.zeros(I8.shape[:2],np.uint8); cv2.fillPoly(po,[np.array([(560,240),(660,240),(757,275),(760,325),(730,365),(640,375),(560,350)],np.int32)],1); ok&=po[20:720,X0:x+560]==0
    ok=cv2.erode(ok.astype(np.uint8),np.ones((9,9)))>0; c=np.maximum(g(ok),1e-3)[...,None]; r=np.log((g(kopfk.lin(m[...,:3])*ok[...,None])/c+.004)/(g(S*ok[...,None])/c+.004)); print(v,'model/painting',np.exp(r[ok].mean(0)).round(2),'spread',r[ok].std(0).round(2)); wt=np.clip(g(ok)*1.5-.3,0,1)
    a,b=(U-X0).astype(np.float32),(Y-20).astype(np.float32); mp=lambda q:np.concatenate([cv2.remap(q,s.reshape(-1,1),t.reshape(-1,1),cv2.INTER_LINEAR,borderValue=0).reshape(len(s),-1) for s,t in zip(np.array_split(a,60),np.array_split(b,60))]); ww=W*mp(wt)[:,0]*sst(-.6,-.2,h.nu)*(1-h.top)*(1-h.ear)*sst(.40,.70,{'f':h.nn_[:,0],'s':np.abs(h.nn_[:,1]),'b':-h.nn_[:,0]}[v]); num=num+mp(np.clip(r,-1.1,1.1).astype(np.float32))*ww[:,None]; den=den+ww
r=num/den[:,None]; f=f'/root/w/ton_{k}.npz'; P=h.P0; i=np.unique((P/.002).round(),axis=0,return_index=True)[1]; Pi=P[i]; ri=r[i]; di=np.minimum(den[i],1)
dd,ii=cKDTree(Pi).query(Pi,k=40); w4=np.exp(-(dd/.006)**2)*(di[ii]+.02); ri=(ri[ii]*w4[...,None]).sum(1)/w4.sum(1)[:,None]*.9
if os.path.exists(f): z=np.load(f); ri=ri+z['r'][cKDTree(z['v']).query(Pi)[1]]
np.savez(f,v=Pi,r=np.clip(ri,-.5,.40))
