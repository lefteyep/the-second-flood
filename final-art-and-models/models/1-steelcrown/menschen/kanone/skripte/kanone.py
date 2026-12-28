"""Fire cannon on runners (HU_Cannon), measured from bilder/v3/menschen-feuerkanone-modellblatt-2.png: side, front, back and top view.
X,Y are pixels of the side view cut out 1.961 times enlarged (muzzle left, ground Y=840), d = pixels of the same size to the left of the middle. No wheels: two iron-shod runners."""
import numpy as np, ek, arm, footbase as FB, foot
from ek import *
from arm import parts,studs,iron,st,grid,g_,rag,cloth,blue,fransen,bdist
KC=3.0/1887; K=foot.K; X0=993.5; F1=1.9608
def W(X,d,Y): X,d,Y=np.broadcast_arrays(*(np.asarray(q,float) for q in(X,d,Y))); return np.stack([(X0-X)*KC,d*KC,(840-Y)*KC],-1)
inv=lambda q:(q[0]/K+668,q[1]/K,890-q[2]/K)
WF={'wagen':lambda P:{'wagen':np.ones(len(P))}}
def add(*L):
    for p in L: parts.append(p)
def both(*L):
    for p in L: m=p.mirror(); m.bone=p.bone[:-1]+'R' if p.bone[-1]=='L' else p.bone; add(p,m)
