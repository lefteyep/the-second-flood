"""Orvell, storm mage of the Steelcrown. Built by hand from steelcrown-helden-c.png (front, down to the knee) and menschen-helden.jpg (hem, boots).
Unit: centimetres. f forward, d to his left, z up. Same joints as Tamrin plus the cape; the coat is open in front, so its left and right front joints are not tied together."""
import sys,numpy as np,ek,foot,arm,tam
from ek import *
from tam import C,add,both,parts,X0,lum,grid,g_,studs,bdist,fist,merge,SWA,FI,WR,EL,SH,fuzz,lea,metal,fr,buckle,crease,blade,body,tof,zsplit,KN,GOLD,RAG,iron,wool
sys.path.append('/root/w/iva')
c_=.01
def setl(a,b): a[:]=b
setl(tam.BZ,[14,35,50,70,90,104,112,118,122,130,140,148,155,160,165,169]); setl(tam.BW,[34.6,31.6,28.8,25.4,21.6,18.0,16.0,15.0,14.8,15.8,17.4,18.4,18.2,16.8,14.2,10]); setl(tam.BF,[21.6,20.9,20.2,19.2,17.8,16.4,15.3,14.6,14.4,14.8,14.8,14.2,13.2,12.4,11.2,9.8]); setl(tam.BB,[23,21.6,20.2,17.6,14.6,12.4,11.2,10.6,10.6,11.8,13,13.4,13.4,13.0,12.2,11.2])
COAT=hexc('#201f20'); COPPER=hexc('#7d5a3c'); PIPE=hexc('#6d5139'); BELT=hexc('#3b2d25'); PALE=hexc('#7d7369'); DARKST=hexc('#3d3631'); BLUE=foot.BLUE*.78; SK=A(.36,.175,.112)*.66; HEM=19.
import tuch; from tuch import Tuch,Blatt,ypx
SH_=Blatt('orvell-modellblatt',912,(301,665,1052)); TX={}
def tex(n):
    if TX: return TX[n]
    B=SH_; y,x=B.yy,B.xx; er=lambda m:tuch.binary_erosion(m,iterations=1); bx=B.box; warm=er(tuch.binary_closing((B.sat>.30)&(B.lum>.16)&(y<470),iterations=2)); L=lambda x0,y0,x1,y1,w:np.abs((x-x0)*(y1-y0)-(y-y0)*(x1-x0))/np.hypot(x1-x0,y1-y0)<w
    st=(L(348,176,308,248,17)&(y<262))|(L(308,248,240,367,17)&(y>240)&(y<372))|(L(240,367,203,447,16)&(y>355)&(y<462))|bx(225,380,350,384)|bx(290,328,228,270)
    TX['cf']=Tuch(B,B.fg&~st&(y>205)&(y<826)&(x>np.interp(y,[205,290,380,480,620,827],[236,226,229,200,180,156]))&(x<np.interp(y,[205,290,380,480,620,827],[360,378,374,406,428,458]))&~((y>395)&(np.abs(x-302)<np.interp(y,[395,480,620,827],[0,4,9,18])))&~((y<285)&((x<262)|(x>340))),big=.7,fine=.05,stain=.6,box=(140,480,195,832))
    TX['cs']=Tuch(B,B.fg&bx(622,690,548,824),big=.6,fine=.05,stain=.6,box=(615,697,540,830))
    TX['kb']=Tuch(B,B.fg&(y>280)&(y<784)&(np.abs(x-1052)<np.interp(y,[280,300,430,620,784],[92,104,126,150,168])),big=2.3,fine=.06,vert=16.,wide=18.,nar=2.2,stain=.8,box=(870,1235,270,790)); TX['ks']=Tuch(B,B.fg&(y>330)&(y<784)&(x>704)&(x<np.interp(y,[330,430,620,784],[738,746,766,786])),big=1.8,fine=.06,vert=16.,wide=14.,nar=2.,stain=.8,box=(695,800,320,790))
    sl=B.fg&(B.lum<.42)&~B.blue; er2=lambda m:tuch.binary_erosion(tuch.binary_closing(m,iterations=3)&B.fg,iterations=2); k=dict(big=.45,fine=.05,vert=2.,wide=8.,nar=2.,stain=.5); TX['sf']=Tuch(B,er2(sl&bx(384,512,285,440)&(x>384+(y-300)*.45)),box=(376,520,270,455),**k); TX['ss']=Tuch(B,er2(sl&bx(640,702,300,448)),box=(630,712,280,460),**k); TX['sb']=Tuch(B,er2(sl&bx(838,935,300,446)),box=(828,945,280,456),**k)
    return TX[n]
def cols(p,rgb,base,med,blue,blmed,tm,seed,k=1.):
    """painted colour: rgb linear from the sheet; dark cloth relative to its middle tone, blue cloth as brightness of the team colour"""
    two=lambda a:np.concatenate([a.reshape(-1,*a.shape[2:])]*(2 if len(p.v)==2*a.shape[0]*a.shape[1] else 1)) if a.ndim>1 else a
    c,t=two(rgb),two(tm); a,b=fuzz(p,seed,.55); L=c@A(.2126,.7152,.0722); w=(1+.07*a+.10*b)[:,None]; p.col=lerp(base*np.clip(c/med,.3,9)**1.25*w,blue*(np.clip(L/blmed,.25,3.)[:,None])*w,t[:,None]); p.team=t.copy(); p.rough=np.clip(.82+.05*b,.5,.95); p.metal[:]=0; return p
