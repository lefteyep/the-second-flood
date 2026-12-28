"""Bronzehorn chief after bilder/v4/ember/paulo-entwuerfe/haeuptling-2.png, plain hammered bronze. 1 px = K m, the hero is scaled by 1.25 when written"""
from tracht import *
import sys
ROW=887;TOPR=40;WF=420;WS=300;CX=(225,527,857,1235);SHEET='haeuptling-2.png'; CACHE='kcache_h'; CF_=230
EY,EZ,SC=kopfort('chief',227,ROW); EX=40.
MAN=Robe([(46,698),(70,678),(84,640),(90,590),(92,520)],[(48,700),(106,680),(146,642),(163,600),(172,540),(176,480)],[(54,706),(90,684),(108,640),(116,570),(120,500),(124,420)],-4)
LANG=Robe([(44,698),(62,676),(70,600),(74,400),(76,80)],[(50,698),(104,674),(136,632),(148,560),(154,440),(163,300),(172,180),(177,70)],[(50,702),(84,680),(98,640),(104,560),(110,440),(118,300),(126,180),(132,60)],-4)
TOP=Robe([(76,570),(80,530),(82,490),(84,440)],[(92,570),(90,530),(92,490),(100,440)],[(62,570),(60,530),(62,490),(68,440)],10,.9)
SK=Robe([(72,525),(82,490),(92,420),(98,340),(104,190)],[(88,525),(94,490),(114,420),(130,340),(152,190)],[(62,525),(68,490),(80,420),(90,340),(108,190)],10,.9)
UN=Robe([(70,500),(76,420),(84,300),(88,140)],[(84,500),(92,420),(108,300),(122,140)],[(58,500),(66,420),(78,300),(90,140)],8,.9)
WR=A(34,146,414)
def arm_pts(s): return [(A(-4,s*112,652),42,40),(A(-6,s*127,590),40,37),(A(-2,s*137,532),39,36),(A(18,s*143,470),30,28),(A(34,s*146,414),23,22)]
def ruecken(P,ph,L,H_):
    """woven signs of the sheet in cloth measure (arc length, so they follow the folds): bar and stepped arch over two broad V, stepped border on both sides"""
    ds=np.linalg.norm(np.diff(P,axis=0),axis=-1); s=np.cumsum(np.r_[np.zeros((1,P.shape[1])),ds],0); s=s-s[len(s)//2]; w0,w1=warp(P,ph,L,61); y=np.abs(s+w0*.7); z=P[...,2]+w1*.7; o=np.zeros(L.shape,bool)
    o|=(y<38)&(z>428)&(z<446); o|=(y<10)&(z>394)&(z<430); o|=(y<52)&(z>378)&(z<396); o|=(y>36)&(y<52)&(z>338)&(z<380); o|=(y>50)&(y<68)&(z>338)&(z<354)
    for z0,w in((250,128),(186,104)): q=z-z0-y*.98; o|=(q>0)&(q<29)&(y<w)
    pr=np.array([0,0,0,1,1,3,3,5,7,8,11,12,15,16,19,20,23,24,27,28,31,31]); o|=stair(y,z-124,15.5,lambda c:pr[np.clip(c,0,21).astype(int)])&(y<235)
    return o&(H_-L>30)
def umhang():
    hem=lambda ph:np.interp(np.abs(ph-np.pi),[0,.5,1.,1.5,1.8],[LANG.len(2,80),LANG.len(2,86),LANG.len(2,96)*.5+LANG.len(1,94)*.5,LANG.len(1,104),LANG.len(1,118)]); ph,L,H_=grid(LANG,None,hem,int(1100/V),int(660/V),60.,lambda L:np.interp(L,[60,200,400,620],[1.42,1.40,1.36,1.30]))
    p,Q,N=tuch(LANG,ph,L,H_,'chest','lang',ruecken,(7.5,1.,13.,110,560),150,edge=0,sd=31); return [p]+saum(Q,N,36,3.6,'chest','trimL',33,6,.8,.40,both=True)
def kragenfell():
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,3.0,np.pi],[100,104,110,116,160,206,250,262]); return pelz(MAN,hem,56,0.,'chest',('collar','furC'),n=(12500,12500,8500),l=(33,34,29),r=(2.15,1.6,1.1),lift=(.20,.27,.38),th=17,wav=1.9,curl=.19,down=.22,clump=1.25)
def kragen():
    out=kragenfell()[0]
    c,N=MAN.at(np.array([1.02]),np.array([120.]))[0]+A(24,0,0),A(.9,-.45,.1); c=A(104,-80,655); out+=dome(c,(1,-.35,.12),19,'chest')
    for i,(dy,l) in enumerate(((-14,34),(-5,46),(5,52),(14,40))): out+=cord([c+A(-2,dy*.6,-15),c+A(2,dy,-30),c+A(1,dy*1.2,-44)],1.7,'chest','kordel',hexc('#7a2418'),team=.0); d=drop(c+A(1,dy*1.2,-43),l*.8,4.6,'chest',BONE,0,'knochen'); d.v[:,0]-=0; out.append(d); out.append(ball(c+A(2,dy,-31),2.8,'chest',AMB if i%2 else BRZ,'perle',8,0 if i%2 else .9,.25))
    return out
