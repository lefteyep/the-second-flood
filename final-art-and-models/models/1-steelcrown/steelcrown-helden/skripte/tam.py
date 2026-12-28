"""Tamrin, war priest of the Steelcrown. Built by hand from steelcrown-helden-c.png (front, down to the knee) and menschen-helden.jpg (hem, boots).
Unit: centimetres. f forward, d to his left, z up, ground 0, crown 195. Arms and legs sit on the Footman's joints, so every movement of the 24-joint skeleton fits."""
import os,numpy as np,ek,foot,arm
from ek import *
from foot import grid,g_,leather,cloth,studs,bdist,fist,merge,st,iron,EL,WR,SH,FI,SWA
from footbase import BLACK
import tuch; from tuch import Tuch,Blatt,ypx
X0=-1.2
def C(f,d,z): f,d,z=np.broadcast_arrays(np.asarray(f,float),np.asarray(d,float),np.asarray(z,float)); return np.stack([f+X0,d,z],-1)*.01
c_=.01; parts=[]
def add(*p): parts.extend(p)
def both(*p):
    for q in p:
        m=q.mirror()
        if hasattr(q,'wfun'): m.wfun=arm.mirw(q.wfun)
        add(q,m)
lum=lambda c:c@A(.2126,.7152,.0722)
WOOL=hexc('#97836f'); BLUE=foot.BLUE*.72; GLOVE=hexc('#352c27'); BELT=hexc('#33271f'); STEEL=hexc('#7b6d61'); OLDIRON=hexc('#4b423c'); WOODC=hexc('#43302410'[:7]); GOLD=hexc('#a88d63'); BORD=hexc('#6b6152'); STAIN=hexc('#5c432b'); DARK=hexc('#241b16'); LWOOL=.74*A(1.,.745,.545)*(lum(hexc('#97836f'))/lum(A(1.,.745,.545))) if True else 0
# ---------------------------------------------------------------- surfaces of cloth and leather
def fuzz(p,seed,k=1.):
    """felted wool: short matted fibres instead of a regular weave"""
    n=p.normals(); a=noise(p.v,420,seed)*.5+noise(p.v,900,seed+1)*.5; b=.55*fbm(p.v,110,3,seed+2)+.75*(ridged(p.v,210,2,seed+3)-.55); p.v=p.v+n*(.00062*k*b+.00016*k*a)[:,None]; return a,b
def wool(p,seed,fold=None,hem=None,col=WOOL):
    """fold: signed height of the folds in cm (valley < 0); hem 0..1 dirt towards the torn edge"""
    a,b=fuzz(p,seed); c=1+.12*a+.20*b+.13*fbm(p.v,7,4,seed+3)
    if fold is not None: c=c*(1+.30*np.tanh(fold/.9)-.12)
    p.col=np.asarray(col)*c[:,None].clip(.2)
    sp=sst(.30,.62,fbm(p.v,9,5,seed+4)); fl=sst(.55,.8,noise(p.v,120,seed+5)*.6+.5*noise(p.v,55,seed+6))*sst(-.1,.4,noise(p.v,10,seed+7)); k=.42*sp+.75*fl
    if hem is not None: k=k*(.45+.9*hem)+hem*sst(-.35,.5,fbm(p.v,11,5,seed+8))*.75
    mo=sst(.70,.92,ridged(p.v,78,2,seed+11)); p.col=p.col*(1-.20*mo)[:,None]; p.v=p.v-p.normals()*(.0005*mo)[:,None]
    k=np.clip(k*1.12,0,.85); p.col=lerp(p.col,STAIN*(.8+.5*fbm(p.v,40,3,seed+9))[:,None],k[:,None]); p.rough=np.clip(.92+.04*b,.85,1); p.metal[:]=0; p.team[:]=0; p.mat='pad'; return p
def tooled(p,seed,f=52.,k=1.,col='#7a5f47'):
    """shallow tooled ornament of short curling strokes, worn to a coppery edge"""
    r=ridged(p.v,f,2,seed); m=sst(.74,.90,r)*sst(-.35,.05,noise(p.v,f*.8,seed+1)); e=np.clip(sst(.62,.74,r)-m,0,1)*sst(-.2,.2,noise(p.v,f*.8,seed+1)); p.v=p.v-p.normals()*(.0007*k*m)[:,None]; p.col=lerp(p.col*(1-.45*k*m)[:,None],hexc(col),(.38*k*e)[:,None]); return p
def lea(p,seed,col,k=1.,worn=.5):
    """dark waxed leather, scuffed with pale short scratches"""
    n=p.normals(); g=ridged(p.v,130,3,seed); b=fbm(p.v,24,4,seed+1); p.v=p.v-n*(.0004*sst(.6,.92,g)+.0003*b)[:,None]; p.col=np.asarray(col)*k*(1+.40*b-.35*sst(.62,.95,g))[:,None].clip(.25)
    q=p.v@rot('x',35)@rot('z',20); s=sst(.70,.92,noise(q*A(230,60,150),1.,seed+3))*sst(-.1,.4,noise(p.v,18,seed+4)); p.col=lerp(p.col,hexc('#6f543c'),(.30*worn*s)[:,None]); p.rough=np.clip(.44+.10*b+.12*s,.3,.7); p.metal[:]=0; p.team[:]=0; p.mat='leather'; return p.wear(hexc('#6e543e'),.32,5,.45,.6)
def metal(p,seed,col,k=1.,rust=.5,dents=1.,rough=.42):
    n=p.normals(); h=noise(p.v,34,seed)*.0006+noise(p.v,80,seed+1)*.0003; pit=sst(.55,.82,noise(p.v,75,seed+2))*sst(-.1,.4,noise(p.v,14,seed+3)); q=p.v@rot('y',30)@rot('x',50); s=sst(.72,.93,noise(q*A(260,45,130),1.,seed+4)); p.v=p.v+n*((h-.0007*pit-.0004*s)*dents)[:,None]
    b=fbm(p.v,12,4,seed+5); p.col=np.asarray(col)*k*(1+.28*b+.10*noise(p.v,160,seed+6))[:,None].clip(.3); r=sst(.05,.55,fbm(p.v,13,5,seed+7)); p.col=lerp(p.col,hexc('#4a3322'),np.clip(rust*(.55*r+.5*pit+.35*s),0,.85)[:,None]); p.rough=np.clip(rough+.14*r*rust+.2*pit+.06*b,.25,.9); p.metal=1-.5*np.clip(rust*r+pit,0,1); p.team[:]=0; p.mat='steel'; return p.wear(np.clip(np.asarray(col)*k*2.6,0,.62),.55,4.5,.34,.65)
def blue(p,seed,k=1.):
    a,b=fuzz(p,seed,.8); w=np.sin(p.v[:,2]*1500)*np.sin(p.v[:,1]*1500); p.col=BLUE*k*(1+.10*a+.14*b+.06*w+.18*fbm(p.v,8,4,seed+3))[:,None].clip(.3); p.team[:]=1; p.rough=.9+.04*b; p.metal[:]=0; p.mat='cloth'
    t=sst(.62,.85,ridged(p.v,70,2,seed+4))*sst(0,.4,noise(p.v,16,seed+5)); p.col=lerp(p.col,hexc('#4a4032'),(.30*t)[:,None]); return p