CAPEJ={'capeS':('chest',(-.10,.150,1.57)),'capeT':('capeS',(-.20,.330,.93))}; CAPEM={'capeA':(-.165,0,1.56),'capeB':(-.265,0,.93)}; CAPETIP=dict(side=(-.27,.44,.14),mid=(-.40,0,.14))
def WB(P):
    z=zsplit(P); a=sst(144,130,z); b=sst(127,117,z); k=sst(113,95,z); m=sst(84,58,z); y=P[:,1]; t=np.abs(np.arctan2(y,P[:,0]-X0*.01)); W={'chest':1-a,'spine':a*(1-b),'hips':a*b*(1-k)}
    f=1-sst(KN[0],KN[1],t); bk=sst(KN[1],KN[2],t); s=1-f-bk
    for i,q in zip('FSB',(f,s,bk)):
        mid=.5*(1-sst(0,.10,np.abs(y))) if i=='B' else 0*y     # joined behind, open in front
        for n,g in(('L',y>=0),('R',y<0)): w=a*b*k*q*np.where(g,1-mid,mid); W['r'+i+n]=w*(1-m); W['u'+i+n]=w*m
    return W
# ---------------------------------------------------------------- cloth
def brocade(p,s,z,seed,blue=None,copper=1.):
    """dark woven coat cloth: small slanting quilt, copper thread rubbed bare in short strokes. s, z: cm on the cloth"""
    two=lambda a:np.r_[a.ravel(),a.ravel()] if len(p.v)==2*np.size(a) else a.ravel(); s,z=two(s),two(z); w=2.3; a=np.abs(((s+z)/w)%1-.5)*2; b=np.abs(((s-z)/w)%1-.5)*2; line=np.maximum(sst(.84,.99,a),sst(.84,.99,b)); q=np.stack([s,z,0*s],-1); n=p.normals(); ar,br=fuzz(p,seed,.55); p.v=p.v-n*(line*.0007)[:,None]
    st_=.80*sst(.74,.92,ridged(q,1.45,2,seed+3))*sst(-.45,.1,noise(q,.8,seed+4)); fl=.6*sst(.66,.88,noise(q@rot('z',40)*A(.7,2.6,1),1.,seed+5)); cop=np.clip(.75*st_+.55*fl,0,1)*copper; base=COAT*(1+.16*ar+.20*br+.16*fbm(p.v,9,4,seed+6))[:,None]; t=np.zeros(len(p.v))
    if blue is not None: t=two(blue); base=lerp(base,BLUE*(1+.14*ar+.16*br+.18*fbm(p.v,9,4,seed+7))[:,None].clip(.3),t[:,None])
    p.col=lerp(base,COPPER*(.75+.4*br)[:,None],(.33*cop*(1-.45*t))[:,None]); p.col=p.col*(1+t*(.95*np.clip(.75*st_+.55*fl,0,1)-.30*line-.18))[:,None]; p.team=t*(1-.08*cop); p.rough=np.clip(.80-.12*cop+.05*br,.5,.95); p.metal=.25*cop; p.mat='cloth' if blue is not None else 'pad'; return p
def pipe(p,m):
    """copper piping: m 0..1 over the points"""
    p.col=lerp(p.col,PIPE*(.75+.35*noise(p.v,300,4))[:,None],m[:,None]); p.team=p.team*(1-m); p.rough=lerp(p.rough,.48,m); p.metal=lerp(p.metal,.55,m); return p
def edge_in(z): return crv(z,[HEM,65,100,119,139,165],[11.1,9.8,8.4,7.4,6.7,6.4])
def edge_out(z): return crv(z,[HEM,65,100,119,139,165],[20.6,17.4,15.2,14.2,13.0,12.6])
def gap(z): return .14+3.7*np.clip((113-z)/94,0,1)**.95
def fview(t,z,P):
    """front of the coat: piece by piece between slit, blue band and side seam, so that every painted edge lies on the modelled one"""
    d=P[...,1]*100; q=np.abs(d); y=ypx(SH_,z); Y=[205,290,380,480,620,827]; I=lambda *v:np.interp(y,Y,v); g,a,b,e=gap(z),edge_in(z),edge_out(z),np.maximum(np.abs(body(np.pi/2+0*z,z)[...,1]*100),edge_out(z)+1)
    def side(x):
        g0=0*g; o=np.where(q<a,x[0]+(q-g)/np.maximum(a-g,.1)*(x[1]-x[0]),np.where(q<b,x[1]+(q-a)/(b-a)*(x[2]-x[1]),x[2]+(q-b)/(e-b)*(x[3]-x[2]))); return o
    r=side((I(303,303,305,309,316,326),I(338,335.5,340,345,353,363),I(362,361,370,374,387,400),I(372,382,378,410,433,463))); l=side((I(301,301,300,298,293,287),I(272,274.5,273,272,263,255),I(244,245,241,237,225,214),I(232,222,225,197,177,152))); return np.where((d>=0)|(y<380),r,l),y     # above the belt the strap hides his right side in the picture, so his left side is used for both