def poly2(X,Z,poly):
    q=np.asarray(poly,float); q=np.stack([(X0-q[:,0])*KC,(840-q[:,1])*KC],1); d=np.full(np.broadcast(X,Z).shape,1e9); s=np.zeros(d.shape,bool)
    for a,b in zip(q,np.roll(q,-1,0)):
        e=b-a; t=np.clip(((X-a[0])*e[0]+(Z-a[1])*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(X-a[0]-t*e[0],Z-a[1]-t*e[1])); c=(a[1]>Z)!=(b[1]>Z); s^=c&(X<(b[0]-a[0])*(Z-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(s,-d,d)
def pext(poly,d0,d1,ch,vox,name,bone='wagen'):
    """outline in the side view, stretched from d0 to d1, with chamfered edges"""
    q=np.asarray(poly,float); lo=W(q[:,0].max(),d0,q[:,1].max())-.008; hi=W(q[:,0].min(),d1,q[:,1].min())+.008; g=ek.G(lo,hi,vox); s=poly2(g.X[:,0,:],g.Z[0],poly)[:,None,:]; dy=np.abs(g.Y-(d0+d1)/2*KC)-(d1-d0)/2*KC; g.d=np.maximum(np.maximum(s,dy),(s+dy+ch)*2**-.5).astype(np.float32); return g.mesh(bone=bone,name=name)
R4=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def holz(p,seed,k=1.,rillen=(),quer=False):
    """old oak: long grain, drying cracks, chipped edges; grooves between planks"""
    n=np.nan_to_num(p.normals()); q=p.v; G_=np.stack([q[:,0]*(60 if quer else 5),q[:,1]*70,q[:,2]*(5 if quer else 70)],1)+seed*3.1; a=noise(G_,1.,seed); b=fbm(G_*2.3,1.,3,seed+1); cr=sst(.86,.97,1-np.abs(noise(G_*A(.6,.6,.6),1.,seed+2)))*sst(.05,.4,noise(q,5,seed+3)); side=np.abs(n[:,1]); fug=0*a
    for y in rillen: fug=np.maximum(fug,np.exp(-((q[:,2]-(840-y)*KC)/.0035)**2)*side)
    c=p.curv(3) if 0 else 0; bump=.0011*a+.0008*b-.0035*cr-.006*fug+.0012*fbm(q,9,3,seed+4); p.v=q+n*bump[:,None]
    p.col=hexc('#5a3d28')*k*((1+.35*a+.3*b+.25*fbm(q,6,4,seed+5))*(1-.75*cr)*(1-.8*fug))[:,None].clip(.08); p.rough=np.clip(.80+.08*a,.6,.95); p.metal[:]=0; p.mat='holz'; p.riss=np.clip(cr+fug,0,1); p.wear(hexc('#8d6a48'),.55,5.,.75,.4); return p
def eis(p,seed,t=.8): st(p,seed,t); return p
def niete(P,N,r,seed,bone='wagen'): q=studs(P,N,r*KC/K,bone,seed,iron); return q
def rohr():
    P=[(66,0),(66,62),(66,88),(69,94),(93,95),(97,90),(99,87),(133,87),(136,82),(250,84),(434,88),(438,93),(480,94),(484,89),(560,92),(688,99),(692,107),(714,108),(718,102),(734,103),(740,112),(760,112),(768,106),(900,105),(1174,99),(1178,105),(1209,105),(1213,95),(1338,97),(1343,103),(1365,103),(1370,97),(1385,93),(1402,82),(1416,62),(1424,38),(1427,0)]
    prof=[(740,0),(740,60),(80,62),(70,68)]+P[2:]; q=np.array(prof,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; nv=int(1500*ek.Q); u=np.unique(np.r_[np.linspace(0,s[-1],nv),s]); X=np.interp(u,s,q[:,0]); R=np.interp(u,s,q[:,1]); from scipy.ndimage import gaussian_filter1d as gf; R=np.where((R>2),gf(R,1.2),R); nu=int(520*ek.Q); a=np.linspace(0,2*np.pi,nu,endpoint=False); A_,X_=np.meshgrid(a,X,indexing='ij'); R_=np.broadcast_to(R,A_.shape); Yc=np.interp(X_,[66,740,1427],[268,274,270]); V=W(X_,R_*np.cos(A_),Yc-R_*np.sin(A_))
    from ek import Part,grid_f; f=grid_f(nu,len(X),True); p=Part(V.reshape(-1,3),f,hexc('#7a5436'),.4,.9,bone='rohr',name='rohr'); n=p.normals(); 
    mid=W(X_,0,Yc).reshape(-1,3); out=((p.v-mid)*n).sum(1); i=(X_.ravel()>560)&(X_.ravel()<680)&(R_.ravel()>80)
    if out[i].mean()<0: p.f=p.f[:,::-1]
    n=p.normals(); h=fbm(p.v,22,4,3); d=fbm(p.v,60,3,4); pit=sst(.5,.75,noise(p.v,120,5))*sst(-.1,.4,noise(p.v,14,6)); inn=np.tile((u<s[2]+4),nu); p.v=p.v+n*((.0011*h+.0006*d-.0014*pit)*(~inn))[:,None]; p.col=hexc('#7a5436')*(1+.35*h+.2*d)[:,None]; p.wear(hexc('#c08a56'),.7,5.,.3,.6); bore=np.tile(np.clip((X-85)/60,0,1)*(u<s[2]+2),nu); p.col=p.col*(1-.97*bore)[:,None]; p.schwarz=bore; p.metal=p.metal*(1-bore); p.pit=pit; p.mat='bronze'; add(p)
    z=pext(R4(1000,1040,250,290),-150,150,.004,.003,'eisen','rohr'); add(eis(z,9))
def kufen():
    top=[(50,662),(62,655),(120,655),(128,664),(150,706),(188,738),(240,758),(330,768),(1500,768),(1937,751)]; bot=[(1935,790),(1872,838),(300,840),(228,836),(168,816),(118,780),(80,732)]
    p=pext(top+bot,202,298,.006,.0032,'kufe'); holz(p,20,.95)
    both(p); q=pext([(46,664),(60,650),(76,650),(100,728),(132,772),(180,806),(236,826),(304,829),(1868,827),(1925,788),(1938,776),(1939,792),(1874,844),(300,846),(226,842),(162,822),(110,786),(70,734)],197,303,.004,.0032,'eisen'); both(eis(q,21))
    for x in(305,560,942,1230,1755): both(niete([W(x,299,803)],[A(0,1,0)],15,200+x))
    both(niete([W(x,250,y) for x,y in((180,730),(470,767),(1100,767),(1840,755))],[A(0,0,1)]*4,13,22))
def wagen():
    p=pext([(430,592),(1640,592),(1738,768),(430,768)],-176,176,.005,.0036,'balken'); holz(p,30,.9,(655,712)); add(p)
    p=pext(R4(365,1725,556,655),155,245,.009,.0032,'balken'); both(holz(p,31))
    for i,(a,b) in enumerate(((372,440),(1648,1722))): p=pext(R4(a,b,560,650),-158,158,.007,.0034,'balken'); add(holz(p,32+i))
    for i,x in enumerate((571,941,1435)): p=pext(R4(x-26,x+26,694,774),-236,236,.006,.0034,'balken'); add(holz(p,34+i,.8)); p=pext(R4(x-29,x+29,650,768),232,254,.003,.0028,'eisen'); both(eis(p,40+i)); p=pext(R4(x-29,x+29,546,664),149,254,.005,.0028,'eisen'); both(eis(p,44+i)); both(niete([W(x,254,606),W(x,254,722)],[A(0,1,0)]*2,15,48+i)); both(niete([W(x,200,546)],[A(0,0,1)],13,52+i))
    p=pext(R4(399,456,540,640),149,255,.006,.0028,'eisen'); both(eis(p,55)); both(niete([W(431,257,613),W(633,247,606),W(1201,247,605),W(1650,247,606)],[A(0,1,0)]*4,16,56)); both(niete([W(431,205,539)],[A(0,0,1)],13,57))
def wange():
    p=pext([(770,330),(1165,292),(1262,310),(1632,560),(770,560)],98,172,.006,.0034,'balken'); both(holz(p,60,1.05,(368,432,500)))
    p=pext([(1240,300),(1268,306),(1640,556),(1560,560),(1486,556),(1240,392)],94,186,.007,.0032,'balken'); both(holz(p,61,1.1))
    p=pext([(770,392),(1190,392),(1500,575),(1500,600),(770,600)],-100,100,.005,.0038,'balken'); add(holz(p,62,.7)); p=pext(R4(700,790,392,600),-120,120,.006,.0036,'balken'); add(holz(p,63,.7,quer=True))
    for i,(x0,x1,y0,y1,o) in enumerate(((1190,1247,284,556,192),(1356,1415,398,556,192),(978,1026,400,556,180))): p=pext([(x0,y0),(x1-8,y0+4),(x1,y0+(18 if i<1 else 34)),(x1,y1),(x0,y1)],92,o,.004,.0028,'eisen'); both(eis(p,70+i)); both(niete([W((x0+x1)/2,o,y) for y in((330,457,533) if i==0 else (466,533) if i==1 else(490,))],[A(0,1,0)]*(3-i),15,74+i))
    p=pext([(1186,440),(1251,440),(1251,476),(1186,476)],150,196,.003,.0026,'eisen'); both(eis(p,78))
    p=pext(R4(1503,1570,490,562),-246,246,.006,.0032,'eisen'); add(eis(p,79)); add(niete([W(1536,d,490) for d in(-205,0,205)],[A(0,0,1)]*3,15,80)); both(niete([W(1536,246,524)],[A(0,1,0)],15,81))
    p=pext([(1628,540),(1700,548),(1702,562),(1628,562)],160,240,.003,.0028,'eisen'); both(eis(p,82))
def wand():
    # plank wall that closes the arch between barrel and feathers
    D=lambda z:np.interp(840-z/KC,[104,120,140,171,215,259,347,435,600],[0,52,84,124,158,176,182,172,172])*KC; g=ek.G(W(1040,-200,604)-.005,W(985,200,100)+.005,.0032); z=g.Z; y=np.abs(g.Y); x=np.abs(g.X-(X0-1012)*KC)-20*KC; a=y-D(z); a=np.maximum(a*.8,np.maximum((840-600)*KC-z,z-(840-108)*KC)); g.d=np.maximum(np.maximum(a,x),(a+x+.004)*2**-.5).astype(np.float32); p=g.mesh(bone='wagen',name='balken'); holz(p,64,.8,quer=True); q=p.v; fu=np.exp(-(((q[:,1]/KC+30)%60-30)/3.)**2)*0+np.exp(-((np.abs((q[:,1]/KC)%62-31))/3.)**2)*(np.abs(np.nan_to_num(p.normals())[:,0])>.6); p.v=q-np.nan_to_num(p.normals())*(.004*fu)[:,None]; p.col=p.col*(1-.7*fu)[:,None]; add(p)
# ---------------------------------------------------------------- feather mantle over the barrel
MA=np.array([0,.12,.25,.38,.5,.6,.7,.79,.87,.94,1.]); MR=np.array([[(755,130,0),(930,74,0),(1135,138,0)],[(757,142,64),(945,92,80),(1155,185,100)],[(760,185,114),(965,190,166),(1168,315,204)],[(762,235,137),(925,300,205),(1064,410,234)],[(760,280,143),(895,365,224),(1006,482,254)],[(755,315,146),(860,415,238),(936,532,268)],[(745,345,150),(805,465,250),(836,600,280)],[(730,368,155),(760,510,260),(776,657,288)],[(705,385,160),(715,545,264),(718,706,290)],[(675,392,167),(668,552,262),(660,718,289)],[(645,395,174),(614,470,226),(602,548,264)]],float)
from scipy.interpolate import PchipInterpolator
_P=PchipInterpolator(np.r_[-MA[:0:-1],MA],np.r_[(MR*A(1,1,-1))[:0:-1],MR].reshape(21,9))
def man(a,r):
    a,r=np.broadcast_arrays(np.asarray(a,float),np.asarray(r,float)); q=_P(np.clip(a,-1,1)).reshape(a.shape+(3,3)); r=r[...,None]; v=q[...,0,:]*(2*(r-.5)*(r-1))+q[...,1,:]*(4*r*(1-r))+q[...,2,:]*(2*r*(r-.5)); return W(v[...,0],v[...,2],v[...,1])
def federn():
    t,r=grid(700,260,-1,1); r=lerp(.0,.80,r); P=man(t,r); p=sheet(P,.006,c=W(1000,0,480),bone='federn',name='inner'); p.v=p.v-np.nan_to_num(p.normals())*0; p.col[:]=hexc('#1d1916'); p.rough[:]=.9; p.mat='black'; nn=gnormals(P); s=np.sign((nn*(P-W(1000,0,480))).sum()); k=len(P.reshape(-1,3)); p.v=p.v-np.r_[nn.reshape(-1,3),nn.reshape(-1,3)]*s*.020; add(p)
    u=np.linspace(0,1,400); Q_=man(u,0*u+.8); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q_,axis=0),axis=1))]; Q_=man(u,0*u+.1); L0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q_,axis=0),axis=1))]
    R=[(.58,1.0,23,90),(.46,.87,20,82),(.33,.74,19,76),(.21,.60,17,68),(.10,.45,16,60),(.02,.31,14,54),(-.02,.18,13,46)]
    for k,(r0,r1,n,w) in enumerate(R):
        g=(r0+r1)/2*.6+.35; LL=L/L[-1]*g+L0/L0[-1]*(1-g); ar=lambda x:np.sign(x)*np.interp(abs(x),LL,u)
        for i in range(n):
            x=np.linspace(-1+(.5/n if k%2 else 1.4/n),1-(.5/n if k%2 else 1.4/n),n)[i]; rg=np.random.default_rng(4000+k*40+i); a=ar(np.clip(x+rg.uniform(-.010,.010),-1,1)); b=ar(np.clip(x+rg.uniform(-.012,.012),-1,1)); e=.016+.0035*k; P0=man(a,max(r0,0)); T=man(b,r1+rg.uniform(-.05,.03)*(r1<1)); du=man(min(a+.03,1),(r0+r1)/2)-man(max(a-.03,-1),(r0+r1)/2); ax=nrm(T-P0); nn=nrm(np.cross(du,ax)); M=man(a,(max(r0,0)+r1)/2); nn=nn if nn@(M-W(900,0,560))>0 else -nn; hh=max(0,(M-(P0+T)/2)@nn); q=arm.blade(inv(P0+nn*(.001+.002*k)),inv(T+nn*e),min(w*KC/K*rg.uniform(.92,1.14),.40*np.linalg.norm(T-P0)/K),2.5+.8*hh/K,4000+k*40+i,.95,0.,bone='federn',cen=inv((P0+T)/2-nn*.25),spitz=1.7); q.name='feather'; q.row=k%4; add(q)
    p=tube(man(np.linspace(-.62,.62,60),0*np.linspace(0,1,60)),.0075,500,20,bone='federn',name='eisen'); add(eis(p,90))