# ---------------------------------------------------------------- body
BZ=[22,35,50,70,90,104,112,116,120,130,140,148,155,160,165,169]
BW=[36,34.4,31.6,27.4,23.2,19.2,17.0,16.3,16.7,18.7,19.6,19.8,19.0,17.4,14.3,10.]
BF=[20.2,19.9,19.4,18.6,17.6,16.4,15.6,15.4,15.7,16.6,16.6,15.8,14.2,12.8,11.2,9.8]
BB=[20.6,19.4,17.8,15.6,13.4,11.6,10.4,10.0,10.4,12.0,13.4,14.0,14.2,13.8,12.8,11.2]
def body(t,z,o=0.):
    """t 0 front, pi/2 left, pi back"""
    t,z,o=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float),np.asarray(o,float)); c,s=np.cos(t),np.sin(t); w=crv(z,BZ,BW)+o; q=np.where(c>0,crv(z,BZ,BF),crv(z,BZ,BB))+o; e=2.25; r=(np.abs(c/q)**e+np.abs(s/w)**e)**(-1/e); return C(r*c,r*s,z)
def tof(d,z,o=0.,back=False):
    """angle for a sideways distance d"""
    t=np.asarray(d,float)*0; lo=np.zeros_like(t); hi=np.full_like(t,np.pi/2)
    for _ in range(26):
        m=(lo+hi)/2; y=body(np.pi-m if back else m,z,o)[...,1]*100; b=y<np.abs(d); lo=np.where(b,m,lo); hi=np.where(b,hi,m)
    m=(lo+hi)/2*np.sign(d); return np.pi-m if back else m
def zsplit(P): return P[:,2]*100
KN=A(.55,np.pi/2,2.55)
def WB(P):
    """body cloth: chest, spine, hips above the belt; below it six chains of two joints (r at the belt, u at the knee), front, side and back on each side"""
    z=zsplit(P); a=sst(140,124,z); b=sst(122,112,z); k=sst(110,92,z); m=sst(84,58,z); t=np.arctan2(P[:,1],P[:,0]-X0*.01); W={'chest':1-a,'spine':a*(1-b),'hips':a*b*(1-k)}
    nm=['FL','SL','BL','BR','SR','FR']; kn=np.r_[KN,2*np.pi-KN[::-1]]; tt=t%(2*np.pi)
    for i,n in enumerate(nm):
        lo=kn[i-1]-(2*np.pi if i==0 else 0); hi=kn[(i+1)%6]+(2*np.pi if i==5 else 0); q=0
        for x in(tt,tt-2*np.pi,tt+2*np.pi): q=q+np.where((x>lo)&(x<=kn[i]),sst(lo,kn[i],x),0)+np.where((x>kn[i])&(x<hi),sst(hi,kn[i],x),0)
        W['r'+n]=a*b*k*q*(1-m); W['u'+n]=a*b*k*q*m
    return W
def under(d,z): return sst(12.,9.4,np.abs(d))
def zb2(t):
    """height of the slanting second belt round the body: a straight line from the buckle down to his left hip and up again behind"""
    t=np.asarray(t,float)%(2*np.pi); t=np.where(t>2*np.pi-.9,t-2*np.pi,t); c,s=np.cos(t),np.sin(t); w=crv(110.4-.5*20*s,BZ,BW)+1.; q=np.where(c>0,crv(106.,BZ,BF),crv(106.,BZ,BB))+1.; d=(np.abs(c/q)**2.25+np.abs(s/w)**2.25)**(-1/2.25)*s; return np.where(t<4.4,np.minimum(110.4-.66*d,117.6),117.6)
SH_=Blatt('tamrin-modellblatt-b',908,(285,665,1031)); TX={}
def tex(n):
    """the cloths of the painted sheet, read once"""
    if TX: return TX[n]
    B=SH_; w=(B.lum>.27)&(B.sat>.15)&~B.blue&B.fg; cl=lambda m:tuch.binary_erosion(tuch.binary_closing(np.pad(tuch.binary_opening(m,iterations=1),9),iterations=5)[9:-9,9:-9]&B.fg&~B.blue,iterations=2); y=B.yy
    TX['cf']=Tuch(B,cl(w)&(y>196)&(y<822)&~B.box(236,342,0,784)&~((y>195)&(y<345)&(np.abs(B.xx-289)>78)),fine=.07,box=(110,460,190,820))
    TX['cs']=Tuch(B,cl(w)&(y>556)&(y<822)&~B.box(0,592,0,784)&(B.xx<733+(y-600)*.09),fine=.07,box=(560,770,540,820)); TX['cb']=Tuch(B,cl(w)&(y>285)&(y<822)&~B.box(976,1092,0,786)&~((y<345)&(np.abs(B.xx-1033)>78)),fine=.07,box=(860,1205,280,820))
    hd=cl(w)&(y>112)&(y<222); TX['hb']=Tuch(B,hd&B.box(950,1112,122,218),big=.8,fine=.05,vert=4.,wide=10.,nar=3.2,box=(945,1118,112,222)); TX['hs']=Tuch(B,hd&B.box(640,765,112,212)&((y-B.xx*-.9)>0),big=.6,fine=.05,vert=4.,wide=10.,nar=3.2,box=(600,770,105,222)); TX['hf']=Tuch(B,hd&B.box(210,355,120,180),big=.5,fine=.05,vert=4.,wide=10.,nar=3.2,box=(205,360,115,185))
    sl=cl(w)&(y>262)&(y<378); TX['sf']=Tuch(B,sl&B.box(376,490,262,378),big=.8,fine=.05,vert=1.8,wide=8.,nar=1.8,box=(370,495,255,385)); TX['ss']=Tuch(B,sl&B.box(605,718,324,378),big=.8,fine=.05,vert=1.8,wide=8.,nar=1.8,box=(600,725,290,385)); TX['sb']=Tuch(B,sl&B.box(830,955,285,384),big=.8,fine=.05,vert=1.8,wide=8.,nar=1.8,box=(825,960,275,390))
    TX['pf']=Tuch(B,B.box(242,336,480,741)&B.fg,big=0.,fine=.03,box=(240,338,478,742)); TX['pb']=Tuch(B,B.box(982,1086,480,747)&B.fg,big=0.,fine=.03,box=(980,1088,478,748))
    dk=B.fg&(B.lum<.62)&~((B.lum>.42)&(B.sat>.2)); bt=lambda x0,x1:Tuch(B,tuch.binary_erosion(dk&B.box(x0,x1,822,909),iterations=1),big=.28,fine=.05,vert=1.4,stain=0.,wide=7.,box=(x0-6,x1+6,812,914)); TX['bf']=bt(345,430); TX['bs']=bt(562,712); TX['bb']=bt(890,965)
    h=np.array([tuch.rand(w,755,822,a,b) for a,b in((118,452),(565,760),(868,1194))],object); TX['hem']=h; return TX[n]