def coatmap(t,z,P):
    a=np.abs((t+np.pi)%(2*np.pi)-np.pi); x,y=fview(t,z,P); y=np.where(y<292,292+np.abs((292-y+44)%88-44),y); y=np.where((y>346)&(y<367),692-y,np.where((y>=367)&(y<388),776-y,y)); f=(P[...,0]*100-X0); xs=665-f/tuch.K; m=68.; xs=622+np.abs((xs-622+m)%(2*m)-m); ys=ypx(SH_,z); ys=np.where(ys<552,552+(552-ys)*.65,ys); w=sst(1.22,1.02,a); A_,B_=tex('cf')(x,y),tex('cs')(xs,ys); return A_[0]*TX['cf'].med*w[...,None]+B_[0]*TX['cs'].med*(1-w)[...,None],A_[1]*w+B_[1]*(1-w),A_[2]*w+B_[2]*(1-w)
def ofolds(t,z):
    t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float)); return coatmap(t,z,body(t,z))[1]*1.0
def coat():
    u,v=grid(2600,1350); z=lerp(166.,HEM+.35*np.sin(u*40)*.5,v); e=tof(gap(z),np.maximum(z,HEM),0.); t=lerp(e,2*np.pi-e,u); P0=body(t,z); rgb,big,fine=coatmap(t,z,P0); ts=(t+np.pi)%(2*np.pi)-np.pi; big=big*lerp(1.,.5,sst(116,124,z)); P=body(ts,z,big+.35); d=np.abs(P0[...,1])*100; ft=np.cos(t)>0
    lu,lv=bdist(P); ed=np.minimum(lu,lu[-1:]-lu)/c_; eb=(lv[:,-1:]-lv)/c_; a,b=edge_in(z),edge_out(z); cord=np.maximum.reduce([g_(ed-.25,.16),ft*g_(d-a,.15),ft*g_(d-b,.15),g_(eb-.3,.18)]); seam=np.maximum(g_((np.abs(ts)-1.62)*22,.16),g_((np.abs(ts)-2.65)*22,.16))
    bl=ft*sst(a-.35,a+.15,d)*sst(b+.35,b-.15,d)*sst(1.02,1.30,rgb[...,2]/np.maximum(rgb[...,0],1e-4)); L=rgb@A(.2126,.7152,.0722); bm=np.median(L[bl>.8]); dm=np.median(rgb[(d>b+2)&ft&(z<110)],0); p=sheet(P,.55*c_,(fine+.18*cord-.12*seam)*c_,c=C(0,0,95),bone='hips',name='coat'); cols(p,rgb,COAT*A(1.,.97,.93),dm,BLUE*1.05,bm,bl,61); two=lambda a:np.r_[a.ravel(),a.ravel()]; m=two(np.clip(cord*1.3,0,1)); p.col=lerp(p.col,PIPE*(.8+.35*noise(p.v,300,4))[:,None],(.6*m)[:,None]); p.team*=1-.7*m; p.col[t.size:]*=.45; p.mat='cloth'; p.wfun=WB; add(p)
def inner():
    t,v=grid(260,160,-np.pi,np.pi,wrap=True); z=lerp(116,21.5,v); p=sheet(body(t,z,-2.6+.5*np.sin(t*14)*v),.5*c_,wu=True,c=C(0,0,80),bone='hips',name='inner'); lea(p,9,hexc('#12131a'),1.,.1); p.mat='black'; p.rough[:]=.95; p.wfun=tam.WB; add(p)
# ---------------------------------------------------------------- collars
def loft(NN,OO,ks,n,m,bulge=0.):
    a,v=grid(n,m,-1,1); h=1-np.abs(a); L=lambda T:np.stack([np.interp(h,ks,[q[i] for q in T]) for i in range(3)],-1); from scipy.ndimage import gaussian_filter1d as gf
    N_,O_=L(NN),L(OO); N_=gf(N_,n/60,axis=0,mode='nearest'); O_=gf(O_,n/170,axis=0,mode='nearest'); q=lerp(N_,O_,v[...,None]); q[...,1]*=np.sign(a); out=nrm((O_-N_)); q[...,2]+=bulge*np.sin(np.pi*v); return a,v,C(q[...,0],q[...,1],q[...,2])
