"""Heads of Tamrin and Orvell from their painted head sheets (front, side, back). Shape: ges/kfit.py. Skin, wrinkles, scars and hair colour are read from all three views."""
import os,skopf
from skopf import *
from scipy.ndimage import distance_transform_edt as edt
C=dict(tam=dict(sheet='tamrin-koepfe',cx=281,cxB=1405,top=68,K=.0405,nose=15.2,neck=.074,dark=.74,zh=725),orv=dict(sheet='orvell-koepfe',cx=273,cxB=1403,top=52,K=.0425,nose=13.6,neck=.0665,dark=.78,zh=745))
def line(s,q,w): cv2.polylines(s,[np.array(q,np.int32)],False,255,w,cv2.LINE_AA)
def views(k):
    """linear pictures with the background filled from the figure: front, his left side, his right side (no scars), back"""
    I=cv2.imread(f'/root/w/bl/{C[k]["sheet"]}.png'); bg=np.median(I[:20].reshape(-1,3),0); m=np.abs(cv2.GaussianBlur(I,(0,0),1.).astype(float)-bg).max(2)>17; m=cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((9,9))); q_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]; cv2.drawContours(m,q_,-1,1,-1); m=cv2.erode(m,np.ones((3,3)),iterations=4)>0
    R_=I.copy()
    if k=='orv': s=np.zeros(I.shape[:2],np.uint8); line(s,[(692,205),(676,240),(655,262),(652,285),(660,308)],9); R_=cv2.inpaint(I,(s>40).astype(np.uint8),5,cv2.INPAINT_TELEA)
    else: s=np.zeros(I.shape[:2],np.uint8); line(s,[(676,384),(690,398),(704,412),(712,424)],9); R_=cv2.inpaint(I,(s>40).astype(np.uint8),5,cv2.INPAINT_TELEA)
    s=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(s,[np.array([(590,262),(660,252),(745,285),(748,315),(720,352),(640,362),(600,330)],np.int32)],255); g=cv2.GaussianBlur(s,(0,0),7).astype(np.float32)[...,None]/255; mm=(cv2.dilate(s,np.ones((9,9)))==0)&m&(np.arange(1672)[None]<860)&(np.arange(1672)[None]>560); nm=lambda q,b:cv2.GaussianBlur(q*mm[...,None],(0,0),b)/np.maximum(cv2.GaussianBlur(mm.astype(np.float32),(0,0),b),1e-3)[...,None]; fl=nm(R_.astype(np.float32),26); yy=np.clip(np.arange(941)-95,0,940); fein=R_[yy].astype(np.float32)-cv2.GaussianBlur(R_[yy].astype(np.float32),(0,0),6); R_=np.clip(R_*(1-g)+(fl+fein)*g,0,255).astype(np.uint8)
    out=[]
    for J in(I,R_): _,ix=edt(~m,return_indices=True); Q=J[ix[0],ix[1]]; out.append(lin(cv2.resize(Q,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)[:,:,::-1].astype(np.float32)/255).astype(np.float32))
    return out