def seile():
    L=np.array([(392,232,600),(345,228,572),(285,236,582),(226,240,628),(199,236,662),(214,222,688),(262,212,686),(318,210,656),(362,214,622),(392,216,606)],float)
    p=tube(W(L[:,0],L[:,1]-20,L[:,2]),17*KC,520,40,bone='seilL',name='seil',disp=lambda t,a:3.2*KC*(np.abs(np.cos((a*3+t*150)/2))**.7-.6)); arm.rope(p,3); both(p)
    for i,x in enumerate((352,370,386)): a=np.linspace(0,2*np.pi,24,endpoint=False); c=W(x+4*np.cos(a),208+33*np.cos(a),598+34*np.sin(a)); p=tube(np.r_[c,c[:1]],12*KC,200,26,bone='seilL',name='seil',disp=lambda t,a:2.4*KC*(np.abs(np.cos((a*3+t*70)/2))**.7-.6)); arm.rope(p,5+i); both(p)
def band():
    B='bandL'
    for k,(x0,x1,w0,w1,ln,o) in enumerate(((1440,1450,30,44,166,6),(1470,1512,28,48,236,11))):
        u,v=grid(260,760); wd=lerp(w0,w1,v**.8); y=576+v*(ln+7*np.sin(u*9+k)+rag(u*60+k*30,1.+k,1.3)); x=lerp(x0,x1,v**1.1)+(u-.5)*2*wd*.98; d=254+o+(6*np.cos(u*11+v*3+k)+3*np.sin(u*23+2*v))*sst(0,.25,v)+10*np.sin(v*3.0)*(1-v)-sst(.35,.9,v)*4; P=W(x,d,y); p=sheet(P,.0034,c=W(1470,100,650),bone=B,name='sash'); lu,lv=bdist(P); blue(p,6+k,sst(.62,1.,v)*.9); both(p); i=np.linspace(0,P.shape[0]-1,34).astype(int); f0=len(parts); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-14]),7.,300+k,None,B); f=arm.parts[-1]; 
        if hasattr(f,'wfun'): del f.wfun
        m=f.mirror(); m.bone='bandR'; m.team=f.team; add(m)
    c=W(1455,262,572); g=ek.G(c-A(.085,.035,.05),c+A(.085,.045,.05),.0022); g.add(g.ell(W(1455,266,573),(.036,.024,.030)),.0); g.add(g.ell(W(1424,262,566),(.034,.017,.024),rot('y',18)),.012); g.add(g.ell(W(1486,262,566),(.034,.017,.024),rot('y',-18)),.012); p=g.mesh(bone=B,name='sash'); q=p.v-c; n=p.normals(); p.v=p.v+n*(.0042*np.sin(q[:,0]*150+q[:,2]*190)+.002*np.sin(q[:,2]*420+q[:,0]*60))[:,None]; blue(p,9); both(p)
    a=np.linspace(0,2*np.pi,40,endpoint=False); s=np.sign; r=lambda t:np.sign(t)*np.abs(t)**.35; c=W(1455+0*a,200+58*r(np.cos(a)),605+62*r(np.sin(a))); u,v=grid(500,60,0,1,-1,1,wrap=True); C=np.stack([np.interp(u*40,np.arange(41),np.r_[c[:,i],c[:1,i]]) for i in range(3)],-1); C[...,0]+=v*24*KC; n=nrm((C-W(1455,200,605))*A(0,1,1)); p=sheet(C+n*(.003+.002*np.cos(v*5+u*30))[...,None],.004,wu=True,c=W(1455,200,605),bone='wagen',name='sash'); blue(p,12); both(p)