def collars():
    ks=[0,.2,.4,.55,.7,.85,1.]; NN=[(15.8,.5,152),(13.8,3.2,158.5),(11.4,7.6,162.4),(8.,10.8,164.4),(0,11.9,165.),(-9.,10.2,165.4),(-13.9,0,165.6)]; OO=[(16.4,1.2,152),(14.8,4.7,159.),(12.2,8.4,164.8),(9.9,12.8,168.8),(2.6,12.3,172.5),(-6.8,10.8,175.),(-13.1,0,176.5)]
    a,v,P=loft(NN,OO,ks,1500,260); lu,lv=bdist(P); e=np.minimum(lv[:,-1:]-lv,np.minimum(lu,lu[-1:]-lu)+9)/c_; cord=g_(e-.28,.2); w=.35*noise(np.stack([a*4,v*1.5,0*a],-1).reshape(-1,3),1.,5).reshape(a.shape); p=sheet(P,.6*c_,(.22*cord+.10*w)*c_,c=C(-1,0,185),bone='chest',name='kragen'); brocade(p,a*42,v*14,71,np.ones_like(a),.55); pipe(p,np.r_[np.clip(cord*1.3,0,1).ravel(),np.clip(cord*1.3,0,1).ravel()]); add(p)
    # stand-up inner collar round the neck, closed in front down to the coat
    u,v=grid(900,420); psi=lerp(.028,2*np.pi-.028,u); h=np.abs((psi+np.pi)%(2*np.pi)-np.pi)/np.pi; top=np.interp(h,[0,.12,.3,.6,1],[166.8,170.,173.,173.8,174.]); z=lerp(top,153.,v); k=sst(169,155,z); rf,rd=lerp(7.8,14.4-3.2*sst(.4,.8,h),k**1.1),lerp(7.5,13.5,k); x=-2.4+rf*np.cos(psi)*(1+0*k)+1.2*k*np.cos(psi); y=rd*np.sin(psi); P=C(x-X0*0,y,z); lu,lv=bdist(P); e=np.minimum(lv,np.minimum(lu,lu[-1:]-lu))/c_; cord=g_(e-.22,.16); cr=.25*np.sin(z*1.5+2*np.sin(psi*2))*sst(171,166,z); p=sheet(P,.5*c_,(.17*cord+cr)*c_,c=C(-2.4,0,160),bone='chest',name='kragen'); brocade(p,psi*8,z,73,np.ones_like(u)*.9,.35); p.col*=.8; m=np.clip(cord*1.3,0,1).ravel(); pipe(p,np.r_[m,m]); p.wfun=lambda P:(lambda k:{'neck':.22*k,'chest':1-.22*k})(sst(162,172,P[:,2]*100)); add(p)
    t,v=grid(240,120,-np.pi,np.pi,wrap=True); p=sheet(C(-2.6+7.0*np.cos(t),6.8*np.sin(t),lerp(169.5-3.0*np.exp(-(t/.5)**2),150,v)),.3*c_,wu=True,c=C(-2.6,0,160),bone='chest',name='inner'); lea(p,75,hexc('#171412'),1.,.1); p.wfun=lambda P:(lambda k:{'neck':.6*k,'chest':1-.6*k})(sst(160,170,P[:,2]*100)); add(p)
    # small drop-shaped tab on the front closing
    Q=np.array([[15.0,0,158.5],[15.6,0,156.3],[16.3,0,153.5]]); q=tube(C(Q[:,0]-.2,Q[:,1],Q[:,2]),lambda t:(.10+.42*np.sin(np.pi*np.clip(t,0,1))**.8)*c_,60,14,bone='chest',name='clasp'); add(metal(q,77,PALE,1.,.3,.4,.4))
# ---------------------------------------------------------------- belts
def ribbon(Q,N,w,seed,name='belt',bone='chest',wf=None,k=1.,closed=True,n=1100,holes=True):
    """strap along a line Q (m) with outward normals N, width 2w cm"""
    from scipy.interpolate import splprep,splev
    tck,_=splprep(Q.T,s=0,per=closed); s=np.linspace(0,1,n); q=np.stack(splev(s,tck),1); N=np.stack([np.interp(s,np.linspace(0,1,len(N)),N[:,i]) for i in range(3)],1); T=nrm(np.gradient(q,axis=0)); N=nrm(N-T*(N*T).sum(1,keepdims=True)); S=np.cross(N,T); v=np.linspace(-1,1,90); P=q[:,None]+S[:,None]*(v*w*c_)[None,:,None]-N[:,None]*(.18*v**2*c_)[None,:,None]; e=np.broadcast_to((1-np.abs(v))*w,P.shape[:2]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]/c_; sti=np.sin(L*9)[:,None]*g_(e-.55,.09); p=sheet(P,.5*c_,(.10*sst(.45,.25,e)-.07*g_(e-.55,.1)+.03*sti)*c_,c=q.mean(0),bone=bone,name=name); lea(p,seed,BELT,k); 
    if wf: p.wfun=wf
    add(p); return q,T,N,S,L
def belts():
    BL=lambda P:{'hips':.6+0*P[:,2],'spine':.4+0*P[:,2]}; t=np.linspace(-np.pi,np.pi,121); Q=body(t,122.,1.7); Q[:,2]=1.22; N=nrm((Q-C(0,0,122))*A(1,1,0)); Q[-1]=Q[0]; ribbon(Q,N,1.95,81,wf=BL,n=1300); c=body(tof(A(-.4),A(122.),2.),A(122.),2.2)[0]; c[2]=1.22; buckle(c,A(0,1,0),A(0,0,1),A(1,0,0),4.7,4.6,.32,82,BL)
    for a in(.28,1.2,2.4,-2.4,-1.2): u,vv=grid(50,140,-1,1); q=body(a+u*.036,122.+0*u,2.1+.2*np.sin(vv*np.pi)); q[...,2]=1.22+(vv-.5)*.047; p=sheet(q,.4*c_,.05*sst(.6,.9,np.abs(u))*c_,c=C(0,0,125),bone='hips',name='strap'); lea(p,83,BELT,1.1); p.wfun=BL; add(p)
    # strap from the left shoulder to the right hip, closed round the back
    def side(d,back):
        z=146.+1.77*d; z=np.minimum(z,165.); tt=tof(d,z,1.2,back); o=1.45+1.1*sst(128,123,z)*(1-back); q=body(tt,z,o); return q
    dl,dr=10.4,-17.4; F=side(np.linspace(dr,dl,26),False); B=side(np.linspace(dl,dr,26),True); top=C(np.linspace(8.,-9.,7),np.array([11.4,12.8,13.5,13.7,13.5,12.8,11.4]),165.6+.5*np.sin(np.linspace(.3,np.pi-.3,7))); z0=146.+1.77*dr; tl=np.linspace(tof(A(dr),A(z0),1.2)[0],-(2*np.pi-tof(A(dr),A(z0),1.2,True)[0])%(-2*np.pi),7)[1:-1]; low=body(tl,z0-11.*np.sin(np.linspace(0,np.pi,7)[1:-1])**.8,2.3); Q=np.r_[F[:-1],top,B[1:],low]; Q=np.r_[Q,Q[:1]]; N=Q-C(0,0,150); N[:,2]*=.25; k=np.clip((Q[:,2]-1.655)/.02,0,1)[:,None]; N=nrm(lerp(nrm(N),A(0,.15,1),k)); WS=lambda P:(lambda a,b:{'chest':1-a,'spine':a*(1-b),'hips':a*b})(sst(144,130,P[:,2]*100),sst(126,116,P[:,2]*100))
    q,T,N_,S,L=ribbon(Q,N,2.1,84,'belt',wf=WS,k=1.45,n=1700); sp=parts[-1]; sp.f=sp.f[~((sp.v[sp.f][:,:,0]<-.055)&(sp.v[sp.f][:,:,2]>1.12)).any(1)]     # behind, the strap lies under the cape
    i=np.argmin(np.linalg.norm(q-body(tof(A(1.7),A(149.),1.5),A(149.),1.5)[0],axis=1)); n0=len(parts); buckle(q[i]+N_[i]*.45*c_,S[i],T[i],N_[i],6.4,6.2,.50,85,WS,'chest')
    for b_ in parts[n0:]: b_.col=b_.col/np.maximum(b_.col@A(.2126,.7152,.0722),1e-4)[:,None]*0+A(.50,.50,.51)*(np.clip((b_.col@A(.2126,.7152,.0722))/np.median(b_.col@A(.2126,.7152,.0722)),.45,1.5))[:,None]; b_.metal[:]=.85; b_.rough=np.clip(b_.rough-.10,.26,.6)
    j=[np.argmin(np.abs(L-L[i]-x)) for x in(-26,-22.5,-19,-15.5,-12,-8.5,8,11,14)]; h=studs(q[j]+N_[j]*.42*c_,N_[j],.75,'chest',86,lambda p,s:lea(p,s,hexc('#15100d'),1.,0)); h.wfun=WS; add(h)