def viewmix(t,z,P,names,up=None,side=(.80,1.02)):
    """colour and height of a cloth from the three views. P: smooth shell in m; t: angle round the body"""
    a=np.abs((t+np.pi)%(2*np.pi)-np.pi); wf=sst(side[1],side[0],a); wb=sst(np.pi-side[1],np.pi-side[0],a); ws=1-wf-wb
    if up is not None: k=sst(up[0],up[1],z); h=sst(1.75,1.40,a); wf=lerp(wf,h,k); wb=lerp(wb,1-h,k); ws=ws*(1-k)
    d,f=P[...,1]*100,P[...,0]*100; y=ypx(SH_,z); c=0; b=0; e=0; dk=lerp(1.,.90,sst(112,122,z)) if up else 1.
    for n,w,x in((names[0],wf,SH_.cx[0]+d*dk/tuch.K),(names[1],ws,SH_.cx[1]-(f-X0)/tuch.K),(names[2],wb,SH_.cx[2]-d*dk/tuch.K)):
        yy=y
        if n=='cs': yy=np.where(y<600,600+(600-y)*.88,y); yy=lerp(yy,np.minimum(yy,785),1.)       # where hand and glove hang in front, the cloth below is repeated upwards
        if n in('cf','cb'): yy=np.where(y<342,y,np.where(y<367,684-y,np.where(y<394,788-y,y)))      # no belt in the cloth
        yy=np.where(yy>768,768+(yy-768)*.5,yy)
        r=tex(n)(x,yy); c=c+r[0]*w[...,None]; b=b+r[1]*w; e=e+r[2]*w
    return c,b,e
def folds(t,z):
    """broad folds of the coat, read from the painted sheet"""
    t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float)); P=body(t,z); _,b,_e=viewmix(t,z,P,('cf','cs','cb'),(112,122)); a=np.abs((t+np.pi)%(2*np.pi)-np.pi); return b*lerp(1.,.45,sst(118,128,z))
def paint(p,rel,base,k=1.,g=1.):
    """colour of the sheet on a two-sided or one-sided part; rel (nu,nv,3) relative colour"""
    r=rel.reshape(-1,3); l=r@A(.2126,.7152,.0722); r=r*(np.maximum(l,.30)/np.maximum(l,1e-3))[:,None]; r=np.r_[r,r] if len(p.v)==2*len(r) else r; p.col=np.asarray(base)*r**g*k; return p
def crease(t,z,seed,amp): return arm.crump(t,z*4.2,seed,.75,amp)
RAG=lambda s:(1.1*np.sin(s*.9)+.8*np.sin(s*2.3+1)+.7*np.sin(s*5.1+2)*(np.sin(s*.7)>-.2)+1.5*np.abs(np.sin(s*1.37+.6))**7)
def hemz(t):
    """the torn hem as painted"""
    f,sd,b=tex('hem'); t=(np.asarray(t,float)+np.pi)%(2*np.pi)-np.pi; a=np.abs(t); q=body(t,24.); d,x=q[...,1]*100,q[...,0]*100-X0; zz=lambda L,x0,px:(908-np.interp(px-x0,np.arange(len(L)),L))*tuch.K
    F=zz(f,118,285+d/tuch.K); S=zz(sd,565,665-x/tuch.K); R=zz(b,868,1031-d/tuch.K); wf=sst(1.0,.8,a); wb=sst(np.pi-1.0,np.pi-.8,a); return F*wf+R*wb+S*(1-wf-wb)
def coat():
    t,v=grid(2400,1250,-np.pi,np.pi,wrap=True); z=lerp(166.,hemz(t)-.6,v**.97); P0=body(t,z); rel,big,fine=viewmix(t,z,P0,('cf','cs','cb'),(112,122)); un=under(P0[...,1]*100,z); big=big*lerp(1.,.45,sst(118,128,z)); big=lerp(big,.2*big,un); b2=g_(z-zb2(t),2.3); big=big*(1-.5*b2)-.35*b2*(1-un); fine=fine*.45; big=big*.88; rel=np.clip(rel,.05,9)**.62; hm=sst(34,23,z); big=big+hm*.9*fbm(np.stack([np.cos(t)*3,np.sin(t)*3,z*.10],-1).reshape(-1,3),1.7,3,48).reshape(t.shape)
    P=body(t,z,big+.4*sst(121,126,z)); lu,lv=bdist(P,True); p=sheet(P,.7*c_,fine*(1-.8*un)*c_,wu=True,c=C(0,0,95),bone='hips',name='coat'); n=t.size
    a,b=fuzz(p,1,.8); paint(p,rel,LWOOL); p.col*=(1+.07*a+.10*b)[:,None]; p.col[:n]*=(1-.38*sst(30,21,z.ravel()))[:,None]; p.col[n:]*=.72; p.rough=np.clip(.92+.04*b,.85,1); p.metal[:]=0; p.team[:]=0; p.mat='pad'; p.wfun=WB; add(p); i=np.linspace(0,P.shape[0]-1,300).astype(int)[:-1]; fr(P[i,-1],nrm(P[i,-1]-P[i,-10]),1.8,2,WB,'hips',LWOOL*.6,.09)
def fr(H,D,ln,seed,wf,bone,col,r=.09,name='faden',jit=.3):
    """loose threads"""
    rg=np.random.default_rng(seed); L=[]
    for i in range(len(H)):
        l=rg.uniform(.35 if jit>.1 else .86,1.)*ln*c_; d=nrm(D[i]+rg.normal(size=3)*jit); b=rg.normal(size=3)*jit*.6; L.append(tube(np.array([H[i]-d*.4*c_,H[i]+d*l*.5+b*l*.3,H[i]+d*l+b*l]),lambda t:(r*1.2-.8*r*t)*c_,14,5,bone=bone,name=name))
    q=merge(L); q.col[:]=np.asarray(col)*(1+.4*noise(q.v,90,seed))[:,None]; q.rough[:]=.92; q.metal[:]=0; q.team[:]=0; q.mat='pad'; q.wfun=wf; q.name=name; add(q); return q
def inner():
    t,v=grid(260,160,-np.pi,np.pi,wrap=True); p=sheet(body(t,lerp(118,34,v),-4.6),.5*c_,wu=True,c=C(0,0,80),bone='hips',name='inner'); cloth(p,hexc('#1a1512'),9,0.); p.mat='black'; p.wfun=WB; add(p)