TEILE=dict(rohr=rohr,kufen=kufen,wagen=wagen,wange=wange,wand=wand,federn=federn,seile=seile,band=band)
def make(q=1.,only=None):
    ek.Q=q; parts.clear()
    for k,f in TEILE.items():
        if only is None or k in only: f()
    P=list(parts); parts.clear(); return P
# ---------------------------------------------------------------- colour from the sheet
KSH=KC*F1
VW=[('s',lambda v:(596.6-v[:,0]/KSH,428.4-v[:,2]/KSH),A(0,1,0),0,None),('m',lambda v:(596.6-v[:,0]/KSH,428.4-v[:,2]/KSH),A(0,-1,0),0,None),('t',lambda v:(596.6-v[:,0]/KSH,684.5+v[:,1]/KSH),A(0,0,1),0,None),('f',lambda v:(1401.2+v[:,1]/KSH,430.5-v[:,2]/KSH),A(1,0,0),0,None),('b',lambda v:(1403.-v[:,1]/KSH,900.5-v[:,2]/KSH),A(-1,0,0),0,None)]
def masks(raw,fg,bl,box):
    from scipy.ndimage import binary_closing,binary_opening; l=raw.max(2); sa=(raw[...,0]-raw[...,2])/np.maximum(raw[...,0],.05); fb=box(385,690,30,372)|box(255,455,522,846)|box(1305,1500,20,370)|box(1308,1500,485,800); fe=binary_closing(binary_opening(fb&fg&(sa<.27)&(l>.30),iterations=1),iterations=3); br=(box(120,480,85,192)|box(660,822,80,196)|box(118,440,610,760)|box(600,750,600,768)|box(1345,1458,65,172)|box(1345,1460,522,640))&fg&~fe
    return {'blue':fg&bl,'feder':fe,'bronze':br&(sa>.25),'rest':fg&~bl&~fe&~br,'alles':fg}