# ---------------------------------------------------------------- shoulder wings: pale steel feathers standing outwards
def mantO(a,v):
    ph=lerp(.62+.12*np.clip(v,0,1.1),np.pi-.40,a); c,s_=np.cos(ph),np.sin(ph); kx=[0,.2,.4,.6,.8,1.,1.2]; w=crv(v,kx,[13.8,18.,23.0,28.2,33.,36.,38.]); f=crv(v,kx,[11.5,14.,15.4,16.2,16.8,17.2,17.4]); b=crv(v,kx,[13.,16.,18.4,19.6,20.2,20.6,20.8]); q=np.where(c>0,f,b); r=(np.abs(c/q)**2.2+np.abs(s_/w)**2.2)**(-1/2.2); zs=crv(v,kx,[167.,166.4,162.6,155.,146.,137.5,129.]); zf=crv(v,kx,[165.2,163.2,158.4,152.6,146.6,141.,135.]); return C(r*c-1.6*np.abs(s_)**2,r*s_,lerp(zf,zs,np.abs(s_)**2.))
OC=C(-2,13,148)
def wfW(P):
    s_=sst(12,29,np.abs(P[:,1])*100); g=sst(165,140,P[:,2]*100); return {'chest':.88-.66*s_,'padL':.12+(.50-.18*g)*s_,'armL':(.16+.18*g)*s_}
def wings():
    """pale feathers: the upper rows stand outwards, the lower ones hang over the shoulder"""
    rows=[(.00,.31,12,3.4,.96),(.09,.43,14,3.6,.88),(.19,.55,15,3.8,.72),(.30,.66,16,3.9,.53),(.41,.77,16,4.0,.36),(.53,.87,15,4.0,.21)]; L=[]
    for k,(v0,v1,n,W,lift) in enumerate(rows):
        for i in range(n):
            rg=np.random.default_rng(300+40*k+i); a=np.clip((i+.5*(k%2)+.15)/(n-.25),0,1); ph=lerp(.68,np.pi-.40,a); ss=np.sin(ph)**2; av=lambda x,y:mantO(A(x),A(y))[0]; sw=.17*(1-2*a)*(1-.4*k/5); ve=v0+(v1-v0)*rg.uniform(.86,1.10)*(1-.16*(1-ss)); R=av(a,v0-.02); T=av(a+sw+rg.uniform(-.012,.012),ve); l=np.linalg.norm(T-R)*1.06+.012; e=1e-3; am=a+sw/2; vm=(v0+ve)/2; N=np.cross(av(am+e,vm)-av(am-e,vm),av(am,vm+e)-av(am,vm-e)); N=nrm(N); N=N if N@((R+T)/2-OC)>0 else -N; O_=nrm(A(.35*np.cos(ph),1.,[.44,.34,.16,-.06,-.19,-.28][k]-.20*rg.random())); D=nrm(lerp(nrm(T-R),O_,lift*ss)); T=R+D*l*(1.-.20*lift+(.16 if k<2 else .06 if k==2 else 0.)*ss); N=nrm(N-D*(N@D)+A(0,0,1)*lift*ss*.9); N=nrm(N-D*(N@D)); T=T+N*(.45+.16*(5-k)+.34*(i%2)+rg.uniform(-.3,.45))*c_; R=R+N*(-.5+.16*(5-k))*c_; T=T+N*.5*c_*(k>2)*ss; R=R+N*.5*c_*(k>2)*ss; w=W*rg.uniform(.9,1.1)*lerp(.78,1.,ss)
            q=blade(R,T,N,w,.6,300+40*k+i,1.,k,[.50,.84,1.,.74,.47,.24,.10,.01]); m=q.shade[:,None]; q.col=q.col/np.maximum(tam.STEEL*A(.80,.81,.83),1e-4)*hexc('#918276'); q.metal*=.55; q.rough=np.clip(q.rough+.12,.35,.9); q.wfun=wfW; L.append(q)
    both(*L)
    a,v=grid(420,220); Q=mantO(lerp(.12,.88,a),lerp(.0,.62,v)); N=gnormals(Q); N=N*np.sign((N*(Q-OC)).sum(-1,keepdims=True)); p=sheet(Q-N*1.2*c_,.4*c_,c=OC,bone='chest',name='padfloor'); lea(p,87,hexc('#231d1a'),1.); p.wfun=wfW; both(p)