PZ0=162.
def panel():
    """one blue cloth panel in front with the golden wing, one behind; braided border and long fringe, both from the sheet"""
    for back in(0,1):
        n='pb' if back else 'pf'; bx=(982,1086) if back else (242,336); yb=747 if back else 741; bot=(908-yb)*tuch.K; wt,wh=(10.9,12.2) if back else (9.9,10.9); u,v=grid(620,1700,-1,1); z=lerp(158. if back else PZ0,bot,v); wd=crv(z,[36,90,125,162],[wh,wt+.3,wt-.2,wt-.5]); d=u*wd; t=tof(d,z,1.2,back); fc=folds(t,z); fo=.10*fc+(.28*np.sin(u*7.5+1.2*np.sin(z*.05)+back)+.12*np.sin(u*17+z*.03)+.25)*sst(112,86,z)*sst(1.02,.72,np.abs(u)); base=.2*fc+1.15+.4*sst(121,126,z)
        P=body(t,z,base+fo); lu,lv=bdist(P); s_=(z-bot)/tuch.K; y=yb-1.5-s_; y0=488.; per=2*(690-y0); m=(690-y)%per; y=np.where(y<690,690-np.minimum(m,per-m),y); x=(bx[0]+bx[1])/2+u*(bx[1]-bx[0]-3)/2; rel,_,fine=tex(n)(x,y); raw=rel*tex.__globals__['TX'][n].med; bl=sst(1.02,1.30,raw[...,2]/np.maximum(raw[...,0],1e-3)); e=np.minimum(np.minimum(lu,lu[-1:]-lu)/c_,(lv[:,-1:]-lv)/c_); inb=sst(1.6,2.0,e); bl=np.maximum(bl*sst(1.1,1.7,e),inb); L=raw@A(.2126,.7152,.0722); L=np.clip(L/np.median(L[bl>.9]),.3,3.5)
        p=sheet(P,.45*c_,(fine*1.5+.10*(1-bl)*sst(.0,.2,e))*c_,c=C(0,0,100),bone='skirtB' if back else 'skirtF',name='panel'); d2=lambda a:np.r_[a.ravel(),a.ravel()]; a,b=fuzz(p,60+back,.7); w=np.sin(p.v[:,2]*1500)*np.sin(p.v[:,1]*1500); k=d2(bl); bo=BORD*np.clip(raw/np.median(raw[bl<.1],0),.25,2.6).reshape(-1,3).clip(0,3)*1.0; bo=np.r_[bo,bo]; p.col=lerp(bo,BLUE*(d2(L)**.9*(1+.06*a+.10*b+.05*w))[:,None],k[:,None]); p.col*=(1+.12*np.tanh(d2(fo)/.4))[:,None]; p.team=k.copy(); p.rough=.88+.04*b; p.metal[:]=0
        # the woven gold border: warm metal thread that catches the light on its raised ribs, dull in the grooves
        go=(1-k)*sst(.35,1.1,np.r_[(L*0+raw@A(.2126,.7152,.0722)/np.median((raw@A(.2126,.7152,.0722))[bl<.1])).ravel(),(L*0).ravel()]); p.col=lerp(p.col,GOLD*np.clip(d2(raw@A(.2126,.7152,.0722)/np.median((raw@A(.2126,.7152,.0722))[bl<.1])),.35,1.7)[:,None]*.60,(.62*go)[:,None]); p.metal=.55*go; p.rough=lerp(p.rough,.44,go); mu=sst(74,38,p.v[:,2]*100)*(.35+.65*sst(-.3,.9,fbm(p.v,16,4,71+back))); p.col=lerp(p.col,p.col*A(.62,.55,.46),(.55*mu)[:,None]); p.mat='cloth'; p.wfun=wf=WB; add(p)
        s='skirtB' if back else 'skirtF'
        for j,l in((190,6.6),(170,6.2)): i=np.linspace(0,P.shape[0]-1,j).astype(int); fr(P[i,-2]-0*P[i,-2],nrm(P[i,-2]-P[i,-14]),l,63+back+j,wf,s,GOLD*.5,.17,'fransen',.05)
        if not back: emblem(P,u*wd,z,wf)
def wingpaint():
    """the golden wing of the picture: outline, height and colour in sheet pixels (3x crop)"""
    from PIL import Image; from scipy.ndimage import gaussian_filter,label
    a=np.asarray(Image.open('/root/w/bl/tamrin-modellblatt-b.png').convert('RGB').crop((258,206,322,314)).resize((512,864),3)).astype(float)/255; w=np.clip((a[...,0]-a[...,2]*1.02-.02)/.10,0,1); w=gaussian_filter(w,1.6); lb,n=label(w>.5); m=lb==np.argmax(np.r_[0,np.bincount(lb.ravel())[1:]]); from scipy.ndimage import binary_fill_holes,distance_transform_edt as edt
    m=binary_fill_holes(m); dd=edt(m); l=gaussian_filter(a@A(.3,.6,.1),1.5); l=l/np.median(l[m]); return m,dd,l,a
def emblem(P,d,z,wf):
    from scipy.ndimage import map_coordinates as mc
    m,dd,l,a=wingpaint(); H,W=m.shape; s=8/tuch.K   # picture pixels per cm (8x crop)
    u,v=grid(900,1500); dx=lerp(-6.6,7.4,u); zz=lerp((908-206)*tuch.K,(908-314)*tuch.K,v); px=(dx+(288-258)*tuch.K)*s; py=((908-206)*tuch.K-zz)*s; g=lambda I:mc(I.astype(float),[py,px],order=1,mode='constant'); M=g(m); D=g(dd)/s; L=g(np.where(m,l,1.))
    t=tof(dx,zz,1.2); Q=body(t,zz,.2*folds(t,zz)+1.15+.4+.32)
    # the panel's own folds under the wing are flat there, so the wing lies on it like thick embroidery
    h=.30*sst(0,.18,D)*(M>.5)+.22*np.clip(L-.8,-.5,.5)*sst(0,.12,D); p=Part((Q+nrm((Q-C(0,0,0)*A(1,1,0)-A(0,0,1)*Q[...,2:])*A(1,1,0))*((h-.15)*c_)[...,None]).reshape(-1,3),grid_f(*u.shape,False,False),GOLD,.55,.25,bone='chest',name='emblem').orient()
    keep=(M>.5).ravel(); p.f=p.f[keep[p.f].all(1)]; us=np.unique(p.f); mp=np.zeros(len(p.v),int); mp[us]=np.arange(len(us)); q=Part(p.v[us],mp[p.f],GOLD,.62,.30,bone='chest',name='emblem')
    n=q.normals(); q.f=q.f if n[:,0].mean()>0 else q.f[:,::-1]; q.col=GOLD*.78*(np.clip(L.ravel()[us],.35,1.7)**1.15)[:,None]*(1+.12*noise(q.v*A(1,1,.3),900,3))[:,None]; q.mat='gold'; q.wfun=wf; add(q)
# ---------------------------------------------------------------- belts
def buckle(c,x,y,n,w,h,r,seed,wf=None,bone='hips'):
    q=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float); q=np.array([lerp(q[j],q[(j+1)%4],k/8) for j in range(4) for k in range(8)]); q=q*(1-.10*(np.abs(q).min(1)**4)[:,None]); L=c+(x*(q[:,:1]*w/2)+y*(q[:,1:]*h/2)+n*.3)*c_; a=tube(np.r_[L,L[:1]],r*c_,190,14,bone=bone,name='buckle'); b=tube(c+(x*np.linspace(-w/2,w*.45,6)[:,None]+n*.62)*c_,r*.6*c_,40,10,bone=bone,name='buckle')
    for i,p in enumerate((a,b)):
        metal(p,seed+i,hexc('#5f544a'),1.,.5,.4,.45)
        if wf: p.wfun=wf
        add(p)
