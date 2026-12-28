"""skin of Maelis: colour from the front and the side picture laid onto the head, evened out, pores and lines added. Output T_Maelis{Face,Back}_{C,N,ORM}.png"""
import sys; from skin import *; from skin_yrsa import norm_from_h,dilate,lum
from scipy.interpolate import RBFInterpolator
n=sys.argv[1] if len(sys.argv)>1 else 'maelis'; TAG=n.capitalize(); YR=n!='maelis'; sst=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def toimg2(q,P):
    p=q['pose']; r=R_.from_euler('yxz',p[:3]); v=np.stack([P[:,0],P[:,2],-P[:,1]],1); c=r.apply(v)+[p[3],p[4],0]; z=p[5]*10-c[:,2]; f=float(q['f']); eye=b(r.inv().apply(np.array([-p[3],-p[4],p[5]*10]))); return np.stack([750+f*c[:,0]/z,750-f*c[:,1]/z],1).astype(np.float32),z,eye
from scipy.spatial.transform import Rotation as R_
def skinmask(im,L=None):
    a=cv2.GaussianBlur(im,(0,0),5).astype(np.float32); s=(a[...,2]-a[...,0])/np.maximum(a[...,2],1); m=((s>.235)&(a[...,2]>70)).astype(np.uint8) if not YR else ((s>.22)&(s<.53)&(a[...,2]>118)).astype(np.uint8)
    if L is not None:
        ov=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]; c=L[ov,:2]; c=c.mean(0)+(c-c.mean(0))*np.array([.90,.96]); k=np.zeros_like(m); cv2.fillPoly(k,[c.astype(np.int32)],1); m|=k
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((41,41),np.uint8)); m=cv2.erode(m,np.ones((15,15) if not YR else (37,37),np.uint8))
    if L is not None:
        for e in ([33,246,161,160,158,157,173,133,155,154,153,144,163,7],[263,466,388,387,385,384,398,362,382,381,380,373,390,249]): c=L[[i for i in e if L[i].any()],:2]; k=np.zeros_like(m); cv2.fillPoly(k,[c.astype(np.int32)],1); m[cv2.dilate(k,np.ones((5,5),np.uint8))>0]=0
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),6)
S2=np.load(n+'_sub2.npz')
def clean(im,L):
    """loose hairs off the skin, the scratchy paint structure calmed; brows, eyes, lips, nostrils and scar stay"""
    keep=np.zeros(im.shape[:2],np.uint8); P=lambda p,r: (cv2.fillPoly(keep,[np.array(p,np.int32)],1),cv2.polylines(keep,[np.array(p,np.int32)],True,1,r))
    if L is not None:
        for g,r in(([70,63,105,66,107,55,65,52,53,46],50),([300,293,334,296,336,285,295,282,283,276],50),([33,160,158,133,153,144],80),([263,387,385,362,380,373],80),([61,40,37,0,267,270,291,321,314,17,84,91],26),([129,4,358,2],40)): P(L[g,:2],r)
        P([(828,20),(850,20),(980,440),(950,440)],24)
    else:
        P([(170,460),(300,400),(560,480),(560,620),(400,680),(200,600)],10); P([(180,1050),(390,1110),(390,1170),(200,1220)],10); P([(100,850),(300,850),(300,960),(120,960)],10); P([(1000,500),(1360,500),(1360,1010),(1010,1010)],1); P([(270,0),(380,0),(300,440),(240,440)],5)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); g=cv2.GaussianBlur(g,(0,0),1.5); bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33))); h=(bh>13).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(h); big=np.hypot(st[:,2],st[:,3])>70; big[0]=0; h=big[l].astype(np.uint8)*(1-keep); h=cv2.dilate(h,np.ones((9,9),np.uint8)); im=cv2.inpaint(im,h,7,cv2.INPAINT_TELEA)
    soft=cv2.bilateralFilter(im,0,16,7); a=cv2.GaussianBlur(keep.astype(np.float32),(0,0),6)[...,None]*.7+.25; o=(im*a+soft*(1-a)).clip(0,255).astype(np.uint8); return o,h
def polymask(ps,sh,ero,bl):
    k=np.zeros(sh,np.uint8); [cv2.fillPoly(k,[np.array(p,np.int32)],1) for p in ps]; return cv2.GaussianBlur(cv2.erode(k,np.ones((ero,ero),np.uint8),borderValue=1).astype(np.float32),(0,0),bl)
