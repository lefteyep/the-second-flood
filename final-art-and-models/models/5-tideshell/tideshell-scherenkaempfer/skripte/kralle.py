"""Tideshell claw fighter after bilder/v4/keel/einheiten/entwuerfe/scherenkaempfer.png, on the soldier's body (tide.py, 1 px = 2.6 mm; one sheet pixel = 1.3 body pixels).
Bones: handR palm of the great claw, itemR its movable finger; handL and itemL the small claw. Arms hang in the rest pose, the claws point down, the movable finger is in front (it is the upper one when the arm is lifted).
python kralle.py [group ...] sculpts into cache_k/"""
import tide as T,sys,os,pickle,time,numpy as np
from tide import *
def shared(k,keep):
    return [p for p in pickle.load(open(f'cache/{k}.pkl','rb')) if keep(p)]
# ---------------------------------------------------------------- claws: u along the arm (down), w opening direction (+ = front), t thickness (outwards)
WR={'R':pt(498,-176,486),'L':pt(478,168,492)}; SC={'R':1.15,'L':.48}
def fr(L):
    s=1 if L=='L' else -1; u=nrm(A(.10,s*.05,-1)); w=nrm(A(1,0,0)-u*(A(1,0,0)@u)); return np.stack([u,w,np.cross(u,w)*(-1 if np.cross(u,w)[1]*s<0 else 1)])
def loc_(L): B=fr(L); return lambda Q:(Q-WR[L])@B.T/SC[L]
def wld(L,q): return WR[L]+(np.asarray(q,float)*SC[L])@fr(L)
UP=[(84,44,0,45),(118,55,0,41),(156,50,0,34),(194,29,0,25),(228,0,0,16.5),(254,-28,0,9),(270,-50,0,2.2)]        # movable finger
LOW=[(40,-22,0,50),(78,-64,0,46),(112,-96,0,37),(150,-115,0,29),(190,-122,0,20),(226,-118,0,11),(254,-108,0,2.2)]
PIV=(86,44,0)
def chain(q,C,k,fl):
    q=q*A(1,1,1/fl); d=None
    for a,b in zip(C[:-1],C[1:]): e=capd(q,A(*a[:3]),A(*b[:3]),a[3],b[3]); d=e if d is None else smin(d,e,k)
    return d
def fingerF(q): return chain(q,UP,5,.80)
def palmF(q):
    d=chain(q,LOW,6,.84); d=smin(d,elld(q,A(38,14,0),A(56,70,45)),16); d=smin(d,capd(q,A(-6,2,0),A(30,6,0),43,48),12)      # collar at the wrist, swollen hand
    return -smin(-d,(np.maximum(chain(q,UP,5,.80)-2.2,60-q[...,0]+.25*q[...,1])),3)                                            # socket of the finger
def shellrel(q,sd):
    r=np.sqrt((q**2).sum(-1)); return 1.35*crab(q*A(1,1,1),sd,1.)+1.1*np.sin(q[...,0]*.16+1.6*noise(q,.02,sd+1))*np.clip(noise(q,.03,sd+2)+.2,0,1)+2.6*np.clip(noise(q,.075,sd+3)-.18,0,1)
def teeth(L,C,sg,sd,n):
    """cones along the biting edge in claw space: (foot, tip, foot radius); they grow out of the shell"""
    P=[]; c=np.array(C,float); rg=np.random.default_rng(sd); t=np.linspace(0,1,len(c)); f=fingerF if sg<0 else palmF
    for i,s in enumerate(np.linspace(.26 if sg<0 else .32,.89,n)):
        m=A(*[I_(s,t,c[:,j]) for j in range(3)]); m2=A(*[I_(s+.02,t,c[:,j]) for j in range(3)]); d=nrm(m2-m); nn=nrm(A(-d[1],d[0],0)*sg+.18*d); o=m+nn*90; q,g=seat(f,o+A(0,0,rg.uniform(-2,2)),-nn,0.); big=(1.2 if i%3==1 else .82)*rg.uniform(.85,1.15)*(1-.55*s**2); ln=nrm(nn+rg.normal(0,.08,3)); P.append((q-ln*5*big,q+ln*(14*big if rg.uniform()>.14 else 8*big),12.5*big))
    return P
def teethF(q,Z): 
    d=None
    for a,b,r in Z: e=capd(q,a,b,r,2.6); d=e if d is None else np.minimum(d,e)
    return d