RIV=lambda p,s:metal(p,s,hexc('#5d4734'),1.,.6,.3,.55)
def belt():
    BL=lambda P:{'hips':.75+0*P[:,2],'spine':.25+0*P[:,2]}; zc=lambda t:116.-1.2*np.cos(t)*0+.5*np.sin(t+.5); t,v=grid(1300,110,-np.pi,np.pi,wrap=True); w=2.9; z=zc(t)+(v-.5)*2*w; P=body(t,zc(t),2.5+.25*np.sin(t*5)); P[...,2]=z*c_; e=np.minimum(v,1-v)*2*w; st_=np.sin(t*230)*g_(e-.75,.12); p=sheet(P,.6*c_,(.10*sst(.55,.35,e)-.08*g_(e-.75,.1)+.03*st_)*c_,wu=True,c=C(0,0,116),bone='hips',name='belt'); lea(p,20,BELT,1.); p.wfun=BL; add(p)
    c=body(A(.0),A(116.),3.)[0]; buckle(c,A(0,1,0),A(0,0,1),A(1,0,0),7.4,7.0,.42,21,BL)
    for a in(.30,.95,2.2,-2.2,-.95):
        u,vv=grid(50,150,-1,1); zz=zc(a)+(vv-.5)*7.; Q=body(a+u*.034,zc(a)+0*zz,3.0+.25*np.sin(vv*np.pi)); Q[...,2]=zz*c_; q=sheet(Q,.45*c_,.05*sst(.6,.9,np.abs(u))*c_,c=C(0,0,116),bone='hips',name='strap'); lea(q,23,BELT,1.1); q.wfun=BL; add(q)
    T=A(.18,.45,.55,.65,-.35,-.5,-.65,-.8); Q=body(T,zc(T),3.0); Q[:,2]=zc(T)*c_; q=studs(Q,nrm((Q-C(0,0,116))*A(1,1,0)),1.5,'hips',22,RIV); q.wfun=BL; add(q)
    # second belt: from the buckle slantwise over his left hip and round the back up again
    s,v=grid(1300,90,0,1,-1,1); T0,T1=-.62,3.79; t=lerp(T0,T1,s); zz=zb2(t); w2=2.0; o2=lambda t,z:1.40+.45*folds(t,z)*(1-under(body(t,z)[...,1]*100,z))+1.25*under(body(t,z)[...,1]*100,z)+0*z; oo=o2(t,zz); oo=.5*(oo+np.maximum.accumulate(oo,0)*0+oo); tl=lerp(1.,.55,sst(0,.05,s)*0); sl=np.gradient(zz,axis=0)/np.gradient(t,axis=0)/22.; cs=1/np.sqrt(1+sl**2); P=body(t-v*w2*sl*cs/22.,zz+v*w2*cs,oo); e=(1-np.abs(v))*w2; q=sheet(P,.5*c_,(.09*sst(.5,.3,e)-.07*g_(e-.62,.09))*c_,c=C(0,0,100),bone='hips',name='belt'); lea(q,24,BELT,1.15); WS=WB; q.wfun=WS; add(q)
    T=np.linspace(.35,2.6,15); Z=zb2(T); Q=body(T,Z,o2(T,Z)+.45); q=studs(Q,nrm((Q-C(0,0,100))*A(1,1,0)),1.0,'hips',25,RIV); q.wfun=WS; add(q)
# ---------------------------------------------------------------- hood, collar plate, clasp
def hood():
    """thick wool hood lying on the shoulders: rolled opening in a V at the throat, behind it a pointed pouch with a seam down its middle"""
    t,v=grid(1600,1000,-np.pi,np.pi,wrap=True); c,s=np.cos(t),np.sin(t); a=np.abs(t); bk=sst(1.35,2.5,a); fr_=sst(1.2,.0,a); as_=np.abs(s)
    kx=[0,.10,.20,.32,.44,.60,.80,1.]; R=crv(v,kx,[8.0,8.1,8.7,10.2,11.9,13.4,14.8,15.8]); Z=crv(v,kx,[160,165.2,170.2,171.6,169.8,166.6,163.2,161.2])
    end=154.6+14.5*np.clip(as_/.86,0,1.15)**1.1; Rb=crv(v,kx,[9.0,9.5,10.8,13.3,16.8,20.2,21.8,21.0])*(1-.10*as_); top=175.4-1.5*as_**2; Zb=np.where(v<.32,lerp(160.,top,np.clip(crv(v,[0,.10,.20,.27,.32],[0,.42,.86,.985,1.]),0,1)),lerp(top,end,crv(v,[.32,.44,.60,.80,1.],[0,.09,.36,.72,1.])))
    V=(8.4*np.clip(1-a/1.35,0,1)**1.05)*(1-.62*sst(.45,1,v)); r=lerp(R,Rb,bk); z=lerp(Z,Zb,bk)-V-1.0*sst(.7,1,v)*fr_; r=r*(1-.10*fr_)+.8*fr_*sst(.4,.0,v); P=C(-.6+r*.93*c,r*lerp(1.02,.93,sst(1.35,2.1,a))*s,z)
    rel,big,fine=viewmix(t,z*0+100,P,('hf','hs','hb'),None,(.75,1.0)); d,f=P[...,1]*100,P[...,0]*100; y=ypx(SH_,z); wf=sst(1.2,.9,a); wb=sst(1.95,2.3,a); ws=1-wf-wb; L=[tex('hf')(SH_.cx[0]+d/tuch.K,y),tex('hs')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('hb')(SH_.cx[2]-d/tuch.K,y)]; rel=sum(q[0]*w[...,None] for q,w in zip(L,(wf,ws,wb))); big,fine=[sum(q[i]*w for q,w in zip(L,(wf,ws,wb))) for i in(1,2)]
    sd_=ws*sst(.38,.52,v); rel=lerp(rel,np.ones(3),sd_[...,None]); big=big*(1-sd_); fine=fine*(1-sd_)
    vis=sst(.14,.30,v); ro=.7*np.sin(2*np.pi*(v*3.2+.22*np.sin(2*t+.5)))*sst(.30,.45,v)*fr_; seam=np.exp(-((np.pi-a)*r/.35)**2)*sst(.24,.34,v); h=big*vis*sst(1.,.93,v)+ro-.45*seam; q=nrm((P-C(-.6,0,164))*A(1,1,.6)); P=P+q*(h*c_)[...,None]
    p=sheet(P,1.0*c_,fine*vis*c_,wu=True,c=C(-.6,0,160),bone='chest',name='hood'); a_,b_=fuzz(p,3,.8); rel=lerp(np.ones(3),rel,vis[...,None]); mo_=fbm(P.reshape(-1,3),60,4,17).reshape(v.shape); rel=rel*(1+.22*mo_*sst(.1,.3,v))[...,None]; paint(p,rel,LWOOL*.60); p.col*=(1+.07*a_+.10*b_)[:,None]; dk=np.r_[(.55*sst(.16,.02,v)+.35*seam).ravel(),0*v.ravel()+.5]; p.col*=(1-dk)[:,None]; p.rough=np.clip(.92+.04*b_,.85,1); p.metal[:]=0; p.team[:]=0; p.mat='pad'; add(p)
def clasp_wing(X,Y):
    from scipy.ndimage import map_coordinates as mc
    m,dd,l,a=wingpaint(); ys,xs=np.nonzero(m); s=(ys.max()-ys.min())/3.6; px=(xs.max()+xs.min())/2+X*s; py=(ys.max()+ys.min())/2-Y*s; g=lambda I:mc(I.astype(float),[py,px],order=1,mode='constant'); return sst(0,.25,g(dd)/s)*(.75+.8*np.clip(g(np.where(m,l,1.))-.8,-.4,.4))