def torso(vox):
    g=S3((-95,-140,400),(118,140,740),vox); g.ell((0,0,640),(72,112,80),1); g.ell((8,0,565),(76,96,80),34); g.ell((14,0,495),(78,92,60),30)
    for s in(1,-1): g.ell((44,s*46,632),(38,50,44),22); g.cap((-8,s*34,712),(-8,s*108,660),32,40,24)
    g.cap((-4,0,670),(-4,0,700),46,42,24); g.cut(lambda P:np.maximum(412-P[:,2],P[:,2]-(690-.25*P[:,0]))); return g
def leib():
    g=torso(V); f=lambda P:2.6*np.abs(np.sin(P[:,1]*.05+P[:,2]*.03+2*noise(P,.03,5)))**.6+1.*noise(P,.06,3)+.6*noise(P,.35,5); g.band(f); T=g.mesh('tunic','chest',CLOTH,1,1,rough=.92,team=1.); T.col=T.col*(1+.3*noise(px(T),.2,3))[:,None]; out=[T]; s0=torso(2.4)
    # shirt collar: two folded rolls round the neck
    for h,r,f in((688,7,1.),(677,9,1.14)): t=np.linspace(0,2*np.pi,70); out.append(wire(np.stack([-2+46*f*np.cos(t),46*f*np.sin(t),h-14*np.cos(t)],-1),r,'chest','kragen',CLOTH*1.05,120,12,.9,0.,1.,closed=True))
    # breast armour: leather base, stepped lames above, big plain dome
    y=np.linspace(-1,1,int(150/V))[:,None]; z=np.linspace(0,1,int(150/V))[None]
    def lame(z0,z1,w0,w1,o,bone='chest',col=BRZ,sd=0,name='panzer',riv=True):
        zz=lerp(z0,z1,z)+0*y; w=lerp(w0,w1,z); yy=y*w; e=np.minimum((1-np.abs(y))*w,np.minimum(zz-z0,z1-zz)); fn=lambda P,Y,Z_:2.2*S_(5.5,4.2,e)+hammer(P,sd); p,Q,N=panzer(s0,yy,zz,o,fn,bone,name,col); patina(p,sd); r=[p]
        if riv:
            for k in(-.93,-.45,.45,.93): i=int((k+1)/2*(len(y)-1)); r.append(rivet(Q[i,3],N[i,3],2.6,bone)); r.append(rivet(Q[i,-4],N[i,-4],2.6,bone))
        return r
    out+=lame(646,676,44,40,7,sd=1); out+=lame(618,650,56,48,9,sd=2); out+=lame(528,624,66,60,11,sd=3)
    P,N=auf(s0,[0.],578,12); out+=dome(P[0],N[0],27,'chest'); 
    for s in(1,-1):      # shoulder straps
        t=np.linspace(0,1,60); yy=s*lerp(48,62,t); zz=lerp(640,700,t); w=np.linspace(-1,1,10); Yg=yy[:,None]+w[None]*8; Zg=zz[:,None]+0*w[None]; p,Q,Nn=panzer(s0,Yg,Zg,6,lambda P,Y,Z_:1.2*(np.abs(w)>.7)[None]+0*Y,'chest','riemen',LEA,0.,.6,cf=lambda P,c:np.where((np.abs(w)>.7)[None,:,None],TRIM,LEA)+0*P); out.append(p); out+=[rivet(Q[i,5],Nn[i,5],2.6,'chest') for i in(8,26,44)]
    return out