# ---------------------------------------------------------------- arms and hands
def arms():
    axu,axl=nrm(EL-SH),nrm(WR-EL); L=np.linalg.norm(WR-EL); Cc=[SH-axu*.055+A(0,-.05,.012),SH+axu*.02,SH+axu*.13,lerp(SH,EL,.78),EL,lerp(EL,WR,.4),lerp(EL,WR,.75),WR+axl*.012]
    fo=lambda t,a:(arm.crump(a,t*300,91,1.2,.35,.6)*sst(0,.2,t)+.20*g_((t-.985)*60,.5)+.14*g_((t-.955)*60,.25))*c_
    q=tube(Cc,lambda t:np.interp(t,[0,.10,.28,.5,.65,.85,.97,1],[5.6,6.2,6.1,6.0,5.8,5.0,4.7,4.6])*c_,1100,340,up=(1,0,0),bone='armL',name='sleeve',disp=fo); d,f,z=q.v[:,1]*100,q.v[:,0]*100-X0,q.v[:,2]*100; y=ypx(SH_,z); y=np.where(y<304,304+(304-y)*.7,y); n=q.normals(); w=np.stack([np.clip(n[:,0],0,1)**2,np.clip(n[:,1],0,1)**2+.02,np.clip(-n[:,0],0,1)**2]); w/=w.sum(0); K=tuch.K; L=[tex(k_)(x_,y) for k_,x_ in(('sf',301+(d-1.5)/K),('ss',665-f/K),('sb',1052-(d-1.5)/K))]; rgb=sum(a[0]*TX[k_].med*b[:,None] for a,b,k_ in zip(L,w,('sf','ss','sb'))); h=sum((a[1]+a[2])*b for a,b in zip(L,w)); q.v=q.v+n*(h*c_)[:,None]
    a_,b_=fuzz(q,92,.5); q.col=COAT*A(1.05,.97,.88)*np.clip(rgb/np.median(rgb,0),.3,8)**1.25*(1+.07*a_+.1*b_)[:,None]; q.rough=np.clip(.82+.05*b_,.5,.95); q.metal[:]=0; q.team[:]=0; q.mat='pad'; m=np.clip(g_((q.t-.985)*60,.5)+g_((q.t-.955)*60,.25),0,1); pipe(q,m); q.wfun=lambda P:(lambda t:{'armL':1-t,'foreL':t})(sst(-.05,.06,(P-EL)@nrm(WR-SH))); both(q)
    import iva; iva.K; K0=iva.K; iva.WR=WR+axl*.004; iva.FIN=FI+(FI-WR)*0; iva.SKIN=iva.SKIN
    p=iva.hand('L',0.); p.v=iva.WR+(p.v-iva.WR)*1.16; l=p.col.mean(1,keepdims=True)/iva.SKIN.mean(); p.col=np.clip(SK*lerp(1.,l,.85),0,1)*(1+.14*fbm(p.v,60,4,3))[:,None]; p.team[:]=0; p.metal[:]=0; p.rough[:]=.55; p.name='hand'; p.bone='handL'; p.mat='skin'; add(p)
    m=A(1,-1,1); p=fist(FI*m,SWA,(WR-FI)*m,(0,-1,0),'handR',129,1.0); n=p.normals(); cv=fbm(p.v,130,3,5); red=sst(.2,.8,noise(p.v,60,8)); p.v=p.v-n*(.00025*sst(.6,.9,ridged(p.v,260,2,6)))[:,None]; p.col=SK*(1+.16*cv)[:,None]; p.col=lerp(p.col,SK*A(1.15,.78,.72),(.35*red)[:,None]); p.rough=.55+.05*cv; p.metal[:]=0; p.team[:]=0; p.mat='skin'; p.name='hand'; add(p)
    for s_,b in((1,'L'),(-1,'R')):
        m=A(1,s_,1); w0,f0=WR*m,FI*m; ax=nrm(w0-EL*m); t,v=grid(160,120,-np.pi,np.pi,wrap=True); a0=w0-ax*.05; mid=w0+(f0-w0)*.34; K_=v[...,None]; X=(1-K_)**2*a0+2*K_*(1-K_)*w0+K_**2*mid; e1=nrm(np.cross(ax,A(0,0,1))+A(1e-6,0,0)); e2=np.cross(ax,e1); r=crv(v,[0,.5,1],[.034,.031,.028]); q=sheet(X+(e1*np.cos(t)[...,None]*.92+e2*np.sin(t)[...,None])*r[...,None],.003,0*v,wu=True,c=w0,bone='hand'+b,name='wrist'); q.col=SK*(1+.12*fbm(q.v,60,4,6))[:,None]; q.rough[:]=.56; q.metal[:]=0; q.team[:]=0; q.mat='skin'; q.wfun=(lambda b,w0,ax:lambda P:(lambda h:{'hand'+b:h,'fore'+b:1-h})(sst(-.03,.02,(P-w0)@ax)))(b,w0,ax); add(q)