def hornt(p,L,Z):
    u=loc_(L)(p.v/K)[:,0]; t=np.clip((u-175+12*noise(p.v/K,.06,77))/80,0,1)[:,None]**1.3; q=loc_(L)(p.v/K); th=np.full(len(q),0.)
    for a,b,r in Z: ax_=nrm(b-a); h=(q-a)@ax_; w=np.linalg.norm(q-a-h[:,None]*ax_,axis=1); th=np.maximum(th,np.clip((h/np.linalg.norm(b-a)-.35)/.5,0,1)*(w<r*1.1))
    t=np.maximum(t,.85*th[:,None]); c=np.broadcast_to(np.asarray(p.col,float),(len(p.v),3)); p.col=c*(1-t)+c*np.array([.95,.68,.42])*t; return p      # tips turn to horn
def claw(L):
    k=SC[L]; Q_=loc_(L); sd=400 if L=='R' else 440; P=[]; vx=V*(.95 if L=='R' else .62)
    def box(lo,hi): c=np.array([[a,b,e] for a in(lo[0],hi[0]) for b in(lo[1],hi[1]) for e in(lo[2],hi[2])]); w=wld(L,c); return w.min(0),w.max(0)
    ZL=teeth(L,LOW,1,sd//10+2,11 if L=='R' else 8); ZU=teeth(L,UP,-1,sd//10+1,11 if L=='R' else 8)
    Z_=ZL; p=grid(*box((-62,-160,-66),(268,104,66)),vx,lambda Q:(lambda q:smin(palmF(q),teethF(q,ZL),4)-shellrel(q,sd)*np.clip((q[...,0]+50)/10,0,1))(Q_(Q))*k).mesh('claw','hand'+L,SHELL,1,1,rough=.68); P.append(hornt(p,L,Z_))
    Z_=ZU; p=grid(*box((30,-70,-50),(282,112,50)),vx,lambda Q:(lambda q:smin(fingerF(q),teethF(q,ZU),4)-shellrel(q,sd+7))(Q_(Q))*k).mesh('finger','item'+L,SHELL,1,1,rough=.68); P.append(hornt(p,L,Z_))
    if L=='R':      # barnacles over the back of the hand, some on the finger
        W_=lambda Q:palmF(Q_(Q)); 
        for (a,b,c),n,R0,r,s in(((20,95,26),10,28,13.,1),((52,60,60),9,26,11.,2),((8,40,60),7,20,9.,3),((60,-90,55),5,18,7.5,4),((30,60,-60),9,28,11.,5),((-10,90,-10),8,24,11.,6),((46,96,0),8,24,12.,7)): o=wld(L,(a,b,c)); g=grad(W_,o); q,n_=seat(W_,o+g*60,-g,0.); P+=cluster(W_,q,n_,n,R0,'handR',470+s,r,0.)
        F_=lambda Q:fingerF(Q_(Q))
        for (a,b,c),n,R0,r,s in(((110,90,20),7,20,9.5,11),((150,70,-30),5,16,7.,12),((130,84,4),4,14,8.,13)): o=wld(L,(a,b,c)); g=grad(F_,o); q,n_=seat(F_,o+g*50,-g,0.); P+=cluster(F_,q,n_,n,R0,'itemR',470+s,r,0.)
    return P
def claws(): return claw('R')+claw('L')
# ---------------------------------------------------------------- arms: mail, leather sleeves, riveted bands down to the claw
def arms():
    P=shared('arms',lambda p:str(p.bone)[:4]!='hand' and not(str(p.bone)=='foreR' and p.name in('vambrace','strap','buckle','rivet','cuff')))
    for p in P:
        if p.name=='vambrace': p.name='bracer'; p.col=LEATHER*1.05*(1+.2*fbm(p.v/K,.08,3,5))[:,None]
    for L,s,g0,g1,R_s in(('R',-1,9.,26.,((410,11),(431,12),(453,12),(474,11))),('L',1,7.,9.,((474,10),))):
        f=armF(s); ax=armpts(s); ro=np.array([FLOOR-a[0][2] for a in ax]); C=np.array([a[0] for a in ax]); bf=lambda Q:f(Q)-I_(R_(Q),[400,440,490],[g0,(g0+g1)*.5+2*(L=='R'),g1])
        lo,hi=A(-90,min(s*80,s*250),350),A(110,max(s*80,s*250),470)
        for i,(r0,h) in enumerate(R_s):
            iron=i%2==0; tl=lambda Q,r0=r0,i=i:R_(Q)-r0-(.09 if i%2 else -.07)*(Q[...,0]-15)
            P.append(shell(lo,hi,V*.75,bf,1.5+1.8*(i%2==0),3.,lambda Q:np.abs(tl(Q))-h-.6*noise(Q,.08,i),lambda Q:(dent if iron else hide)(Q,510+i,.8),1.3 if iron else .7,1.5).mesh('band' if iron else 'cuff','fore'+L,IRON*1.2 if iron else LEATHER*1.35,1,1,rough=.6,metal=.6 if iron else 0))
            c=np.array([I_(r0,ro,C[:,j]) for j in range(3)])
            if iron:
                for a in np.radians(np.arange(0,360,40 if L=='R' else 52)+i*9): d=A(np.cos(a),np.sin(a),0); q,n=seat(bf,c+d*100+A(0,0,-(.0)),-d,6.6); P.append(rivet(q,n,3.6 if L=='R' else 3.,'fore'+L))
            else: d=nrm(A(.8,s*.6,0)); q,n=seat(bf,c+d*110,-d,6.); P.append(buckle(q,n,(0,0,1),11,12,3.2,'fore'+L))
    return P
# ---------------------------------------------------------------- hat of thick limpet shell, visor of the soldier
def helmet():
    P=[p for p in shared('helmet',lambda p:p.name in('hood','visor'))]; vis=[p for p in P if p.name=='visor'][0]
    c=pt(499,0,168); Rx,Ry,H=77,75,40
    def hat(Q):
        q=Q-c; q=q@rot('y',-5).T if False else q; a=np.arctan2(q[...,1],q[...,0]); r=np.hypot(q[...,0]/Rx,q[...,1]/Ry)/(1+.045*np.sin(2*a+.6)+.03*np.sin(5*a+2)); z=q[...,2]+.10*q[...,0]*0; h=H*(1-np.clip(r,0,1.3)**1.45)+3.5*np.sin(a*3+1)*r**2; sl=H*1.45*np.clip(r,.02,1.2)**.45/75; return (z-h)/np.sqrt(1+sl*sl)
    rr=lambda Q:(lambda q,a:np.hypot(q[...,0]/Rx,q[...,1]/Ry)/(1+.045*np.sin(2*a+.6)+.03*np.sin(5*a+2)))(Q-c,np.arctan2((Q-c)[...,1],(Q-c)[...,0]))
    m=lambda Q:(rr(Q)-1)*72+1.6*chip(Q,611,1.4)
    rl=lambda Q:crab(Q,612,.85)+2.6*np.abs(np.sin(rr(Q)*13+1.6*noise(Q,.03,613)))**.6-1.6+2.*noise(Q,.045,614)
    P.insert(0,shell((-92,-90,648),(92,90,755),V*.6,hat,0.,4.0,m,rl,1.2,1.8).mesh('helm','head',SHELL,1,1,rough=.7))
    for i,(x,y,L,r,br,b) in enumerate(((2,40,30,9.5,1,(-.1,.3,.1)),(14,29,10,6.,1,(0,0,.2)),(-22,46,12,6.,1,(0,.2,.1)),(-30,-30,8,5.,0,(0,0,.3)))): q,n=seat(hat,c+A(x,y,90),(0,0,-1),3.); P.append(spike(q-n*2,nrm(n*.6+A(-.1,.35 if y>0 else -.2,.7)),L,r,'head',620+i,bool(br),b))
    for x,y,k,R0,r,s in((-6,34,5,10,7.5,1),(34,-28,5,12,6.,2),(-40,-8,4,12,5.4,3),(40,30,3,8,4.6,4),(4,-46,4,10,5.2,5),(-34,34,3,9,5.,6)): q,n=seat(hat,c+A(x,y,90),(0,0,-1),3.6); P+=cluster(hat,q,n,k,R0,'head',630+s,r,3.8)
    # strap under the brim
    return P
# ---------------------------------------------------------------- one great shoulder plate on the right
def pads():
    c=pt(521,-98,304)*K; P=[]
    for p in shared('pads',lambda p:str(p.bone)=='padR'): p.v=c+(p.v-c)*A(1.10,1.10,1.12); P.append(p)
    f=lambda Q:padF(-1)(c/K+(Q-c/K)/A(1.10,1.10,1.12))*1.1; c0=c/K
    for i,(el,fw,l,r,br) in enumerate(((78,-30,26,9.,0),(48,52,22,8.4,0),(22,-20,18,7.6,0),(58,20,13,7.,1))): e,w=np.radians([el,fw]); d=nrm(A(np.sin(w)*np.cos(e*.7)+.05,-np.cos(w)*np.cos(e),np.sin(e)+.12)); q,n=seat(f,c0+d*170,-d,3.); P.append(spike(q-n*1.5,nrm(n*.7+d*.3+A(0,0,.12)),l,r,'padR',640+i,bool(br),(0,0,.2)))
    return P
def torso(): return shared('torso',lambda p:p.name not in('loop','chestrim'))
def legs(): return shared('legs',lambda p:True)
def cloths(): return shared('cloths',lambda p:True)
def scarf(): return shared('scarf',lambda p:True)
def mailrings(fld,rows,rng,bone,sp=6.6,rad=4.7,seed=0):
    seg,mm=12,6; a=np.linspace(0,2*np.pi,seg,endpoint=False); b=np.linspace(0,2*np.pi,mm,endpoint=False); Vr=[];Fr=[];o=0
    for j,r in enumerate(rows):
        n=int(2*np.pi*95/sp); an=(np.arange(n)+.5*(j%2))/n*2*np.pi; an=an[rng(an,r)]; n=len(an); D=np.stack([np.cos(an),np.sin(an),0*an],-1); t=np.full(n,190.); c=A(0,0,FLOOR-r)
        for _ in range(60): t-=np.clip(fld(c+D*t[:,None])-1.6,-5,6)*.8
        Q=c+D*t[:,None]; e=1.5; G=nrm(np.stack([fld(Q+np.eye(3)[i]*e)-fld(Q-np.eye(3)[i]*e) for i in range(3)],-1)); rg=np.random.default_rng(seed+j); up=nrm(A(0,0,1)-G*G[:,2:]); sdv=np.cross(up,G); tl=np.radians(32)*(1 if j%2 else -1)+rg.normal(0,.14,n); N=nrm(G*np.cos(tl)[:,None]+sdv*np.sin(tl)[:,None]); U=nrm(np.cross(up,N)); W=np.cross(N,U)
        TT=U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None]; cc=Q[:,None]+rad*TT; vv=cc[:,:,None]+1.15*(TT[:,:,None]*np.cos(b)[None,None,:,None]+N[:,None,None]*np.sin(b)[None,None,:,None]); Vr.append(vv.reshape(-1,3)); ff=grid_f(seg,mm,True,True); Fr.append((ff[None]+np.arange(n)[:,None,None]*seg*mm).reshape(-1,4)+o); o+=n*seg*mm
    p=Part(np.concatenate(Vr)*K,np.concatenate(Fr),RING,rough=.5,metal=.7,bone=bone,name='ring'); p.col=np.clip(RING*(1+.5*noise(p.v/K,.12))[:,None],0,1); return p