def schoss():
    out=[]; n1,n2=int(700/V),int(380/V)
    # red coat skirt, open in front, fleece hem
    hemz=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.8,1.57,np.pi],[SK.len(0,232),SK.len(0,222),SK.len(1,205),SK.len(2,210)])
    u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; ph=lerp(.5,2*np.pi-.5,u)+0*v
    for _ in range(8): H_=hemz(ph); L=lerp(0,H_,v); m=SK.phi(lerp(38,84,v),L); ph=lerp(m,2*np.pi-m,u)
    p,Q,N=tuch(SK,ph,L,H_,'hips','rock',None,(9,1.5,9.,40,330),130,sd=51); out.append(p); out+=saum(Q,N,30,4.4,'hips','trimR',90,4,.5,.42)
    for j,s in((0,-1),(-1,1)): C=Q[j,int(n2*.42):]; dn=np.tile(A(.1,s*1.,-.45),(len(C),1)); out+=fringe(C,N[j,int(n2*.42):],dn,13,3.,'hips','trimR',97+s,2,.5,.35,col=CREAM)
    # dark leather underskirt with ragged hem
    ph=np.linspace(-np.pi,np.pi,int(640/V))[:,None]; Lh=np.interp(np.abs(ph),[0,1.57,np.pi],[UN.len(0,160),UN.len(1,160),UN.len(2,160)])+7*noise(np.concatenate([np.cos(ph)*80,np.sin(ph)*80,0*ph],1),.12,3)[:,None]*1.; vv=np.linspace(0,1,int(330/V))[None]; L=lerp(60,Lh,vv); P=UN.at(ph+0*vv,L); Nn=nor(P,(8,0)); r=folds(P,ph+0*vv,L,8,61)*(1+6*S_(80,300,L))+leather(P,7,.9); eb=Lh-L; bd=((np.abs(eb-12)<1.6)|(np.abs(eb-20)<1.4)).astype(float); q=cloth(P,Nn,5,r+1.1*bd,lerp(LEA*(1+.4*noise(P,.07,7))[...,None],TRIM,bd[...,None]*.8),0,'hips','unter',.8); out.append(q)
    # bronze tassets: overlapping hammered plates with one straight row of small steps
    def tas(y,z,w,h,o,sd,tl=0.):
        a=np.linspace(-1,1,int(w*2/ .55)+3)[:,None]; b=np.linspace(-1,1,int(h*2/ .55)+3)[None]; Y=y+a*w+tl*b*h; Z=z+b*h; LL=np.vectorize(lambda q_:SK.len(0,q_))(Z[0]); L=LL[None]+0*Y; ph=np.sign(Y)*SK.phi(np.abs(Y),L); P=SK.at(ph,L); N=nor(P,(10,0)); e=np.minimum((1-np.abs(a))*w,(1-np.abs(b))*h); kw=(w-4.6)*2; st=key((Y-y)*(1 if sd%2 else -1)+w-4.6,b*h+kw*.5,kw/7.)*(e>4.4)*(np.abs(Y-y)<w-4.6); d=o+1.5*S_(3.6,2.6,e)+1.9*st+.7*hammer(P,sd,.9); p=cloth(P,N,4,d,relief(d-o,-1.2,1.9,BRZ*.74,BRZ*.62),0,'skirtF','tasset',.42,metal=.95); R=[p]; Q=P+N*d[...,None]
        for i,j in((4,4),(-5,4),(4,-5),(-5,-5)): R.append(rivet(Q[i,j]+N[i,j],N[i,j],2.4,'skirtF'))
        return R
    k=0
    for y,zs in((-64,(440,)),(-33,(446,396,344,296)),(-60,(384,330)),(41,(446,392,338,290)),(70,(434,378,326))):
        for i,z in enumerate(zs):
            k+=1; j=(452-z)/50.; out+=tas(y*(1+.06*j)+((k*7)%5-2),z,14.5,24,17-3.4*j+(3 if abs(y)<50 else 0),k,.09*np.sign(y)+.03*((k*3)%3-1))
    # leather strips under the plates
    return out