BL=('sash',)
def cfg():
    import blau; blau.CFG.clear(); blau.CFG.update(sheet='/root/w/fk2.png',art='kanone',wide=True,KS=KSH,views=VW,rel={},masks=masks,klass=lambda p:'blue' if p.name in BL else 'feder' if p.name=='feather' else 'bronze' if p.name=='rohr' else 'rest',bl=(.02,.14),skip=('inner',),front=0,side=0,back=0); blau.BLUEP=BL; return blau
LU=A(.2126,.7152,.0722)
def nach(P):
    for p in P:
        l=np.maximum(p.col@LU,1e-4); m=np.median(l); n=l/m; v=p.v; pat=(1+.25*fbm(v,40,4,31)+.18*noise(v,210,32))*(1-.4*sst(.2,.5,fbm(v,30,4,33)))
        if p.name=='rohr': c=p.schwarz; p.col=(A(.082,.043,.022)*(np.clip(n,.2,3.2)**.9*pat)[:,None])*(1-.97*c)[:,None]; p.metal=np.full(len(l),.85)*(1-c); p.rough=np.clip(.48-.10*np.clip(n-1,-1,1)+.25*p.pit,.3,.8); p.team[:]=0
        elif p.name=='eisen' or p.name=='rivets': p.col=hexc('#80695a')/(hexc('#80695a')@LU)*((.040 if p.name=='eisen' else .060)*np.clip(n,.25,3.5)**.8*pat)[:,None]; p.metal=np.full(len(l),.6); p.rough=np.clip(.52-.1*np.clip(n-1,-1,1),.38,.7)
        elif p.name in('balken','kufe'): p.col=np.clip(p.col*(np.clip(n,.2,2.6)**.12/np.maximum(n,1e-3)**.0)[:,None]*A(.86,.80,.74),0,.6); p.rough=np.clip(.80-.08*np.clip(n-1,-1,1),.66,.9); p.metal=0*l
        elif p.name=='seil': p.rough[:]=.88
        elif p.name=='sash': p.col=p.col*1.3