FRONT=[[(540,130),(640,50),(720,-50),(930,-50),(990,80),(1060,230),(1150,420),(1235,600),(1210,760),(1170,960),(1110,1160),(960,1360),(750,1450),(540,1380),(400,1220),(310,1000),(250,780),(250,540),(330,330),(440,200)]]
SIDE=[[(330,-40),(390,-40),(460,110),(540,250),(620,400),(710,580),(800,700),(860,840),(900,960),(900,1150),(840,1260),(700,1340),(600,1380),(400,1420),(270,1400),(200,1250),(170,1000),(60,900),(100,780),(210,600),(180,450),(230,200)]]
EAR=[[(1075,600),(1140,535),(1230,520),(1310,570),(1330,680),(1300,820),(1200,940),(1090,980),(1035,960),(1040,860),(1030,760),(1090,700)]]
def view(name,ref,L=None,sgn=1):
    q=np.load(name+'_fit.npz'); im=cv2.imread(ref); raw=im
    if YR: im,hh=clean(im,L); cv2.imwrite(f'clean_{name}.jpg',np.hstack([im,np.where(hh[...,None]>0,[0,0,255],raw).astype(np.uint8)])[::2,::2])
    lin=(im.astype(np.float32)/255)**2.2; msk=skinmask(raw,L) if not YR else (np.minimum(polymask(FRONT,im.shape[:2],9,28),skinmask(raw,L)) if L is not None else np.maximum(polymask(SIDE,im.shape[:2],9,28),polymask(EAR,im.shape[:2],9,7))); u,zz,_=toimg2(q,S2['v']); Z=np.full((377,377),1e9); ii=np.clip((u/4).astype(int),0,376); np.minimum.at(Z,(ii[:,1],ii[:,0]),zz); Z=cv2.erode(Z.astype(np.float32),np.ones((3,3)))
    if YR: msk=msk*sst(10,110,np.arange(1500.))[:,None].astype(np.float32); msk=msk.astype(np.float32)
    def f(P,N,mir=False):
        if mir: P=P*[-1,1,1]; N=N*[-1,1,1]
        xy,z,eye=toimg2(q,P); V=eye-P; V/=np.linalg.norm(V,axis=1)[:,None]; fc=(N*V).sum(1); j=np.clip((xy/4).astype(int),0,376); inb=((xy>5)&(xy<1495)).all(1); vis=(z<Z[j[:,1],j[:,0]]+.5)&(fc>.12)&inb
        smp=lambda I:np.concatenate([cv2.remap(I,a[:,0].reshape(-1,1),a[:,1].reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(len(a),-1) for a in np.array_split(xy,len(xy)//30000+1)])
        return smp(lin)[:,::-1],vis*sst(.12 if not YR else .28,.75,fc)*smp(msk)[:,0]
    return f
LF=np.load(n+'_lm.npy'); front=view(n,n+'_ref.png',LF); side=view(n+'_s',n+'_s_ref.png')
def base(tile,res):
    s=Skin(n,res,tile); ok=s.ok; P=s.P[ok].astype(float); N=s.N[ok].astype(float); N/=np.linalg.norm(N,axis=1)[:,None]
    c1,w1=front(P,N); c2,w2=front(P,N,True); c3,w3=side(P,N); c4,w4=side(P,N,True); pos=P[:,0]>0
    gain=np.load(n+'_gain.npy') if tile else None
    if gain is None: k=(w1>.35)&(w3>.35); gain=np.median(c1[k],0)/np.median(c3[k],0); np.save(n+'_gain.npy',gain); print('side to front',gain,k.sum())
    ear=sst(7.0,7.8,np.abs(P[:,0]))*(P[:,2]>-5)*(P[:,1]>-5)          # ears come from the side picture
    w1=w1*(1-.9*ear); w2=w2*(1-.9*ear)*.12; ws=.55*sst(3.0,6.0,np.abs(P[:,0]))+1.2*ear; w3=w3*ws*np.where(pos,1,.0); w4=w4*ws*np.where(pos,0,1); w3g=c3*gain; w4g=c4*gain
    W=w1+w2+w3+w4; C=(c1*w1[:,None]+c2*w2[:,None]+w3g*w3[:,None]+w4g*w4[:,None])/np.maximum(W,1e-4)[:,None]
    if not tile:
        from eyes import eyes
        E=eyes(n); d0=np.minimum(*[np.linalg.norm(P-e_[3],axis=1)-e_[4] for e_ in E]); zc=np.where(pos,E[0][3][2] if E[0][3][0]>0 else E[1][3][2],E[1][3][2] if E[0][3][0]>0 else E[0][3][2]); lid=sst(.34,.16,d0)*sst(zc+.1,zc+.35,P[:,2]); W=W*(1-lid); np.save(n+'_lid.npy',lid.astype(np.float32))
        nos=np.zeros(len(P)); 
        for i in (79,309,166,392,60,290,75,305,20,250):
            if np.abs(s.lm[i]).sum()>1: nos=np.maximum(nos,np.exp(-(np.linalg.norm(P-s.lm[i],axis=1)/.55)**4)*sst(.45,.2,W))
        np.save(n+'_nos.npy',nos.astype(np.float32))
    img=np.zeros((res,res,3),np.float32); img[ok]=C; w=np.zeros((res,res),np.float32); w[ok]=np.clip(W*2.2,0,1)*(0 if tile else 1); return s,img,w
def finish(s,img,w,res,tile,mean):
    k=res/2048; ok=s.ok; P=s.P[ok].astype(np.float32)
    # unseen skin takes the calm average of the seen one: fields in space, not in the texture, so no seams
    f=np.load(n+'_feld.npz') if tile else None
    if f is None:
        i=np.where((w[ok]>.8)&(np.random.default_rng(1).random(ok.sum())<.03)&(np.abs(P[:,0])<7.0))[0]; i=np.random.default_rng(2).permutation(i)[:12000]; np.savez(n+'_feld.npz',P=P[i],C=img[ok][i]); f=np.load(n+'_feld.npz')
    t=cKDTree(f['P']); fill=np.zeros_like(P); FC=f['C'].astype(np.float32)
    for a_ in range(0,len(P),150000):
        d,i=t.query(P[a_:a_+150000],k=60,workers=-1); ww=np.exp(-(d/2.2)**2)+1e-4/(1+d**2); q=(FC[i]*ww[...,None]).sum(1)/ww.sum(1)[:,None]; far=sst(4,10,d[:,0])[:,None]; far=np.maximum(far,sst(.4,3.2,d[:,0])[:,None]*.85) if YR else far; fill[a_:a_+150000]=q*(1-far)+mean*far
    a=w[ok][:,None]; C=img[ok]*a+fill*(1-a)
    # take half of the painted light and shade out of the broad tones; keep local colour
    L=C@np.array([.3,.6,.1]); tt=cKDTree(P[::397]); low=np.zeros(len(P),np.float32); Lq=L[::397]
    for a_ in range(0,len(P),150000): d,i=tt.query(P[a_:a_+150000],k=40,workers=-1); g=np.exp(-(d/1.8)**2)+1e-9; low[a_:a_+150000]=(Lq[i]*g).sum(1)/g.sum(1)
    C=C*np.clip((mean@np.array([.3,.6,.1])/np.maximum(low,1e-3))**(.62+.38*(1-a[:,0])),.6,2.2)[:,None]
    if not tile: C=C*(1-np.load(n+'_lid.npy')[:,None]*np.array([.52,.62,.62]))*(1-np.load(n+'_nos.npy')[:,None]*np.array([.80,.92,.93]))
    if tile: e_=sst(7.6,8.6,np.abs(P[:,0]))[:,None]*(P[:,2]>-5)[:,None]; C=C*(1-e_*np.array([0,.16,.18])*(.35 if YR else 1))
    else:
        fl=np.zeros(len(P),np.float32)
        for i in (129,358,98,327,64,294,102,331): 
            if np.abs(s.lm[i]).sum()>1: fl=np.maximum(fl,np.exp(-(np.linalg.norm(P-s.lm[i],axis=1)/1.0)**4))
        C=C*(1-(fl*(1-a[:,0]))[:,None]*np.array([.38,.52,.54]))
    PALE=np.array([.480,.300,.226]) if not YR else mean*np.array([1.06,1.04,1.02]); g_=PALE/mean; C=C*g_; l_=(C@np.array([.3,.6,.1]))[:,None]; C=l_+(C-l_)*.97; C=np.where(C>.55,.55+(C-.55)*.45,C)
    out=np.zeros((res,res,3),np.float32); out[ok]=C; return out
def detail(s,C,res,face):
    k=res/2048; T=tile_=None
    from skin import tile
    t=tile(512,37); wp=[noise(res,300*k,8,2)*9*k,noise(res,300*k,9,2)*9*k]; T={a:spread(v,res,4.0,wp) for a,v in t.items()}
    if face:
        nose=s.zone([4,5],1.6); cheek=s.zone([50,280],2.6); fore=s.zone([151,9],3.0,2,(1.5,1,1)); lips=s.poly([61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146],5); eye=s.zone([145,374],1.0,4,(1.6,1.2,.75)); amp=(.45+.7*nose+.45*cheek+.2*fore)*(1-.9*lips)*(1-.6*eye)
        y,x=np.mgrid[0:res,0:res].astype(np.float32); q1=noise(res,7*k,77,2); s.H+=lips*.0030*cv2.remap(q1,x,y*.10+40*k,cv2.INTER_LINEAR)
    else: lips=0; amp=.4; nose=cheek=fore=0
    m=2.3*(T['net']*.0015+T['dome']*.0018+T['fine']*.0010-T['pore']*.0050*amp); s.H+=m*(1-.8*lips)
    # shape read from the painting: small dark lines are small folds
    if face: l=np.log(np.maximum(lum(C),1e-3)); bl=G(l,2.2*k)-G(l,12*k); brow=s.poly([70,63,105,66,107,55,65,52,53,46],14)+s.poly([300,293,334,296,336,285,295,282,283,276],14); s.H+=.07*np.tanh(bl/.16)*.16*(1-np.clip(brow*1.6+eye,0,1))
    C=C*(1-.22*np.clip(T['pore']*amp,0,1))[...,None]**np.array([.6,1,1.1],np.float32); C=C*np.exp(.035*n3(s.P,.35,41,3)[...,None]*np.array([.4,1,.9],np.float32))
    mk=s.zone([61,291],.55) if (face and YR) else 0; ao=np.clip(cv2.resize(np.load(f'{n}_ao{0 if face else 1}.npy'),(res,res)),0,1); ao=ao+(1-ao)*.75*mk; s.ao=ao; C=C*(1-np.clip((.40-ao)/.36,0,1)[...,None]*np.array([.75,.88,.9],np.float32))
    R=.50-.12*nose-.07*fore-.13*lips+.08*T['pore']*amp; return C,np.clip(R*np.ones((res,res),np.float32),.25,.7)
def save(tag,s,C,R,res):
    k=res/2048; Hs=s.H*s.ok; w=np.maximum(G(s.ok.astype(np.float32),7*k),1e-3); nn=norm_from_h(Hs-G(Hs,7*k)/w,s.P,s.ok); srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
    C=dilate(C*s.ok[...,None],s.ok); cv2.imwrite(f'T_{tag}_C.png',(np.clip(srgb(C),0,1)*255+.5).astype(np.uint8)[:,:,::-1]); cv2.imwrite(f'T_{tag}_N.png',((nn*.5+.5)*255+.5).astype(np.uint8)[:,:,::-1]); cv2.imwrite(f'T_{tag}_ORM.png',(np.stack([np.zeros_like(R),dilate(R*s.ok,s.ok),np.where(s.ok,s.ao,1)],-1)*255).clip(0,255).astype(np.uint8))
if __name__=='__main__':
    import gc
    s,i0,w0=base(0,2048); m=(w0>.8); mean=np.median(i0[m],0); print('mean skin',mean,'seen',m.sum()/s.ok.sum()); C=finish(s,i0,w0,2048,0,mean); C,R=detail(s,C,2048,True); save(TAG+'Face',s,C,R,2048); np.save(n+'_w0.npy',w0); del s,C,R,i0; gc.collect()
    s1,i1,w1=base(1,1024); C1=finish(s1,i1,w1,1024,1,mean); C1,R1=detail(s1,C1,1024,False); save(TAG+'Back',s1,C1,R1,1024)
    a=cv2.imread('T_'+TAG+'Face_C.png'); d=cv2.imread('T_'+TAG+'Back_C.png'); cv2.imwrite('v.png',np.hstack([a[::2,::2],d,cv2.cvtColor((w0*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)[::2,::2]])[::2,::2])