def guertel():
    out=[]
    def wrap(z0,z1,off,sd,tilt=0.,amp=2.6,k=5,col=CLOTH,team=1.,name='sash',f_=None,rough=.92,n=int(950/V)):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int(90/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(10,0)); w=z1-z0; q=(v-.5)*w
        if f_: d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,team,'hips',name,rough)
        f=np.abs(np.sin(q*np.pi/w*k*.5*(1+.25*noise(P,.012,sd))+1.6*noise(P*[1,1,.4],.02,sd+3)))**.6; return cloth(P,N,5,off+amp*f*2+3*np.sqrt(np.clip(1-(2*v-1)**2,0,1))+.5*noise(P,.3,sd+4),col*(.7+.5*f+.3*noise(P,.4,3))[...,None],team,'hips',name)
    lf=lambda P,q,w:(1.4*(np.abs(q)>w*.36)+leather(P,3,.5),np.where((np.abs(q)>w*.36)[...,None],TRIM,LEA*1.1)+0*P)
    out.append(wrap(516,548,5,3)); out.append(wrap(486,520,12,1,0,f_=lf,team=0.,name='gurt',rough=.6)); out.append(wrap(462,482,8,5,14,f_=lf,team=0.,name='gurt',rough=.6))
    fx=float(TOP.at(np.array([0.]),np.array([TOP.len(0,503)]))[0,0]); c=A(fx+17,4,503); out.append(ochse(c,1.22,'hips'))
    for y in(-74,74): ph=float(TOP.phi(abs(y),TOP.len(0,503)))*np.sign(y); P=TOP.at(np.array([ph]),np.array([TOP.len(0,503)]))[0]; n=nrm(A(P[0]-10,P[1]*1.1,0)); p=plate(P+n*16,(-n[1],n[0],0),(0,0,1),10,13,4,'hips','spange',lambda u,v:2*S_(.74,.86,np.maximum(np.abs(u),np.abs(v)))+.5*noise(np.stack([u*10,v*13,0*u+y],-1),.2,1)); out.append(patina(p,3)); out.append(rivet(P+n*19,n,3,'hips'))
    # slanting strap with bronze buttons, teeth and a fleece tail on his right hip
    t=np.linspace(0,1,50); yy=lerp(-20,-104,t); zz=lerp(488,392,t**1.1); ph=np.array([float(SK.phi(abs(a),SK.len(0,b))) for a,b in zip(yy,zz)]); Lz=np.array([lerp(SK.len(0,b),SK.len(1,b),np.sin(p_)**2) for b,p_ in zip(zz,ph)]); C=SK.at(-ph,Lz); n=nrm(C-A(10,0,0)-np.stack([0*t,0*t,C[:,2]],-1)); w=np.linspace(-1,1,10); T=nrm(np.gradient(C,axis=0)); W=np.cross(T,n); G_=C[:,None]+n[:,None]*24+W[:,None]*(w*8)[None,:,None]; Ng=np.broadcast_to(n[:,None],G_.shape); out.append(cloth(G_,Ng,4,1.2*(np.abs(w)>.7)[None]+0*G_[...,0],np.where((np.abs(w)>.7)[None,:,None],TRIM,LEA)+0*G_,0,'hips','riemen',.6)); out+=[rivet(C[i]+n[i]*27,n[i],4.2,'hips') for i in(8,20,32,44)]
    for i,(y,z) in enumerate(((-78,424),(-68,420),(-58,428))): x=float(SK.at(np.array([-SK.phi(abs(y),SK.len(0,z))]),np.array([SK.len(0,z)]))[0,0])+30; out+=cord([(x,y,z+16),(x+2,y,z)],1.6,'skirtF','kordel',TRIM); out.append(drop((x+2,y,z+1),30,4.4,'skirtF',BONE,0,'knochen'))
    e=C[-1]+n[-1]*24; out+=cord([e,e+A(2,-6,-20),e+A(0,-9,-42)],3,'hips','kordel',CREAM,ply=3); out.append(quaste(e+A(0,-9,-40),44,6,90,'hips','quaste',CREAM,5))
    # red front cloth with one stepped line, tassels
    u=np.linspace(-1,1,int(110/V))[:,None]; v=np.linspace(0,1,int(290/V))[None]; z=lerp(486,262,v); L=np.interp(-z,-SK.p[0][1][:,1],SK.p[0][0])+0*u; y=8+u*lerp(20,25,v); ph=np.sign(y)*SK.phi(np.abs(y),L); P=SK.at(ph,L); N=nor(P,(10,0)); ZE=np.array([[int(q) for q in r] for r in('111111111','000000000','110000011','011000110','001101100','000111000','110010011','011000110','001101100','000111000','000000000','111111111')]); ii=np.floor((u*22+.5*noise(P,.3,3))/4.3+4.5).astype(int); jj=np.floor((v*224-128)/6.6+0*u).astype(int); ok=(ii>=0)&(ii<9)&(jj>=0)&(jj<12); st=np.where(ok,ZE[np.clip(jj,0,11),np.clip(ii,0,8)],0)>0; c=gaussian_filter(st.astype(float),1./V); kk=knit(P,y,L); d=26+.8*kk+1.8*np.sin(u*5+1.5*noise(P*[1,1,.2],.03,3))*v+1.2*c+2.*noise(P,.03,2); p=cloth(P,N,4.5,d,lerp(CLOTH*(1+.4*kk+.3*noise(P,.12,8))[...,None],CREAM*(1+.2*kk)[...,None],c[...,None]),1-c,'skirtF','zunge'); out.append(p); Q=P+N*d[...,None]
    for k_,i in enumerate((.12,.5,.88)): q=Q[int(i*(len(Q)-1)),-1]; out.append(ball(q+A(1,0,-6),4.5,'skirtF',BRZ,'perle',10,.9,.3)); out.append(quaste(q+A(1,0,-9),44,4.5,70,'skirtF','quaste',CLOTH if k_==0 else CREAM,20+k_,1. if k_==0 else 0.))
    return out
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-100,-90,40),w+A(60,70,290),V); g.limb(p[:4],14); g.band(lambda P:2.8*np.abs(np.sin(P[:,2]*.10+2.*noise(P,.03,n=='L')+P[:,0]*.03))**.6*S_(620,540,P[:,2])+1.6*noise(P,.06,4)+.5*noise(P,.35,5),10); g.cut(lambda P:468-P[:,2]); a=g.mesh('aermel','arm'+n,CLOTH,1,1,rough=.92,team=1.); a.col=a.col*(1+.35*noise(px(a),.2,3))[:,None]; out.append(a)
        # wide over-sleeve with one stepped line and a fleece hem
        pts=[p[0],(lerp(p[0][0],p[1][0],.5),0,0),p[1],(lerp(p[1][0],p[2][0],.62),0,0)]; C=np.array([q[0] for q in pts]); t=np.linspace(0,1,int(170/V)); a_=np.linspace(-np.pi,np.pi,int(330/V)); c=spline(C,len(t)); T=nrm(np.gradient(c,axis=0)); X=nrm(A(1,0,0)-T*(T@A(1,0,0))[:,None]); Y=np.cross(T,X); Y=Y*np.sign(Y[0,1]); r=np.interp(t,[0,.4,1],[43,47,52]); G_=c[:,None]+X[:,None]*(np.cos(a_)[None]*r[:,None])[...,None]+Y[:,None]*(np.sin(a_)[None]*r[:,None])[...,None]; N=nrm(G_-c[:,None]); LL=t[:,None]*np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); st=stair((a_[None]+np.pi)*50+.8*noise(G_,.35,3),LL-52,11,lambda q:np.abs(((q+1)%6)-3)*1.)|((LL>LL.max()-9)); cc=gaussian_filter(np.broadcast_to(st,G_.shape[:2]).astype(float),1.4/V); kk=knit(G_,a_[None]*50,LL+0*a_[None]); d=kk+1.6*cc+3*np.sin(a_[None]*5+2*noise(G_,.02,7))*t[:,None]+2*noise(G_,.03,4); q=cloth(G_,N,4.5,d,lerp(CLOTH*(1+.45*kk+.3*noise(G_,.12,8))[...,None],CREAM*(1+.25*kk)[...,None],cc[...,None]),1-cc,'arm'+n,'aermelW'); out.append(q); Q=G_+N*d[...,None]; out+=fringe(Q[-1],N[-1],np.tile(T[-1],(len(a_),1)),19,3.4,'arm'+n,'furA',40+s,3,.55,.40)
        # cast bracer: broad key band above, leather with a raised key plate, notched rim below
        e=lerp(p[2][0],p[3][0],.52); f=lerp(p[3][0],p[4][0],.93)
        def fn(t,a,L):
            r_=np.interp(t,[0,1],[35,27]); top=S_(.345,.325,t); bot=S_(.835,.85,t); mid=1-np.maximum(top,bot); u=a*r_; k1=key(u+200,(.300-t)*L,(L*.235)/7.); pl=mid*S_(1.02,.98,np.abs(a-.15*s))*S_(.39,.405,t)*S_(.80,.785,t); k2=key(u+s*3+100,(.77-t)*L,(L*.345)/7.); rim=S_(.045,.035,t)+S_(.300,.312,t)*S_(.345,.335,t)
            return top*(3.6+2.6*k1*(t<.30)*(t>.055)+2.4*rim)+bot*(3.4+1.5*(np.sin(a*15)>-.2)*(t>.885)*(t<.965)+1.7*(S_(.875,.865,t)+S_(.97,.98,t)))+pl*(2.6+2.6*k2)+(mid-pl)*leather(np.stack([np.cos(a)*30,np.sin(a)*30,t*L+s*99],-1),s,.9)+(1-(mid-pl))*.45*hammer(np.stack([np.cos(a)*30,np.sin(a)*30,t*L+s*99],-1),s,.9)
        def cf(t,a,c):
            top=S_(.345,.325,t); bot=S_(.835,.85,t); mid=1-np.maximum(top,bot); pl=mid*S_(1.02,.98,np.abs(a-.15*s))*S_(.39,.405,t)*S_(.80,.785,t); d=fn(t,a,np.linalg.norm(f-e)); m=np.maximum(np.maximum(top,bot),pl)[...,None]; return lerp(LEA*1.25+0*c,relief(d,2.4,6.2,BRZ*.92),m)
        b=rohr([(e,36),(lerp(e,f,.5),32),(f,27)],'fore'+n,'schiene',fn,BRZ,.95,.40,m=260,cf=cf,n=150); d_=np.asarray(b.metal)*np.ones(len(b.v)); lum=b.col.mean(1); b.metal=np.where(np.abs(b.col-LEA*1.25).sum(1)<.02,0.,.95); b.rough=np.where(b.metal<.5,.68,b.rough*np.ones(len(b.v))); out.append(b)
        for tt in(.05,.95):
            c0=lerp(e,f,tt); rr=np.interp(tt,[0,1],[38,30]); ax=nrm(f-e); M=axis(ax)
            for q in np.linspace(0,2*np.pi,9)[:-1]: dr=M[:,1]*np.cos(q)+M[:,2]*np.sin(q); out.append(rivet(c0+dr*(rr+.6),dr,2.6,'fore'+n))
        out.append(faust(w,s,.98,SKIN,n))
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        out+=bein(s,n,(4,48,420,64,48),(4,82,205,55,49),(-2,94,146,34,31),(-4,102,0),14,hem=140,fur=False,top=150,sc=.95,sh=.80,puff=1.1)
        a=A(-3,s*96,162); b=A(-6,s*100,76)
        def fn(t,a_,L):
            u=a_*34; fr=np.maximum(np.abs(a_)/.92,np.abs(t-.5)/.44); pl=S_(1.,.96,fr); rim=pl*S_(.86,.90,fr); k=key((t-.5)*L*1.+200,u+17.5,35/7.)*(np.abs(u)<17.5); inn=S_(.84,.80,fr); return pl*(2.4+2.2*rim+3.0*k*inn)+(1-pl)*(1.*leather(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*77],-1),s,.9)+1.6*(S_(.06,.045,t)+S_(.94,.955,t)))+.5*pl*hammer(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*77],-1),s+9,.9)
        def cf(t,a_,c): fr=np.maximum(np.abs(a_)/.92,np.abs(t-.5)/.44); pl=S_(1.,.96,fr)[...,None]; return lerp(LEA*1.2+0*c,relief(fn(t,a_,86.),2.6,5.4,BRZ*.92),pl)
        g=rohr([(a,39),(lerp(a,b,.5),35),(b,31.5)],'shin'+n,'greave',fn,BRZ,.95,.42,sector=(-1.72,1.72),m=230,cf=cf,n=150); g.metal=np.where(np.abs(g.col-LEA*1.2).sum(1)<.02,0.,.95); g.rough=np.where(g.metal<.5,.7,g.rough*np.ones(len(g.v))); out.append(g)
        for z in(140,96): t=np.linspace(1.6,2*np.pi-1.6,40); r=np.interp(z,[76,158],[32,38]); out.append(wire(np.stack([-4+r*np.cos(t),s*np.interp(z,[76,158],[100,96])+r*np.sin(t),0*t+z],-1),4,'shin'+n,'riemenK',LEA*1.4,50,10,.7,0,0,False,.5))
    return out