def samp(I,X,Y): x,y=((X+.5)*2-.5).astype(np.float32),((Y+.5)*2-.5).astype(np.float32); return np.concatenate([cv2.remap(I,a.reshape(-1,1),b.reshape(-1,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(len(a),-1) for a,b in zip(np.array_split(x,len(x)//30000+1),np.array_split(y,len(y)//30000+1))]).squeeze()
def licht(k,L):
    """lamp light divided out: clay pictures of this very head (o_Lf/s/b.png, made by klicht.py) against the painting"""
    f=f'/root/w/licht_{k}.npz'
    if not os.path.exists(f) or os.environ.get('OHNELICHT'): return L
    E=np.load(f)['E']; E=E if E.ndim==3 else E[...,None]; return [np.clip(J/E,0,1.5).astype(np.float32) for J in L]
def base(k):
    c_f=C[k]; h=Head(k+'k',c_f['cx'],c_f['top'],195.,c_f['K']); q=np.load(f'{GES}/{k}k_fit.npz'); S=h.k*1500; x0,y0=q['crop'][:2]; zz=h.pix(h.fit)[2]; h.lidsh=0.; h.iris=q['iris']; h.off=c_f['nose']-h.s*zz[(np.abs(h.fit[:,0])<1)&(h.fit[:,1]>-4)].max(); lv=3 if ek.Q>.6 or (skopf.GAME and not skopf.LOW) else 2; c,n,F,mi=h.sub(lv); x,y,z=h.pix(c); d=h.dirs(n); X,Y=x*h.k+x0,y*h.k+y0; sd=lambda z:float(q['side'])-float(q['s'])*z; Zs=sd(z); L=licht(k,views(k)); cx=c_f['cx']
    P=h.cm(c)
    Zs=Zs+(36*sst(700,770,Zs)*sst(910,830,Zs)*sst(105,150,Y)*sst(400,335,Y) if k=='orv' else 0); Xq,Yq,Zq,dq=X,Y,Zs,d; o=A(cx,330.,float(np.percentile(Zs[Y<330],50)))
    Xb=c_f['cxB']+6-(Xq-cx); nf,ns,nu=dq.T; wf=np.clip(nf+.10,0,1)**2*1.5; ws=np.abs(ns)**2.3; wb=np.clip(-nf,0,1)**2.3
    fr=sst(150,185,Yq)*sst(420,385,Yq)*sst(150,122,np.abs(Xq-cx))*sst(.12,.32,nf); sc=(sst(372,386,Xq)*sst(452,438,Xq)*sst(372,384,Yq)*sst(446,434,Yq)*sst(.02,.12,nf)) if k=='tam' else sst(345,358,Xq)*sst(412,400,Xq)*sst(150,165,Yq)*sst(330,315,Yq)*sst(.02,.12,nf); mu=sst(100,80,np.abs(Xq-cx))*sst(420,440,Yq)*sst(.12,.32,nf); te=sst(.12,.34,nf)*sst(100,125,Yq)*sst(380,340,Yq)*sst(95,120,np.abs(Xq-cx))*0; zi=float(np.percentile(Zq[(Yq>300)&(Yq<560)],1)); innen=sst(zi+175,zi+150,Zq)*sst(.30,.12,nf)*sst(135,115,np.abs(Xq-cx))*sst(270,285,Yq)*sst(570,555,Yq)*(np.abs(ns)<.92); fr=np.maximum.reduce([fr,sc,mu,te,innen]); ws=ws*(1-fr); wf=np.maximum(wf,fr); wb=wb*(1-innen); w=np.stack([wf,ws,wb])**3.; w/=w.sum(0)
    sm=lambda I_,a,b:samp(I_,a,b); r=sst(.15,-.15,P[:,1]*100)[:,None]; mix=lambda I0,I1:(lambda f,g,bb:w[0][:,None]*f+w[1][:,None]*g+w[2][:,None]*bb)(sm(I0,Xq,Yq),sm(I1,Zq,Yq),sm(I0,Xb,Yq)) if I0.ndim==3 else w[0]*sm(I0,Xq,Yq)+w[1]*sm(I1,Zq,Yq)+w[2]*sm(I0,Xb,Yq)
    col=mix(L[0],L[1]); f=lambda J:(lambda l:np.clip((G2(l,1.2)-G2(l,9.))/np.maximum(G2(l,9.),.01),-.4,.4))(J@LUM); rel=mix(f(L[0]),f(L[1])); s6=[cv2.GaussianBlur(J,(0,0),7) for J in L]; soft=mix(s6[0],s6[1])
    if k=='tam':
        # broad tones: left and right half alike, and taken from the side view as soon as the surface turns sideways
        g_=lambda J:cv2.GaussianBlur(cv2.GaussianBlur(J,None,0,None,0) if 0 else J,(0,0),36); t0=g_(L[0]); t1=g_(L[1]); lo=lambda I_,a:sm(I_,a,Yq); f0=lo(t0,Xq); fm=(f0+lo(t0,2*cx-Xq))/2; b0=lo(t0,Xb); bm=(b0+lo(t0,2*c_f['cxB']+6-Xb))/2; a2=np.clip(nf-.45,0,1)**1.2; b2=np.clip(-nf-.35,0,1)**1.2; s2=np.abs(ns)**1.2; W2=np.stack([a2,s2,b2])+1e-5; W2/=W2.sum(0); one=w[0][:,None]*f0+w[1][:,None]*lo(t1,Zq)+w[2][:,None]*b0; two=W2[0][:,None]*fm+W2[1][:,None]*lo(t1,Zq)+W2[2][:,None]*bm
        ra=np.clip(two/one,.65,1.9); rl=((two@LUM)/(one@LUM))[:,None].clip(.65,1.9); ra=ra**.35*rl**.65; ein=(1-fr*sst(.75,.95,nf))*np.maximum(sst(430,390,Yq)*np.where(nf>0,sst(75,140,np.abs(Xq-cx)),1.),sst(.1,-.2,nf)); col=col*np.exp(np.log(ra)*ein[:,None])
    # crown: no view looks at it from above. Its tone follows the side view just below the outline, its fine pattern is the back view unrolled forwards
    ph=np.arctan2(o[1]-Yq,Zq-o[2]); wrap=np.clip(ph-np.radians(50),-1.,3.); rad=np.hypot(o[1]-Yq,Zq-o[2]); Yk=np.interp(np.arange(0,1672,4),*(lambda z_,y_:(z_,y_))(*zip(*[(a,np.percentile(Yq[np.abs(Zq-a)<9],1)) for a in np.arange(np.percentile(Zq[Yq<300],1)+4,np.percentile(Zq[Yq<300],99)-4,8.)]))); yt=np.interp(Zq,np.arange(0,1672,4),Yk)
    top=sst(.52,.80,nu)*(Yq<o[1]-60)*sst(.34,.18,nf); J=L[1]; b30=cv2.GaussianBlur(J,(0,0),12); tone=sm(b30,Zq,yt+22); Yb=95+np.abs(wrap*rad*.8); Yb=np.where(Yb>330,660-Yb,Yb); B0=L[0]; fd=np.clip((B0+.004)/(cv2.GaussianBlur(B0,(0,0),16)+.004),.45,2.); cr=tone*sm(fd,Xb,Yb); col=lerp(col,cr,top[:,None]); soft=lerp(soft,tone,top[:,None]); rel=lerp(rel,sm(f(L[0]),Xb,Yb),top)
    EA=dict(tam=(866,990,322,498),orv=(858,980,300,492))[k]; import sys; sys.path.append(GES); import kfit; e0=kfit.earmask(h.ict['v'] if 'v' in h.ict.files else kfit.d['v']); dd,ii=cKDTree(h.fit).query(c,k=4); w4=1/np.maximum(dd,1e-6); ea=(e0[ii]*w4).sum(1)/w4.sum(1); ea=sst(.55,.95,ea); s4=[cv2.GaussianBlur(x_,(0,0),22) for x_ in L]; ec=sm(s4[1],np.clip(Zq,EA[0]+25,EA[1]-25),np.clip(Yq,EA[2]+30,EA[3]-30)); ec=lerp(ec,np.median(ec[ea>.5],0),.5); col=lerp(col,ec*(1.02+.10*fbm(P,60,3,2))[:,None],.85*ea[:,None]); rel=rel*(1-ea); h.ear=ea
    tf=f'/root/w/ton_{k}.npz'; h.P0=P
    if os.path.exists(tf) and not os.environ.get('OHNETON'): z_=np.load(tf); dd,ii=cKDTree(z_['v']).query(P,k=4); w4=1/np.maximum(dd,1e-6); w4/=w4.sum(1,keepdims=True); g_=np.exp(-(z_['r'][ii]*w4[...,None]).sum(1)); col=col*g_; soft=soft*lerp(1.,g_,.0)
    ho=(565,690) if k=='tam' else (560,690); yy=(Yq-ho[0])%(2*(ho[1]-ho[0])); yy=ho[0]+np.minimum(yy,2*(ho[1]-ho[0])-yy); h.hf=sm(fd,c_f['cxB']+(lambda u:np.abs((u+105)%420-210)-105)(Xq-cx+(Zq-760)*np.sign(Xq-cx)),yy); h.nu=nu; h.nn_=d
    h.crop0=(x0,y0); h.X_,h.Y_,h.Zs,h.w_,h.soft,h.rel_,h.top=X,Y,Zs,w,soft,rel,top; h.L=L; p=Part(P,F,np.clip(col,.0012,1),.5,0.,bone='head',name='skin'); p.mat='skin'; p.c=c; p.nn=d; p.mi=mi; p.wfun=neckw; p.raw=col; return h,p
def neckin(p,k):
    cz=p.v[:,2]*100; cx=-.030; rr=np.hypot(p.v[:,0]-cx,p.v[:,1]); lim=lerp(C[k]['neck'],.22,sst(163.5,170.5,cz)); q=np.where(rr>lim,lim+(rr-lim)*.02,rr)/np.maximum(rr,1e-6); p.v[:,0]=cx+(p.v[:,0]-cx)*q; p.v[:,1]*=q
def finish(h,p,hair):
    po=ridged(p.v,560,2,5); n=p.normals(); p.v=p.v+n*(h.rel_*(1-.6*hair)*.0008-.00006*sst(.5,.88,po))[:,None]; p.rough=np.clip(.56+.08*fbm(p.v,80,3,3),.42,.78); p.rough=lerp(p.rough,.85,hair)
def wurzel(p,lo=.8,hi=1.25,gain=1.):
    """a hair takes the painted colour of the place where it grows"""
    T=cKDTree(p.v); c0=p.col.copy(); return lambda P,rg:c0[T.query(P)[1]]*gain*rg.uniform(lo,hi,len(P))[:,None]
def augen(h,k):
    """eyeballs with the painted iris; the painting itself where it shows the eye"""
    import sys; sys.path.append(GES); from form2 import AUGE; m=np.zeros((941*4,1672*4),np.uint8)
    for up,lo,_ in AUGE[k]: cv2.fillPoly(m,[(np.r_[np.c_[up[0],up[1]],np.c_[lo[0],lo[1]][::-1]]*4+2).astype(np.int32)],255)
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.5).astype(np.float32)/255; from scipy.ndimage import map_coordinates as mc; h.augm=lambda x,y:np.ones(len(x))
    I=lin(cv2.resize(cv2.imread(f'/root/w/bl/{C[k]["sheet"]}.png'),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[:,:,::-1].astype(np.float32)/255).astype(np.float32); h.augc=lambda x,y:np.clip(samp(I,x,y)*1.05-.016,.0025,1); P=h.eyes(*(('#40210f','#120a06','#6a3c1c','#8d7c6d') if k=='tam' else ('#6c7367','#1e1e19','#8a8468','#b9aca2'))); return P
def brauen(h,p,k,mask,n,ln,wd,gain=1.):
    """fine hairs that lie along the painted brow: up and out at the inner end, then outwards and a little down"""
    def f(P,N): s=np.sign(P[:,1]); a=np.abs(P[:,1])*100; u=np.clip((a-1.4)/4.2,0,1); return np.stack([0*a,s*(.25+.9*sst(0,.35,u)),1.05*sst(.45,0,u)-.55*sst(.45,1,u)],1)
    return h.hairs(p,mask,n,ln,wd,f,wurzel(p,.6,1.3,gain),3,.06,.16,6,4,'brow')
def brow_mask(h,p,k):
    X,Y=h.X_,h.Y_; l=samp(cv2.GaussianBlur((h.L[0]@LUM),(0,0),3),X,Y); sk=np.median(l[(Y>210)&(Y<245)&(np.abs(X-C[k]['cx'])<90)&(h.w_[0]>.5)]); y0,y1=((262,306) if k=='tam' else (286,332)); return sst(.55,.28,l/sk)*((Y>y0)&(Y<y1)&(np.abs(X-C[k]['cx'])>38)&(np.abs(X-C[k]['cx'])<152)&(p.nn[:,0]>.12))
def tam():
    h,p=base('tam'); X,Y,Z=h.X_,h.Y_,h.Zs; l=h.soft@LUM; skinl=np.median(l[(Y>150)&(Y<250)&(h.w_[0]>.5)]); w=h.w_; ax=np.abs(X-283)
    # beard: as dark as painted, fading out softly on cheek, neck and below the lip; lips stay free
    lips=np.exp(-(np.clip(np.maximum(ax-62,0)/8,0,9))**2-(np.clip(np.abs(Y-497)-19,0,99)/7)**2); unter=np.interp(Z,[556,600,690,736,805,857,880],[690,682,684,656,606,560,520]); lf=np.interp(ax,[38,68,93,111,138,163,183,188],[430,436,450,484,490,464,420,365]); ls=np.interp(Z,[630,690,740,790,845,870],[505,488,452,408,348,330]); gt=(w[0]*sst(-16,16,Y-lf)+w[1]*sst(-16,16,Y-ls)).clip(0,1); B=sst(.66,.20,l/skinl)*gt*sst(10,-10,Y-unter)*sst(884,846,Z)*(1-lips); B=np.maximum(B,sst(10,-12,Y-unter)*sst(560,590,Y)*sst(800,740,Z)*sst(.9,.5,l/skinl)).clip(0,1)
    skt=np.median(p.col[(Y>150)&(Y<250)&(w[0]>.5)],0); u_=np.maximum(sst(-.22,-.55,h.nu)*(Y>540),sst(575,600,Y)*sst(C[h.n[:3]]['zh']-12,C[h.n[:3]]['zh']+12,Z)*sst(.0,.35,p.nn[:,0]))*(1-B); nt=np.median(p.col[(Y>640)&(h.nu>-.3)&(w[1]>.5)&(p.v[:,2]*100>166)],0) if ((Y>640)&(h.nu>-.3)&(w[1]>.5)&(p.v[:,2]*100>166)).sum()>50 else skt; p.col=lerp(p.col,nt*(.97+.10*fbm(p.v,40,3,5))[:,None]*h.hf,.9*u_[:,None]); 
    finish(h,p,B); nn=p.normals(); full=sst(500,600,Y); p.v=p.v-nn*(B*(.10+.26*full)*c_)[:,None]; cur=ridged(p.v,95,3,6); p.v=p.v+nn*(B*.07*cur*c_)[:,None]; p.col=lerp(p.col,p.col*(.80+.42*cur)[:,None],(.8*B)[:,None]); neckin(p,'tam'); q=1. if skopf.GAME else max(ek.Q,.35)**.5
    rz=np.random.default_rng(77)
    def dn(P,N): d=rz.normal(size=P.shape)*.75; d[:,2]-=.75; return d
    c0_=wurzel(p,.7,2.1,1.35); c1=lambda P,rg:(lambda c:lerp(c,(c@LUM)[:,None]*A(1.06,1.,.94),.65))(np.minimum(c0_(P,rg),.16)); sil=lambda P,rg:(lambda c,g:lerp(c,(c@LUM)[:,None]*A(1.05,1.,.94)*1.3+.012,g[:,None]))(c1(P,rg),(rg.uniform(0,1,len(P))<.05+.40*np.exp(-((P[:,1]*100)/2.8)**2-((P[:,2]*100-(195-(590-68)*.0405))/2.4)**2)).astype(float)*.8)
    H=[h.hairs(p,sst(.45,1.1,B),4300*q,.62,.042,dn,sil,1,2.6,.40,14,4,'beard'),h.hairs(p,sst(.10,.60,B)*sst(1.05,.6,B),3000*q,.36,.024,dn,c1,2,1.8,.30,9,3,'beard'),h.hairs(p,sst(.01,.12,B)*sst(.5,.15,B),900*q,.30,.018,dn,lambda P,rg:hexc('#17110e')*rg.uniform(.7,1.6,len(P))[:,None],9,.7,.30,6,3,'beard')]
    H.append(brauen(h,p,'tam',brow_mask(h,p,'tam'),420*q,.55,.018,.8)); lk=[h.hairs(p,sst(.45,.95,B)*sst(.0,.5,B),900,.60,.16,dn,c1,7,.8,.45,7,4,'locks',-.05)] if skopf.GAME else []
    return bake_merge(h,[p]+H,p,B)+lk+augen(h,'tam')
def orv():
    h,p=base('orv'); X,Y,Z=h.X_,h.Y_,h.Zs; s=h.soft; sat=(s[:,0]-s[:,2])/np.maximum(s[:,0],1e-3); w=h.w_; ax=np.abs(X-273); grey=sst(.74,.50,sat); isear=((ax>182)&(Y>300)&(Y<492)&(Z>862)&(Z<985))|((Z>868)&(Z<978)&(Y>306)&(Y<486)&(w[1]>.5)&(ax>150))
    poly=lambda q,b:np.repeat(np.repeat(cv2.GaussianBlur(cv2.fillPoly(np.zeros((941,1672),np.uint8),[np.array(q,np.int32)],255),(0,0),b).astype(np.float32)/255,2,0),2,1)
    fz=samp(poly([(500,170),(640,168),(700,138),(752,112),(812,116),(808,170),(784,235),(806,300),(822,350),(830,420),(845,560),(500,560)],7),Z,Y); ff=samp(poly([(118,470),(112,330),(122,180),(150,140),(185,130),(225,150),(268,168),(300,152),(345,132),(395,122),(416,160),(425,240),(428,330),(425,470)],7),X,Y); fc=w[0]*ff+w[1]*fz
    H=((1-fc)*sst(520,470,Y)*(~isear)*sst(.80,.50,sat)*np.where((Y>400)&(w[2]<.3),sst(870,900,Z),1.)).clip(0,1)
    unter=np.interp(Z,[590,640,720,760,830,880,900],[655,660,650,628,585,545,500]); lips=np.exp(-(np.clip(np.maximum(ax-54,0)/8,0,9))**2-(np.clip(np.abs(Y-533)-14,0,99)/6)**2); B=(grey*np.maximum(sst(455,500,Y),sst(330,380,Y)*sst(770,810,Z))*sst(12,-10,Y-unter)*sst(885,855,Z)*(1-lips)*(~isear)).clip(0,1); bt=np.percentile(p.col[(B>.8)&(Y>560)&(h.nu>-.1)&(ax<90)],62,axis=0); kn=sst(-.25,-.6,h.nu)*sst(545,575,Y)*sst(745,700,Z)*sst(670,655,Y); B=np.maximum(B,kn); p.col=lerp(p.col,bt*.9,kn[:,None]); a=np.maximum(H,B); skt=np.median(p.col[(Y>180)&(Y<270)&(w[0]>.5)],0); u_=np.maximum(sst(-.22,-.55,h.nu)*(Y>540),sst(575,600,Y)*sst(C[h.n[:3]]['zh']-12,C[h.n[:3]]['zh']+12,Z)*sst(.0,.35,p.nn[:,0]))*(1-B); nt=np.median(p.col[(Y>640)&(h.nu>-.3)&(w[1]>.5)&(p.v[:,2]*100>166)],0) if ((Y>640)&(h.nu>-.3)&(w[1]>.5)&(p.v[:,2]*100>166)).sum()>50 else skt; p.col=lerp(p.col,nt*(.97+.10*fbm(p.v,40,3,5))[:,None]*h.hf,.9*u_[:,None]); 
    finish(h,p,a); nn=p.normals(); full=sst(540,620,Y); p.v=p.v-nn*((B*(.05+.12*full)+H*.12)*c_)[:,None]; cur=ridged(p.v,120,3,6); p.col=lerp(p.col,p.col*(.72+.42*cur)[:,None],(.8*a)[:,None]); neckin(p,'orv'); q=1. if skopf.GAME else max(ek.Q,.35)**.5
    dn=lambda P,N:np.stack([.25+0*P[:,0],.25*np.sign(P[:,1])*np.clip(np.abs(P[:,1])*22,0,1),-1+0*P[:,0]],1)
    def hd(P,N): o=P-A(-.075,-.01,1.945); d=o*A(1.,1.,.4); d[:,2]-=.03+.35*sst(1.90,1.82,P[:,2]); return d
    c0_=wurzel(p,.75,1.5,1.3)
    def c1(P,rg): c=c0_(P,rg); l=(c@LUM)[:,None]; z=P[:,2]; sd=(sst(.045,.066,np.abs(P[:,1]))*sst(1.955,1.925,z))[:,None]; return (lerp(c,l*A(1.03,1.,.96),.35+.35*sd)*(1.+.75*sd*np.clip(l/np.median(l),.6,1.5))).clip(0,.62)      # silver sides as painted
    cb=lambda P,rg:(lambda c:lerp(c,(c@LUM)[:,None]*A(1.04,1.,.95),.75))(c0_(P,rg)*1.25).clip(0,.62); O=[h.hairs(p,sst(.4,1.,B),15000*q,.36,.024,dn,cb,1,.10,.30,7,4,'beard'),h.hairs(p,sst(.08,.45,B)*sst(.98,.5,B),8000*q,.26,.016,dn,cb,2,.10,.22,5,3,'beard'),h.hairs(p,sst(.4,.95,H),26000*q,.46,.026,hd,c1,4,.12,.28,6,4,'hairs'),h.hairs(p,sst(.04,.45,H)*sst(.95,.4,H),6000*q,.30,.017,hd,c1,5,.12,.26,5,3,'hairs'),brauen(h,p,'orv',brow_mask(h,p,'orv'),380*q,.50,.016,.9)]
    lk=[h.hairs(p,sst(.45,.95,B)*sst(0,.5,B),700,.50,.13,dn,c1,7,.25,.40,7,4,'locks',-.04)] if skopf.GAME else []
    return bake_merge(h,[p]+O,p,np.maximum(B,H*.8))+lk+augen(h,'orv')