def voll(q=1.,weapon=True,blatt=False):
    import os; NUR=os.environ.get('NUR'); P=make(q,NUR.split(',') if NUR else None); arm.WARM=True; b=cfg(); b.project(P); 
    for p in P:   # what is painted dark lies deep
        if p.name in('balken','kufe','sash'):
            import copy; l=np.log(np.maximum(p.col@LU,.004)); z=copy.copy(p); z.v=np.stack([l]*3,1); z.smooth(2); a=z.v[:,0].copy(); z.smooth(40); p.v=p.v+np.nan_to_num(p.normals())*(np.clip((a-z.v[:,0])/.5,-1,1)*.0032*np.clip(p._w,0,1))[:,None]
    arm.fertig(P); nach(P)
    for p in P:
        if p.name=='feather': v=p.v; p.col=p.col*A(1.02,.98,.95)*.92*((1+.28*fbm(v,55,4,31)+.22*noise(v,260,32))*(1-.45*sst(.2,.5,fbm(v,38,4,33)))*np.clip(getattr(p,'shade',np.ones(len(v))),.2,1.5)**.7)[:,None]
    return P
# ---------------------------------------------------------------- joints
def rig():
    from kit import Rig; w=lambda *a:tuple(W(*a)); B={'root':(None,(0,0,0)),'wagen':('root',w(1500,0,800)),'rohr':('wagen',w(1020,0,270)),'federn':('wagen',w(900,0,300))}
    for s,n in((1,'L'),(-1,'R')): B['seil'+n]=('wagen',w(390,s*210,603)); B['band'+n]=('wagen',w(1455,s*250,575))
    return Rig(B)