def kopf_():
    out,m=H.kopf('chief',(EX,EY,EZ),SC,level=2,neck=-14); keep=px(m)[m.f].mean(1)[:,2]>650; m.f=m.f[keep]; out.append(H.brauen(m,280,1.15,ln=1.15,r=.055)); return out,m
KM=None
def km():
    global KM
    KM=KM or kopf_(); return KM
def kopf(): return km()[0]
PQ=None
class Huelle:
    """what the hair must stay outside of: skull and the real fur collar (nearest collar point, its normal)"""
    def __init__(h,lift=19):
        from scipy.spatial import cKDTree
        global PQ
        if PQ is None: PQ=kragenfell()[1:]
        Q,N=PQ; h.G=PQ; h.Q=(Q+N*lift)[::3,::3].reshape(-1,3); h.N=N[::3,::3].reshape(-1,3); h.t=cKDTree(h.Q); v=km()[1].v/K; e=v[v[:,2]>EZ-30]; h.c=A(np.mean([e[:,0].min(),np.percentile(e[:,0],97)]),0,EZ+8); h.r=A(np.ptp(e[:,0])*.47,np.ptp(e[:,1])*.42,e[:,2].max()-h.c[2])
    def _k(h,P):
        d,i=h.t.query(P,k=6); w=1/(d+4)**2; w/=w.sum(1,keepdims=True); n=nrm((h.N[i]*w[...,None]).sum(1)); a=((P-(h.Q[i]*w[...,None]).sum(1))*n).sum(1); a=np.where(d[:,0]>24,np.minimum(d[:,0],60.),a); q=(P-h.c)/h.r; l=np.linalg.norm(q,axis=1); b=(l-1)*h.r.min(); m=nrm(q/h.r); u=a<b; return np.where(u,a,b),np.where(u[:,None],n,m)
    def at(h,P): return h._k(P)[0]
    def grad(h,P): return h._k(P)[1]