def skirt():
    """mail skirt from the rope to the middle of the thighs, open under the loin cloths, leather edge"""
    f0=lambda Q:loft(Q,[466,490,600],[0]*3,[0]*3,[72,73,80],[68,69,76],[103,107,126],4.0); f=lambda Q:f0(Q)-2.*np.sin(np.arctan2(Q[...,1],Q[...,0])*9+1.5*noise(Q,.02,651))*np.clip((R_(Q)-480)/60,0,1)
    hem=lambda Q:572+7*noise(Q,.03,652)+.12*np.abs(Q[...,1]); P=[shell((-100,-140,265),(104,140,392),V*.95,f,-1.5,2.4,lambda Q:smx(466-R_(Q),R_(Q)-hem(Q),3),None,.3,1.5).mesh('mail','skirt',MAIL,1,1,rough=.7,metal=.4)]
    P.append(shell((-100,-140,255),(104,140,300),V*.8,f,1.,2.8,lambda Q:np.abs(R_(Q)-hem(Q))-5,lambda Q:hide(Q,653,.7),.6,1.4).mesh('strap','skirt',LEATHER*1.25,1,1,rough=.78))
    P.append(mailrings(f,np.arange(474,568,5.4),lambda a,r:np.minimum(np.abs(a),np.abs(a-np.pi))>(-1),'skirt',seed=660)); return P