# ---------------------------------------------------------------- cape
def capeP(u,z,o=0.):
    """cape behind body and arms: u -1 his right .. 1 his left"""
    w=crv(z,[26,50,82,110,130,146,155,163,168],[40.6,38.,33.8,30.,27.6,25.4,22.,14.8,12.]); b=crv(z,[26,50,82,110,130,146,155,163,168],[28.6,26.4,22.6,19.2,18.0,18.0,18.2,16.8,14.6]); f0=crv(z,[26,50,90,130,150,163,168],[-7.2,-7.6,-8.6,-9.5,-8.5,-4.,-4.]); th=u*np.pi/2; c,s=np.cos(th),np.sin(th); return C(f0-(b+f0+o)*np.abs(c)**.62,(w+o*.6)*np.sign(s)*np.abs(s)**.95,z)
def cape():
    u,v=grid(2300,1350,-1,1); z=lerp(167.5,28.2-1.6*np.cos(u*np.pi/2)+RAG(u*40+3)*.75,v**.96); P0=capeP(u,z); d,f=P0[...,1]*100,P0[...,0]*100-X0; y=ypx(SH_,z); y0=y; y=np.where(y<450,304+(y-165)/285.*146,y); lim=np.interp(y,[280,300,430,620,784],[90,102,124,148,166]); xb=1052-np.clip(d/tuch.K,-lim,lim); xs=665-f/tuch.K; xs=np.clip(xs,706,np.interp(y,[330,430,620,784],[736,744,764,784])); ys=np.where(y0<470,352+(y0-165)/305.*118,y0); a_=np.abs(u); w=sst(.74,.60,a_); A_,B_=tex('kb')(xb,y),tex('ks')(xs,ys); rgb=A_[0]*TX['kb'].med*w[...,None]+B_[0]*TX['ks'].med*(1-w)[...,None]; big=A_[1]*w+B_[1]*(1-w); fine=A_[2]*w+B_[2]*(1-w); big=big*sst(160,140,z)+.5*np.sin(u*31+z*.02)*sst(120,40,z)*(1-w)
    P=capeP(u,z,big); lu,lv=bdist(P); cord=g_(np.minimum(lu,lu[-1:]-lu)/c_-.3,.2); p=sheet(P,.5*c_,(.2*cord+fine)*c_,c=C(10,0,95),bone='chest',name='cape'); bl=sst(1.0,1.30,rgb[...,2]/np.maximum(rgb[...,0],1e-4)); L=rgb@A(.2126,.7152,.0722); cols(p,rgb,COAT*1.4,TX['cs'].med,BLUE*.92,np.median(L),bl,34); two=lambda a:np.r_[a.ravel(),a.ravel()]; pipe(p,two(np.clip(cord*1.3,0,1))); p.col[z.size:]*=.8; st_=sst(-.4,1.2,fbm(p.v,9,4,72)+.5*fbm(p.v,60,3,73)); lo=sst(95,30,p.v[:,2]*100); l_=(p.col@A(.2126,.7152,.0722))[:,None]; p.col=lerp(p.col*.64,l_*.80*A(1.05,.98,.92),(.34+.16*st_+.16*lo).clip(0,.65)[:,None]); p.team=p.team*(1-.14*st_-.12*lo*st_); p.rough=np.clip(p.rough+.08,.8,.98); p.mat='cloth'
    def wf(P):
        z=P[:,2]*100; y=P[:,1]*100; a=sst(162,150,z); B=sst(135,70,z); s=sst(6,21,np.abs(y)); W={'chest':1-a,'capeA':a*(1-s)*(1-B),'capeB':a*(1-s)*B}
        for n,g in(('L',y>=0),('R',y<0)): W['capeS'+n]=a*s*(1-B)*g; W['capeT'+n]=a*s*B*g
        return W
    p.wfun=wf; add(p); i=np.linspace(0,P.shape[0]-1,360).astype(int); fr(P[i,-1],nrm(P[i,-1]-P[i,-10]),1.6,37,wf,'chest',BLUE*.25,.09)