def huelle(): return Huelle()
def haar():
    out,m=km(); out=[]; g=huelle(); sc=SC
    P=m.P0; e=m.eyes; hl=lambda P:np.clip(((P[:,1]-e[1])-np.interp(np.abs(P[:,0]),[0,3,5.5,7,8],[6.4,6.2,4.6,1.2,-2.5])-np.clip(P[:,2]*-.55,0,9)*0)/.5,0,1)*(1.) ; back=lambda P:np.clip((-1.2-P[:,2])/.8,0,1)*np.clip((P[:,1]-e[1]+4.5)/1.,0,1); mask=lambda P:np.maximum(hl(P)*(P[:,1]>e[1]+.5),back(P))
    v=m.v/K; z0=EZ+27; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); out+=maehne(g,((xf+xb)/2,0,z0),(xf-xb)/2+1,hw+1,z0-3,0,lambda q:np.interp(q,[0,.6,1.1,1.6],[262,245,205,165]),HAIR)
    # scalp under the locks
    k=mask(P)>.35; sc_=m.copy(); q_=px(m); an_=np.arctan2(q_[:,1]*1.,np.abs(q_[:,2]-EZ)+30)*30; rl=np.abs(np.sin(an_*1.25+2.2*noise(q_,.03,5)+1.2*noise(q_*[.3,1,.3],.25,6)))**.7; sc_.v=m.v+m.normals()*((1.8+2.6*rl)[:,None])*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+HAIR*(.45+.95*rl)[:,None]; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    # thick front braids with bronze rings
    for s in(1,-1):
        pth=[(4,s*45,EZ-2),(22,s*51,EZ-42),(56,s*50,EZ-84),(92,s*46,EZ-122),(104,s*43,EZ-150),(107,s*42,EZ-178),(106,s*41,EZ-200)]; out+=braid(pth,[7,9.5,11.5,12,11.5,10,7],'head','zopfV',up=(1,0,0)); C=spline(np.array(pth,float),200); T=nrm(np.gradient(C,axis=0))
        for i,r,h in((58,11.8,14),(106,13.8,16),(172,12.6,15)): out.append(sleeve(C[i],T[i],r,h,'head'))
        out.append(quaste(C[-4],38,8.5,150,'head','zopfV',HAIR,int(60+s)))
    c_=A((xf+xb)/2,0,z0); F=gleiten(g,A(xb-3,0,z0-12),np.pi,np.pi,27.,18.,236,60,c_); pth=F[::7]; out+=braid([tuple(q) for q in pth],np.interp(np.linspace(0,1,len(pth)),[0,.3,.8,1],[8,10,9,6]),'head','zopfH')
    C=spline(pth,200); T=nrm(np.gradient(C,axis=0)); out+=[sleeve(C[i],T[i],11.5,13,'head') for i in(48,96,144,184)]
    return out