def collar():
    u,v=grid(900,320,-1,1); d=u*11.6; low=lerp(160.2,161.6,np.abs(u))-3.2*np.clip(1-np.abs(u)*1.05,0,1); z=lerp(165.2+.6*np.abs(u)**2,low,v); zz_=lerp(np.minimum(z,161.),z,.65); t=tof(d,np.minimum(z,161),2.4); keel=.7*np.exp(-np.abs(d)/.8); P=body(t,zz_,lerp(2.7,1.5,v)+keel); P[...,2]=z*c_; lu,lv=bdist(P); e=np.minimum(lv,lv[:,-1:]-lv)/c_
    from footbase import engrave
    m=np.maximum(engrave((np.abs(d)-3.8)*10,(z-161.5)*10,2.2)*sst(5.4,3.6,np.abs(d)),engrave((np.abs(d)-12)*10,(z-162.5)*10,2.0)*sst(10.,11.,np.abs(d)))*sst(.9,1.2,e); p=sheet(P,.55*c_,(.12*sst(.75,.5,e)-.10*g_(e-.95,.12)-.03*m)*c_,c=C(0,0,150),bone='chest',name='collar'); metal(p,70,STEEL*A(.8,.83,.87),.42,.75,.9,.50); M=.35*np.r_[m.ravel(),0*m.ravel()]; p.col=lerp(p.col,GOLD*.55,(.8*M)[:,None]); add(p)
    # clasp on his left side: a plain round button with one wing
    o=body(tof(A(11.2),A(161.),4.),A(161.),6.0)[0]+A(0,0,1.6)*c_; n=nrm(A(.86,.42,.22)); x=nrm(np.cross(A(0,0,1),n)); y=np.cross(n,x); r,a=grid(170,260,0,1,-np.pi,np.pi); R=2.85; q=r*R; X_=q*np.cos(a); Y_=q*np.sin(a); w=clasp_wing(X_,Y_); h=.55*np.sqrt(np.clip(1-(r*.75)**2,0,1))+.25*g_(q-2.5,.18)+.22*np.clip(w,0,1)-.10*g_(q-2.1,.1)-.9*sst(.95,1.,r); p=Part((o+(x*X_[...,None]+y*Y_[...,None]+n*h[...,None])*c_).reshape(-1,3),grid_f(*r.shape,False,False),GOLD,.5,.6,bone='chest',name='clasp').orient(); nn=p.normals(); p.f=p.f if (nn@n).mean()>0 else p.f[:,::-1]; metal(p,75,hexc('#8f6c49')*.6,1.,.6,.4,.42); W_=np.clip(w,0,1).ravel(); p.col*=(.55+.6*W_)[:,None]; add(p)
# ---------------------------------------------------------------- feather mantle
MZ=lambda s,v:0
def mant(a,v,o=0.):
    """shoulder surface over chest and upper arm. a: 0 front edge .. 1 middle of the back; v: 0 at the collar .. 1 lower edge. The front edge runs outwards going down, as in the picture"""
    ph=lerp(lerp(.50,.84,np.clip(v,0,1.2)),np.pi-.02,a); c,s=np.cos(ph),np.sin(ph); kx=[0,.18,.4,.65,1,1.2]
    w=crv(v,kx,[13.0,20.4,27.1,33.5,38.7,41.0]); f=crv(v,kx,[11.5,14.0,16.0,17.3,18.2,18.7]); b=crv(v,kx,[12.8,15.6,17.3,18.1,18.6,19.0]); q=np.where(c>0,f,b); r=(np.abs(c/q)**2.1+np.abs(s/w)**2.1)**(-1/2.1)
    zs=crv(v,kx,[165.,163.8,158.8,148.2,129.,118.]); zf=crv(v,kx,[166.,166.,162.,154.2,139.8,133.]); z=lerp(zf,zs,np.abs(s)**2.2); return C(r*c-2.2*np.abs(s)**2,r*s,z)
MC=C(-3,14,146)
def blade(R,T,N,W,bulge,seed,k,row,prof=(.62,.84,1.,.88,.62,.38,.17,.02)):
    """steel feather: long blade, mid rib, bevelled pale rim, a few nicks"""
    ax=nrm(T-R); N=nrm(N-ax*(N@ax)); S=np.cross(ax,N); L=np.linalg.norm(T-R)/c_; rg=np.random.default_rng(seed); u,v=grid(84,300,-1,1); w=W/2*crv(v,[0,.15,.45,.74,.88,.955,.99,1],list(prof)); nk=rg.uniform(.35,.85); w=w*(1-.13*g_(v-nk,.012)*(u*rg.choice([1,-1])>.3)); bd=rg.uniform(-.5,.5)
    q=R+ax*(L*v)[...,None]*c_+S*(u*w+bd*np.sin(v*np.pi))[...,None]*c_+N*(bulge*np.sin(np.pi*np.clip(v,0,1)**.8)-.26*w*np.abs(u)**1.7)[...,None]*c_; e=np.minimum((1-np.abs(u))*w,(1-v)*L*.5); barb=np.sin((v*L-np.abs(u)*w*1.5)*5.+2*np.sin(v*9+seed))*sst(.10,.25,np.abs(u)); d=.26*np.exp(-np.abs(u*w)/.16)*sst(1,.80,v)+.012*barb-.09*sst(.42,.18,e)+.06*g_(e-.5,.1); p=sheet(q,.42*c_,d*c_,c=q.mean((0,1))-N*.2,bone='armL',name='feather')
    metal(p,seed,STEEL*A(.80,.81,.83),k,.25,.8,.42); z=np.r_[(1.+.95*sst(.42,.12,e)*sst(.3,.6,v)+.45*np.exp(-np.abs(u*w-.03)/.12)*sst(.15,.4,v)*sst(.93,.8,v)-.06*barb-.66*sst(.82,.38,v)).ravel(),0*u.ravel()+.45].clip(.2); p.col=p.col*z[:,None]; p.shade=z; p.row=row; return p
def fw(c,pd,ar):
    """the arm carries the outer feathers, the chest those in front and behind"""
    def f(P): s=sst(12,30,np.abs(P[:,1])*100); return {'chest':1-(pd+ar)*(.35+.65*s),'padL':pd*(.35+.65*s)+ar*.65*(1-s)*0,'armL':ar*(.35+.65*s)}
    return f
PW=((.42,.08),(.50,.16),(.50,.28),(.46,.40),(.42,.48))
def feathers():
    rows=[(.03,.27,13,5.2),(.14,.43,15,5.5),(.29,.60,17,5.8),(.45,.77,18,6.),(.61,.94,18,6.2)]; L=[]
    for k,(v0,v1,n,W) in enumerate(rows):
        for i in range(n):
            rg=np.random.default_rng(900+40*k+i); a=(i+.5*(k%2)+.12)/(n-.30); a=np.clip(a,0,1.0); sw=.10*np.exp(-(a/.5)**2)
            fl=1-.12*np.exp(-(a/.10)**2); ve=v0+(v1-v0)*fl+rg.uniform(-.03,.03); av=lambda x,y:mant(A(x),A(y))[0]; R=av(a,v0-.03); T=av(min(a+sw+rg.uniform(-.010,.010),1.02),ve); m=(R+T)/2; e=1e-3; am=a+sw/2; vm=(v0+ve)/2; N=np.cross(av(am+e,vm)-av(am-e,vm),av(am,vm+e)-av(am,vm-e)); N=nrm(N); N=N if N@(m-MC)>0 else -N; Wd=W*rg.uniform(.92,1.08); T=T+N*(.8+.30*(4-k)+.45*(i%2)+rg.uniform(-.2,.2))*c_; R=R+N*(-.5+.24*(4-k))*c_
            q=blade(R,T,N,Wd,.7,900+40*k+i,1.05-.06*k+.10*rg.uniform(-1,1),k); q.metal*=.7; q.rough=np.clip(q.rough+.10,.3,.9); q.wfun=fw(0,*PW[k]); L.append(q)
    both(*L)
    # dark padding below the feathers, always hidden
    a,v=grid(500,260); Q=mant(lerp(.03,1.,a),lerp(.0,.68,v)); N=gnormals(Q); N=N*np.sign((N*(Q-MC)).sum(-1,keepdims=True)); p=sheet(Q-N*1.5*c_,.4*c_,c=MC,bone='chest',name='padfloor'); lea(p,80,hexc('#221c18'),1.); p.wfun=lambda P:(lambda k:{'chest':.55-.35*k,'padL':.40+.02*k,'armL':.05+.33*k})(sst(165,135,P[:,2]*100)*sst(10,28,np.abs(P[:,1])*100)); both(p)