def cape():
    """heavy cloth over the left shoulder and the back: from the right shoulder blade round the back to the left breast"""
    n=int(1700*min(1,1.3/V+.2)); m=int(520*min(1,1.3/V+.2)); u=np.linspace(0,1,n); a=np.radians(I_(u,[0,.45,.80,1.],[-142,-190,-272,-338])); ca,sa=np.cos(a),np.sin(a); lev=[]      # -180 back, -270 his left, -338 left front
    for r,xb,xf,yl in((224,60,54,60),(238,80,72,98),(272,95,82,140),(330,108,90,170),(400,118,96,184)):
        x=np.where(ca<0,xb,xf)*np.sign(ca)*np.abs(ca)**.85; y=np.where(sa>0,yl,yl*.86)*np.sign(sa)*np.abs(sa)**.85; lev.append(np.stack([x-6,y,FLOOR-r-10*np.clip(sa,0,1)*(r<300)+0*a],-1))
    from scipy.interpolate import CubicSpline
    L=I_(u,[0,.10,.40,.62,.80,.93,1.],[.80,1.,1.04,.98,.80,.72,.60]); hem=L*(1+ragged(u*420,701,1.15)/200)
    for c,h,w in((.22,.15,.007),(.41,.10,.006),(.55,.13,.006),(.72,.16,.006),(.88,.12,.006)): hem=np.minimum(hem,L*(1-h*np.clip(1-np.abs(u-c-.003*np.sin(u*700))/w,0,1)**.6))
    t=np.linspace(0,1,m)[:,None]*hem[None]; S=CubicSpline(np.array([0,.17,.40,.70,1.]),np.stack(lev),bc_type='natural'); G=S(np.linspace(0,1.2,420)); ix=np.clip(t/1.2*419,0,418.9); i0=ix.astype(int); fr_=(ix-i0)[...,None]; J=np.arange(n)[None]; X=G[i0,J]*(1-fr_)+G[i0+1,J]*fr_
    q=np.stack([u*420,0*u,0*u],-1); ph=u*62+2.*noise(q,.012,711)+.8*noise(q,.04,712); Q=X.reshape(-1,3); w1=noise(Q,.012,713).reshape(m,n); s1=np.abs(np.sin(ph[None]*.5+w1*.9))**.75*2-1.15; am=I_(t,[0,.2,.5,1],[1.,3.,6.5,10.])*(1+.5*noise(q,.02,714))[None]; N=gnormals(X); N*=np.sign((N*(X-A(0,0,480))).sum()); X=X+N*(am*(.85*s1+.3*np.sin(ph[None]*1.35+2+w1*1.6))+2.4*fbm(Q,.03,3,715).reshape(m,n))[...,None]
    fs=[(torsoF,8),(armF(1),9),(armF(-1),8),(lambda Q:chestF(Q)-0,9)]; e=1.5; G_=lambda f,Q:nrm(np.stack([f(Q+np.eye(3)[i]*e)-f(Q-np.eye(3)[i]*e) for i in range(3)],-1)); from scipy.ndimage import gaussian_filter
    for k in range(6):
        Q=X.reshape(-1,3)
        for f,o in fs:
            d=f(Q)-o; b=np.flatnonzero(d<0)
            if len(b): g=G_(f,Q[b]); Q[b]+=g*np.minimum(-d[b],14)[:,None]
        X=Q.reshape(m,n,3)
        if k<5:
            for j in range(3): X[...,j]=gaussian_filter(X[...,j],(2.,1.6),mode='nearest')
    d=.55*noise(X.reshape(-1,3),.5,716).reshape(m,n)+weave(X[...,1],X[...,2],.4); return [sheet(X*K,4.8*K,d*K,col=TEAM,rough=.95,team=1.,bone='chest',c=A(0,0,480)*K,name='cape')]
GROUPS=dict(helmet=helmet,pads=pads,arms=arms,claws=claws,torso=torso,legs=legs,cloths=cloths,scarf=scarf,skirt=skirt,cape=cape)
def load(which=None):
    out=[]
    for k in which or GROUPS:
        P=pickle.load(open(f'cache_k/{k}.pkl','rb')); out+=P
    T.warts(out,17,1.,('helm','pad','lame','chest','greave')); T.warts(out,18,.45,('claw','finger')) if True else 0
    for p in out:
        if hasattr(p,'wart') and not hasattr(p,'tinted'): p.col=p.col*(1+p.wart[:,None]*(np.array([1.12,.86,.55])-1)); p.tinted=1
    return out
if __name__=='__main__':
    os.makedirs('cache_k',exist_ok=True)
    for k in sys.argv[1:] or GROUPS: t=time.time(); P=GROUPS[k](); pickle.dump(P,open(f'cache_k/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