BL=1.
def bart_():
    out,m=km(); e=m.eyes; L0=m.L0; mo=L0[13] if np.abs(L0[13]).sum()>0 else L0[0]; mo=L0[[61,291]].mean(0); no=L0[2]; ch=L0[152]
    def mask(P,L):
        x=np.abs(P[:,0]); y=P[:,1]-mo[1]; fr=P[:,2]>mo[2]-6.2; lowl=(y<-1.2)&fr&(y>-5.6); side=(x>np.interp(y,[-1.2,0,1.5,3.5],[0,3.4,4.9,6.0]))&(y<3.4)&(y>-5.6)&fr; return ((lowl|side)&(x<7.6)).astype(float)
    def mst(P,L): x=np.abs(P[:,0]); y=P[:,1]-mo[1]; return ((y>.35-np.clip(x-2.,0,9)*.6)&(y<(no[1]-mo[1])-.15+0*x)&(x<4.2)&(P[:,2]>mo[2]-3.2)&(y<2.2-np.clip(x-1.4,0,9)*.45)).astype(float)
    o=[H.bart(m,3,int(2600*max(FQ,.6)),mask,lambda P,L:BL*np.interp(np.abs(P[:,0]),[0,3,6,7.5],[4.4,4.0,2.8,1.8]),.16,col=HAIR,gather=.9,curl=.10,down=(0,-1.,.32)),H.bart(m,4,int(1500*max(FQ,.6)),mask,lambda P,L:BL*np.interp(np.abs(P[:,0]),[0,3,6,7.5],[5.,4.4,3.,2.]),.09,col=HAIR*1.5,gather=.9,curl=.14,down=(0,-1.,.45)),H.bart(m,5,int(520*max(FQ,.6)),mst,lambda P,L:1.9+.35*np.abs(P[:,0]),.11,col=HAIR,down=(0,-.75,.35),curl=.05)]; q=o[-1]
    return o
def reif():
    """horned circlet with plain bronze discs and tassels"""
    out,m=km(); out=[]; v=m.v/K; z0=EZ+27; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); cx=(xf+xb)/2; rx=(xf-xb)/2+3.5; ry=hw+4; a=np.linspace(-np.pi,np.pi,260); w=np.linspace(-1,1,14); P=np.stack([cx+(rx+6*(np.cos(a)<0)*np.abs(np.cos(a)))*np.cos(a),ry*np.sin(a),z0-4+3*np.cos(a)],-1); N=nrm(np.stack([np.cos(a)/rx,np.sin(a)/ry,0*a],-1)); G_=P[:,None]+A(0,0,1)*(w*7)[None,:,None]; e=(np.abs(w)>.72)[None]; out.append(cloth(G_,np.broadcast_to(N[:,None],G_.shape),4,1.2*e+leather(G_,3,.4),np.where(e[...,None],TRIM,LEA*1.1)+0*G_,0,'head','band',.6))
    ip=lambda q:A(*[np.interp(q,a,P[:,i]) for i in range(3)]); inn=lambda q:nrm(A(*[np.interp(q,a,N[:,i]) for i in range(3)]))
    for q,r in((0,11.5),(.52,9.5),(-.52,9.5),(np.pi-.001,10)): p,n=ip(q),inn(q); out+=dome(p+n*3,n,r,'head'); out.append(ball(p+n*(3+r*.5),r*.32,'head',BRZ,'perle',10,.95,.3))
    for s in(1,-1):
        p=ip(s*1.45); d=nrm(A(-.06,s*1.,-.02)); out.append(patina(rohr([(p-d*3,12.5),(p+d*3,14.5),(p+d*9,13.5),(p+d*17,12.),(p+d*20,13)],'head','ringH',lambda t,a_,L:1.*((t<.1)|(t>.88)|(np.abs(t-.45)<.05))+.4*np.sin(a_*9)*(t>.5)*(t<.85),m=60),3)); C=spline(np.array([p+d*14,p+d*30+A(-2,0,-5),p+d*48+A(-5,0,-4),p+d*64+A(-10,0,9),p+d*71+A(-16,0,31),p+d*68+A(-22,0,56),p+d*58+A(-27,0,78)],float),120); ri=lambda q:np.abs(np.sin(q*78+.6*np.sin(q*31)))**.5*np.clip(1.25-1.7*q,0,1)
        h=tube(C*K,lambda q:K*np.interp(q,[0,.25,.55,.85,1],[12.6,12.,9.4,4.6,.5]),n=420,m=48,raw=True,disp=lambda q,a_:K*(1.25*ri(q)-.5+.35*np.sin(a_*7+q*9)*(1-q)),col=BONE,rough=.45,bone='head',name='horn'); u=np.repeat(np.linspace(0,1,420),48)[:len(h.v)] if len(h.v)>=420*48 else np.linspace(0,1,len(h.v)); x=px(h); gr=(1-ri(u))*np.clip(1.25-1.6*u,0,1); kr=np.clip(np.abs(noise(x*[1,1,.4],.22,5))*-9+1,0,1); h.col=np.clip(h.col*(1.06-.55*gr-.30*kr*(u<.7)+.10*noise(x,.10,3))[:,None],.01,1); h.col=lerp(h.col,hexc('#4a3524'),(S_(.74,1,u)*.8)[:,None]); h.col=lerp(h.col,h.col*[.80,.66,.50],np.clip(.8-1.6*u,0,1)[:,None]); out.append(h)
        for q,l in((1.25,34),(1.75,26)): b=ip(s*q)+inn(s*q)*8+A(0,0,-9); out.append(ball(b,4.2,'head',BRZ,'perle',10,.95,.3)); out.append(sleeve(b+A(0,0,-9),(0,0,-1),4.4,9,'head',groove=False)); out.append(quaste(b+A(0,0,-12),l,4,46,'head','quaste',hexc('#b08a4c'),int(9+s+q*9)))
        t=np.linspace(0,1,25)[:-1]; er=m.lm[234 if s<0 else 454]+A(-16,s*4,-30); out+=[wire(er+np.stack([0*t,2*np.cos(t*6.28),-6+6*np.sin(t*6.28)],-1),1.2,'head','perle',BRZ,24,8,.3,.95),drop(er+A(0,0,-9),22,5.4,'head',BRZ,0,'perle')]
    return out