# ---------------------------------------------------------------- staff
SL=215.; GRIP=130.
def weapon_info(): return dict(joint='itemR',kind='staff, one hand',grip=(FI*A(1,-1,1)).round(4).tolist(),towards_head=nrm(A(*SWA)).round(4).tolist(),grip_above_foot=GRIP*.01,length=SL*.01,spark_from_grip=(SL-22.-GRIP)*.01,prongs_spread_along=[-.711,-.554,-.434],shaft_radius=.0165)
def staff():
    at=FI*A(1,-1,1); ax=nrm(A(*SWA)); x=A(-.711,-.554,-.434); x=nrm(x-ax*(x@ax)); y=np.cross(ax,x); W=lambda s,p,q:at+(ax*(np.asarray(s,float)-GRIP)[...,None]+x*np.asarray(p,float)[...,None]+y*np.asarray(q,float)[...,None])*c_; B='itemR'
    def lathe(s0,s1,r,seed,name,k=1.,n=500,m=100,dsp=None,mat=None):
        a,s=grid(m,n,-np.pi,np.pi,s0,s1,wrap=True); R=r(s)+(0 if dsp is None else dsp(a,s)); R=np.maximum(R*np.minimum(sst(-.01,.4,s-s0),sst(-.01,.4,s1-s))**.5,.02); P=W(s,R*np.cos(a),R*np.sin(a)); p=Part(P.reshape(-1,3),grid_f(*a.shape,True,False),(.5,)*3,.6,bone=B,name=name).orient(); (mat or (lambda p,s:metal(p,s,DARKST,k,.75,1.,.46)))(p,seed); add(p); return p
    lathe(9,172,lambda s:0*s+1.65,1,'shaft',1.,1500,120,lambda a,s:.07*noise(np.stack([np.cos(a)*1.4,np.sin(a)*1.4,s*.25],-1).reshape(-1,3),1.,3).reshape(a.shape)-.05*sst(.7,.95,np.abs(np.sin(s*.9+a*1.)))*0+.13*np.maximum(g_(((s*.30+a/np.pi)%1)-.5,.10),g_(((s*.30-a/np.pi)%1)-.5,.10))*sst(116,117,s)*sst(145,144,s),lambda p,s:tam.tooled(metal(p,s,DARKST,1.05,.75,1.,.46),171,80.,1.,'#8a7058'))
    for i,(s,h,r) in enumerate(((15.8,1.4,2.15),(19.6,1.4,2.15),(25,1.8,2.2),(115.5,1.9,2.2),(146,1.9,2.2),(163.4,1.9,2.35))): lathe(s-h/2,s+h/2,(lambda s,h,r:lambda q:r+.18*np.cos((q-s)/h*4*np.pi))(s,h,r),3+i,'cap',1.25,90,100)
    lathe(0,12,lambda s:crv(s,[0,8.8,9.4,10.4,12],[.15,2.2,2.6,2.5,1.9]),9,'cap',1.1,160); lathe(166,176,lambda s:crv(s,[166,168,170,171,172.4,173.2,176],[2.1,2.1,2.6,3.5,3.4,2.7,2.0]),10,'cap',1.1,220,140); lathe(174,187,lambda s:crv(s,[174,177,181,187],[2.4,1.5,.75,.05]),11,'spike',1.2,160,60)
    for s_ in(1,-1):
        u,v=grid(150,900,-1,1); s=lerp(173.,SL,v); mid=crv(v,[0,.12,.35,.62,.85,1],[1.7,2.7,4.5,5.6,5.4,4.3]); w=crv(v,[0,.10,.30,.55,.80,.93,1],[.7,1.05,1.5,1.7,1.25,.65,.04]); p_=s_*mid+u*w; e=np.minimum((1-np.abs(u))*w,(1-v)*14); b=np.sin((v*33-np.abs(u*w)*1.5)*3.0); d=.32*np.exp(-np.abs(u*w)/.16)+.035*b*sst(.12,.35,np.abs(u))*sst(.05,.25,e)-.15*sst(.40,.1,e); Q=W(s,p_,0*u+.35*np.sin(v*np.pi)*0); f=[]
        for sd in(1,-1): f.append((Q+y*((.30+d*.8)*sd*sst(-.02,.12,e))[...,None]*c_))
        V=np.r_[f[0].reshape(-1,3),f[1].reshape(-1,3)]; F=grid_f(*u.shape,False,False); p=Part(V,np.r_[F,F[:,::-1]+u.size],PALE,.4,.8,bone=B,name='prong'); n=p.normals()[:u.size]; p.f=p.f if (n@y).mean()>0 else p.f[:,::-1]; metal(p,12+s_,PALE,.95,.45,.7,.42); g=np.r_[b.ravel(),b.ravel()]; p.col*=(1+.20*g)[:,None]; add(p)
    # small blue spark between the prongs: a few forked threads
    rg=np.random.default_rng(5); o=np.array([SL-22.,0,0]); L=[]
    for i in range(7):
        a=i*2*np.pi/7+rg.uniform(-.3,.3); d=np.array([np.sin(a)*1.1,np.cos(a)*1.0,rg.uniform(-.35,.35)]); n=6; T=o+np.outer(np.linspace(0,1,n),d)*rg.uniform(3.,5.2)+np.r_[np.zeros((1,3)),np.cumsum(rg.normal(size=(n-1,3))*.42,0)]; T[:,1]=np.clip(T[:,1],-2.9,2.9); L.append(tube(W(T[:,0],T[:,1],T[:,2]),lambda t:(.30-.22*t)*c_,16,5,bone=B,name='spark'))
    q=merge(L); q.col[:]=A(.10,.36,1.); q.glow[:]=3.; q.rough[:]=.4; q.metal[:]=0; q.team[:]=0; q.mat='glow'; q.name='spark'; add(q)
def legs():
    tam.legs()
def head():
    import kopfk; H=kopfk.orv()
    for p in H:
        if p.name=='skin':      # the neck stays inside the inner collar when the head turns
            x,y=p.v[:,0]+.024,p.v[:,1]; k=.13*sst(171.5,167.,p.v[:,2]*100)*sst(.75,.1,x/np.maximum(np.hypot(x,y),1e-6)); p.v[:,0]-=x*k; p.v[:,1]-=y*k
    add(*H)
def make(q=1.,only=None,weapon=True):
    ek.Q=q; parts.clear(); F_=dict(coat=coat,inner=inner,collars=collars,belts=belts,wings=wings,arms=arms,cape=cape,legs=legs,head=head)
    if weapon: F_['staff']=staff
    for k,f in F_.items():
        if only is None or k in only: f()
    for p in parts:
        if not hasattr(p,'mat'): p.mat='steel'
    return list(parts)