import math
class Bew:
    """the cannon's own movements; used for the bake (pose apart) and for the movement bank"""
    stride=0.
    CL=dict(idle=(121,1),idle2=(151,1),ready=(91,1),walk=(41,1,2.8),run=(31,1,2.8),attack=(54,0,.3333),attack2=(54,0,.3333),attack3=(54,0,.3333),hit=(16,0),block=(20,0),cast=(54,0,.3333),victory=(121,1),death=(61,0),death2=(71,0))
    def __init__(s,r): s.rig=r
    def spread(s):
        from kit import Pose,V; p=Pose(s.rig); p.shift('rohr',z=2.2); p.shift('federn',z=1.0)
        for n,g in(('L',1),('R',-1)): p.shift('seil'+n,y=.5*g); p.shift('band'+n,y=.6*g)
        return p
    def frame(s,c,t):
        from kit import Pose,pitch,yaw,roll,keys; p=Pose(s.rig); S=lambda k,f=0.:math.sin(2*math.pi*(k*t+f)); c={'walk2':'walk'}.get(c,c); K_=lambda *a:keys(t,*a)
        def hang(back,flut,k=2,rope=0.,rf=1.5):
            for n,g in(('L',1),('R',-1)): p.turn('band'+n,pitch(back+flut*S(k,.1*g)),roll(-g*(4+flut*.6*S(k+1,.2*g)))); p.turn('seil'+n,pitch(rope+rf*S(k,.25*g)),yaw(rf*.7*S(1,.3*g)))
        if c in('idle','idle2','ready','victory'):
            hang(3,4,2 if c!='idle2' else 3); p.turn('rohr',pitch(.25*S(1)-(2.2 if c=='ready' else 0)-(5+1.2*S(2) if c=='victory' else 0))); p.turn('federn',pitch(.5*S(2,.2)))
        elif c in('walk','run'):
            k=1.3 if c=='run' else 1.; p.shift('wagen',z=.007+.006*S(2)*k,x=.010*S(1)); p.turn('wagen',pitch(.55*S(2,.15)*k),roll(.7*S(1,.1)*k),yaw(.5*S(1,.4))); p.turn('rohr',pitch(.5*S(2,.45))); p.turn('federn',pitch(1.0*S(2,.55)),roll(.6*S(1,.3))); hang(20*k,7,3,-14,3)
        elif c in('attack','attack2','attack3','cast'):
            h=1/3; e=0 if t<h else math.exp(-(t-h)*9); w=0 if t<h else math.exp(-(t-h)*7)*math.cos((t-h)*30); a={'attack':0,'attack2':1.4,'attack3':-1.2,'cast':0}[c]
            back=K_((0,0),(h,0),(h+.035,-.20),(h+.12,-.18),(.86,0),(1,0)); p.shift('rohr',x=back); p.turn('rohr',pitch(K_((0,0),(.22,-3.2-a),(h,-3.2-a),(h+.05,-6.5-a),(.6,-2),(1,0)))); p.shift('wagen',x=K_((0,0),(.25,.015),(h,.015),(h+.05,-.15),(.62,-.11),(1,0)),z=.0)
            p.turn('wagen',pitch(K_((0,0),(h,0),(h+.05,-3.6),(h+.16,-.3),(h+.22,-.9),(h+.32,0),(1,0))),yaw(a*.6*e)); p.turn('federn',pitch(-9*w)); hang(-16*w+2,5+18*e,3,10*w,2+10*e)
        elif c in('hit','block'): d=math.exp(-t*4)*math.sin(t*19); p.turn('wagen',roll(1.6*d),pitch(-1.1*d)); p.shift('wagen',x=-.03*d); p.turn('federn',roll(-3*d)); p.turn('rohr',pitch(1.2*d)); hang(6*d,5*math.exp(-3*t),2,5*d,2*math.exp(-3*t))
        else:
            g=1 if c=='death' else -1; f=1-math.exp(-6*max(0,t-.45))*abs(math.cos(16*max(0,t-.45))) if t>.45 else 0
            p.shift('wagen',x=K_((0,0),(.12,-.10),(1,-.13)),z=K_((0,0),(.12,.05),(.3,-.015),(1,-.035))); p.turn('wagen',pitch(K_((0,0),(.12,-3.),(.3,1.6),(.42,.6),(1,1.))),roll(g*K_((0,0),(.12,3),(.32,-7),(.44,-5),(1,-6.)))); p.turn('rohr',pitch(K_((0,0),(.12,-6),(.45,1))+6.2*f),yaw(g*5*f)); p.turn('federn',pitch(7*f),roll(-g*4*f)); hang(-14*S(1.5)*(1-t),12*(1-t),3,24*f,6*(1-t))
        return p
def bank(out):
    """movements as skin matrices in glTF axes, the format of the shared banks"""
    import json; r=rig(); m=Bew(r); C=np.array([[0,1,0],[0,0,1],[1,0,0.]]); L=[]; D=[]; st_=0
    for n,v in Bew.CL.items():
        for i in range(v[0]): A_=np.asarray(m.frame(n,i/(v[0]-1)).skin())[:,:3]; D.append(np.concatenate([C@A_[...,:3]@C.T,(A_[...,3]@C.T)[...,None]],-1))
        d=dict(name=n,start=st_,frames=v[0],loop=bool(v[1])); d.update({'speed':v[2]} if v[1] and len(v)>2 else {'hit':v[2]} if len(v)>2 else {}); L.append(d); st_+=v[0]
    np.stack(D).astype('<f4').tofile(out+'.bin'); json.dump(dict(fps=30,joints=len(r.names),names=r.names,clips=L),open(out+'.json','w')); print(st_,'pictures',len(L),'clips',r.names)