# ---------------------------------------------------------------- arms
def arms():
    axu,axl=nrm(EL-SH),nrm(WR-EL); Cc=[SH-axu*.055+A(0,-.05,.012),SH+axu*.02,SH+axu*.13,lerp(SH,EL,.78),EL,EL+axl*.045,EL+axl*.075]
    fo=lambda t,a:arm.crump(a,t*230,51,1.25,.55,.6)*sst(.0,.25,t)*c_
    q=tube(Cc,lambda t:np.interp(t,[0,.12,.35,.6,.78,.90,.96,1],[4.7,5.2,5.6,6.2,7.7,8.7,7.9,6.3])*c_,900,320,up=(1,0,0),bone='armL',name='sleeve',disp=fo)
    P=q.v-A(0,0,0); d,f,z=P[:,1]*100,P[:,0]*100,P[:,2]*100; y=ypx(SH_,z); n=q.normals(); wf=np.clip(n[:,0],0,1)**2; wb=np.clip(-n[:,0],0,1)**2; ws=np.clip(n[:,1],0,1)**2+.02; w=np.stack([wf,ws,wb]); w/=w.sum(0); L=[tex('sf')(SH_.cx[0]+d/tuch.K,y),tex('ss')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('sb')(SH_.cx[2]-d/tuch.K,y)]; rel=sum(q_[0]*w_[:,None] for q_,w_ in zip(L,w)); h=sum((q_[1]+q_[2])*w_ for q_,w_ in zip(L,w))
    WA=lambda P:(lambda t:{'armL':1-t,'foreL':t})(sst(-.05,.06,(P-EL)@nrm(WR-SH))); q.v=q.v+n*(h*c_)[:,None]; a_,b_=fuzz(q,30,.8); q.col=LWOOL*.70*np.clip(rel,.05,9)**.8*(1+.07*a_+.10*b_)[:,None]; q.rough=np.clip(.92+.04*b_,.85,1); q.metal[:]=0; q.team[:]=0; q.mat='pad'; q.wfun=WA; both(q)
    B='foreL'; f=nrm(A(1,0,0)-axl*axl[0]); sd=np.cross(axl,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(WR-EL)*100; q3=lambda a,s,r:EL+axl*(np.asarray(s)*c_)[...,None]+(f*(np.cos(a)*r*1.06)[...,None]+sd*(np.sin(a)*r)[...,None])*c_; rd=lambda s:crv(s,[2,5,12,L-5,L-1,L+3],[7.0,6.8,6.2,4.6,4.2,4.4]); cc=lerp(EL,WR,.55)
    a,s=grid(620,620,-np.pi,np.pi,3.5,L+2.5,wrap=True); wr=arm.crump(a,s*7,52,1.4,.45); e=np.minimum(s-3.5,99); p=sheet(q3(a,s,rd(s)+wr),.5*c_,(.14*sst(.8,.5,e)-.12*g_(e-1.05,.12))*c_,wu=True,c=cc,bone=B,name='vambrace'); both(tooled(lea(p,53,GLOVE,1.,.9),153,85.,.5))
    for k_,(s0,bw,bk_) in enumerate(((9.6,1.05,1),(14.2,1.05,1),(L-3.2,.8,0))):     # two buckled straps and the seam roll at the wrist
        a,v=grid(620,60,-np.pi,np.pi,0,1,wrap=True); vv=(v-.5)*2*bw; e=(1-np.abs(2*v-1))*bw; P=q3(a,s0+vv,rd(s0+vv)+.85-.25*(2*v-1)**2); q=sheet(P,.35*c_,(.09*sst(.45,.25,e)-.06*g_(e-.45,.08)+.05*np.sin(a*3+k_))*c_,wu=True,c=cc,bone=B,name='strap'); lea(q,54+k_,GLOVE,1.35,1.); both(q)
        if bk_:
            n0=len(parts)
            a0=.45+.45*k_; o=q3(A(a0),A(s0),rd(A(s0))+.72)[0]; n=nrm(f*np.cos(a0)+sd*np.sin(a0)); buckle(o,np.cross(n,axl),axl,n,3.0,3.3,.24,56+k_,None,B); nb=parts[n0:]; parts.extend([x.mirror() for x in nb])
    for s_,b in((1,'handL'),(-1,'handR')):
        m=A(1,s_,1); p=fist(FI*m,SWA if s_<0 else (.85,-.45,.1),(WR-FI)*m,(0,s_,0),b,130+s_,1.06); lea(p,60,GLOVE,1.,.9); add(p); w0,f0=WR*m,FI*m; ax=nrm(w0-EL*m); t,v=grid(200,140,-np.pi,np.pi,wrap=True); a0=w0-ax*.035; mid=w0+(f0-w0)*.30; K_=v[...,None]; X=(1-K_)**2*a0+2*K_*(1-K_)*w0+K_**2*mid; e1=nrm(np.cross(ax,A(0,0,1))+A(1e-6,0,0)); e2=np.cross(ax,e1); r=crv(v,[0,.5,1],[.040,.035,.031]); q=sheet(X+(e1*np.cos(t)[...,None]*.92+e2*np.sin(t)[...,None])*r[...,None],.003,.0011*np.sin(v*19+1.3*np.sin(t*2)),wu=True,c=w0,bone=b,name='wrist'); lea(q,61,GLOVE,1.,.9); q.wfun=(lambda s,w0,ax:lambda P:(lambda h:{'hand'+s:h,'fore'+s:1-h})(sst(-.03,.02,(P-w0)@ax)))(b[-1],w0,ax); add(q)
# ---------------------------------------------------------------- legs: trousers and boots on the Footman's joints
def legs():
    P=arm.make(ek.Q,('leg','seat'),True,False); P=[p for p in P if p.bone[-1] in 'LR' and p.bone[:4] in('thig','shin','foot') and p.name not in('hand','wrist','strap','seat','buckle')]
    for p in P:
        sg=1 if p.bone[-1]=='L' else -1; z=p.v[:,2]
        if p.name in('boot','sole'):
            p.v=p.v.copy(); z0=z*100; p.v[:,1]-=sg*.058*sst(.62,.30,z); p.v[:,0]+=.022*sst(.62,.30,z); n=np.nan_to_num(p.normals()); d=p.v[:,1]*100*sg; f=p.v[:,0]*100; y=ypx(SH_,z0); m=n*A(1,sg,1); w=np.stack([np.clip(m[:,0],0,1)**2,np.abs(m[:,1])**2+.03,np.clip(-m[:,0],0,1)**2+.3*np.clip(m[:,2],0,1)*0]); w/=w.sum(0); L=[tex('bf')(SH_.cx[0]+d/tuch.K+3,y),tex('bs')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('bb')(SH_.cx[2]-d/tuch.K,y)]
            rel=sum(a[0]*b[:,None] for a,b in zip(L,w)); h=sum((a[1]+a[2])*b for a,b in zip(L,w)); lea(p,90,hexc('#372b24'),1. if p.name!='sole' else .75,.4); k=sst(26,22,z0); p.v=p.v+n*(h*k*c_*(p.name=='boot'))[:,None]; p.col=p.col*lerp(np.ones(3),rel**.85,k[:,None]); p.rough+=.10*sst(.12,.02,z)
        elif p.name=='trouser': p.v=p.v.copy(); q=sst(.62,.30,z); p.v[:,1]-=sg*.058*q; p.v[:,0]+=.022*q; lea(p,92,hexc('#2b2420'),1.,.1); p.rough[:]=.85; p.f=p.f[(p.v[p.f][:,:,2]<.56).all(1)]
    add(*P)
# ---------------------------------------------------------------- hammer: s along the shaft from the foot, x across (length of the barrel), y the third way
HL=147.; GRIP=52.
def hammer(at=None,ax=SWA,side=None):
    at=FI*A(1,-1,1) if at is None else at; ax=nrm(ax); x=A(-.711,-.554,-.434) if side is None else A(*side); x=nrm(x-ax*(x@ax)); y=np.cross(ax,x); W=lambda s,p,q:at+(ax*(np.asarray(s,float)-GRIP)[...,None]+x*np.asarray(p,float)[...,None]+y*np.asarray(q,float)[...,None])*c_; B='itemR'; out=[]; ad=lambda p:(out.append(p),p)[1]
    def lathe(s0,s1,r,seed,mat,name,n=600,m=120,dsp=None):
        a,s=grid(m,n,-np.pi,np.pi,s0,s1,wrap=True); R=r(s)+(0 if dsp is None else dsp(a,s)); R=R*np.minimum(sst(-.01,.5,s-s0),sst(-.01,.5,s1-s))**.5; R=np.maximum(R,.02); P=W(s,R*np.cos(a),R*np.sin(a)); p=Part(P.reshape(-1,3),grid_f(*a.shape,True,False),(.5,)*3,.6,bone=B,name=name).orient(); return ad(mat(p,seed))
    def wood(p,seed):
        q=np.stack([(p.v-at)@ax*5,(p.v-at)@x*160,(p.v-at)@y*160],-1); g=noise(q,1.,seed)*.6+.4*noise(q*2.3,1.,seed+1); cr=sst(.62,.9,noise(np.stack([(p.v-at)@ax*9,(p.v-at)@x*260,(p.v-at)@y*260],-1),1.,seed+2)); p.v=p.v-p.normals()*(.0009*cr+.0004*g)[:,None]; p.col=WOODC*(1+.38*g+.2*fbm(p.v,20,4,seed))[:,None].clip(.3)*(1-.6*cr)[:,None]; p.rough=np.clip(.55+.12*g,.4,.8); p.metal[:]=0; p.mat='wood'; return tooled(p,170,80.,.9,'#8a6544')
    fe=lambda p,seed:metal(p,seed,OLDIRON,.85,.8,1.2,.45)
    HR,HS=1.02,.78; H0=HL-17.6*HR; ro=1.16
    lathe(6,H0+1,lambda s:crv(s,[0,30,70,122],[1.75*ro,1.80*ro,1.75*ro,1.70*ro]),1,wood,'shaft',900,140,lambda a,s:.10*np.sin(2*a+s*.05)+.08*np.sin(s*.31+a))
    lathe(0,8,lambda s:crv(s,[0,1.2,2.,7,7.4,8],[1.5,2.2,2.25,2.2,2.45,2.3]),2,fe,'cap',160); lathe(H0-13,H0+1.5,lambda s:crv(s,[H0-13,H0-12,H0-11,H0-5,H0-4,H0-2,H0+1.5],[2.2,2.55,2.1,2.15,2.7,2.5,3.5]),3,fe,'cap',260); lathe(34,37,lambda s:0*s+2.35,4,fe,'cap',60); lathe(68,71,lambda s:0*s+2.3,5,fe,'cap',60)
    # head: a barrel lying across the shaft, waisted, two raised bands on each side, blunt ends
    hb=21.*HS; prof=lambda l:HR*crv(np.abs(l)/HS,[0,9.5,13,14.4,14.5,17.8,18.,20.2,20.8,21.],[7.3,7.75,8.15,8.3,7.9,8.1,8.9,9.0,8.7,8.2]); l,a=grid(1100,520,-hb,hb,-np.pi,np.pi); sg=lambda t,e:np.sign(t)*np.abs(t)**e; S0=H0+8.2*HR
    de=.35*noise(np.stack([l*.16,np.cos(a)*1.3,np.sin(a)*1.3],-1).reshape(-1,3),1.,8).reshape(l.shape); r=prof(l)+de*.5; P=W(S0+r*sg(np.cos(a),.92),l,r*sg(np.sin(a),.92)); p=Part(P.reshape(-1,3),grid_f(*l.shape,False,False),OLDIRON,.5,1.,bone=B,name='hammer').orient(); fe(p,10); tooled(p,160,85.,.8,'#8a7460'); ad(p)
    for s_ in(1,-1):
        r_,a=grid(260,420,0,1,-np.pi,np.pi); R=8.25*HR*r_; b=.9*np.sqrt(np.clip(1-(r_*.55)**2,0,1))-.75-.55*sst(.93,1,r_)+.25*fbm(np.stack([R*np.cos(a)*.02,R*np.sin(a)*.02,0*a+s_],-1).reshape(-1,3),14,4,12).reshape(a.shape)*sst(1,.85,r_); P=W(S0+R*sg(np.cos(a),.92),s_*(hb+b),R*sg(np.sin(a),.92)); p=Part(P.reshape(-1,3),grid_f(*a.shape,False,False),OLDIRON,.5,1.,bone=B,name='hammer').orient(); n=p.normals(); p.f=p.f if (n@x).mean()*s_>0 else p.f[:,::-1]; fe(p,11+s_); p.col*=1.12; ad(p)
    return out
# ---------------------------------------------------------------- head
def head():
    import kopfk; add(*kopfk.tam())
def make(q=1.,only=None,weapon=True):
    ek.Q=q; parts.clear(); F_=dict(coat=coat,inner=inner,panel=panel,belt=belt,hood=hood,collar=collar,feathers=feathers,arms=arms,legs=legs,head=head)
    for k,f in F_.items():
        if only is None or k in only: f()
    P=list(parts); P+=hammer() if weapon and (only is None or 'hammer' in only) else []
    for p in P:
        if not hasattr(p,'mat'): p.mat='steel'
    return P
def weapon_info():
    ax=nrm(A(*SWA)); return dict(joint='itemR',kind='two-handed hammer',grip=(FI*A(1,-1,1)).round(4).tolist(),towards_head=ax.round(4).tolist(),striking_axis=[-.711,-.554,-.434],grip_above_foot=GRIP*.01,length=HL*.01,head_centre_from_grip=round((HL-9.4*1.02-GRIP)*.01,3),head_length=.33,head_radius=.092,shaft_radius=.0208,shaft_free_from_foot=[.08,(HL-28)*.01])