def axt():
    b='itemR'; cx=1500; cz=880.; g=blatt(SHEET,(1404,78,1582,322),cx,cz,b,6.,13,keep=lambda X,Y:~((X<1488)&(Y>240))); g.band(lambda P:.6*hammer(P,3,1.)+2.4*g_bild(g,P,cx,cz)+.7*np.exp(-((g_out(g,P,cx,cz)-13)/1.6)**2),5); m=g.mesh('klinge',b,BRZ,1,1,rough=.36,metal=.95); q=px(m); rb=g_bild(g,q,cx,cz); m.col=relief(rb,.0,.8,BRZ); m.rough=np.zeros(len(m.v))+.5-.16*rb; ed=S_(9,3,g_out(g,q,cx,cz)); m.col=lerp(m.col,hexc('#cfa65a'),(ed*.6)[:,None]); m.rough=np.clip(m.rough-.12*ed,.25,1); out=[m]
    n=700; z=cz-np.linspace(316,800,n); C=np.stack([0*z,0*z,z],-1); w=np.linspace(0,1,n); sh=tube(C*K,9.*K,n=n,m=36,raw=True,disp=lambda t,a:K*1.3*np.maximum(np.abs(np.sin((t*62+a/(2*np.pi))*np.pi))**.35,np.abs(np.sin((t*62-a/(2*np.pi))*np.pi))**.35),col=hexc('#5a2a1c'),rough=.7,bone=b,name='schaft'); sh.col=sh.col*(1+.4*noise(px(sh),.3,3))[:,None]; out.append(sh)
    for y0,y1,r in((316,358,14),(434,456,13.5),(562,592,14),(768,812,14)): out.append(patina(rohr([(A(0,0,cz-y0),r),(A(0,0,cz-y1),r)],b,'zwinge',lambda t,a,L:2.2*((t<.14)|(t>.86))+.9*(np.abs(t-.5)<.06)+hammer(np.stack([np.cos(a)*12,np.sin(a)*12,t*L+y0],-1),4,.5),m=70),4))
    out.append(ball((0,0,cz-812),13.5,b,BRZ,'zwinge',18,.95,.35,np.diag([1,1,.55]))); out.append(wire([(0,0,cz-300),(0,0,cz-330)],11.5,b,'zwinge',BRZ*.8,20,30,.4,.95)); 
    for y in(272,296): out+=[rivet((x,s*6.5,cz-y),(0,s,0),3.2,b) for x in(6,) for s in(1,-1)]
    return anlegen(out,(0,0,cz-560),grip(WR*[1,-1,1],-1,.98/.9*.9))
def g_out(g,P,cx,cz): return map_coordinates(g.outline,[(cz-P[:,2]-78)*4,(P[:,0]+cx-1404)*4],order=1,mode='constant',cval=0.)
def g_bild(g,P,cx,cz): return map_coordinates(g.bild,[(cz-P[:,2]-78)*4,(P[:,0]+cx-1404)*4],order=1,mode='constant',cval=0.)*S_(3,7,g_out(g,P,cx,cz))
SCUFF=dict(unter=.8,gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,band=.6)
GROUPS=dict(umhang=umhang,kragen=kragen,leib=leib,schoss=schoss,guertel=guertel,arme=arme,beine=beine,kopf=kopf,haar=haar,bart=bart_,reif=reif,axt=axt)
GR=grip(WR*[1,-1,1],-1,.98); GR2=grip(strecke(WR)*[1,-1,1],-1,.98)
MALEN=True
def load(which=None):
    out=sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or GROUPS)],[])
    if which is None and MALEN: import farbe; farbe.malen(out,'haeuptling-2b.png',CX[:3],ROW,fit=(.98,879.,[217,551,857]))
    return anlegen_haar(strecke(out,rig={'itemR':(GR,GR2)}))
if __name__=='__main__': sys.modules['haeuptling']=sys.modules['__main__']; build(sys.modules['__main__'])
