import re
s=open('orv.py').read()
def fn(name,new):
    global s
    m=re.search(r'(?ms)^def '+name+r'\(.*?(?=^(?:def |[A-Za-z_#]))',s); assert m,name; s=s[:m.start()]+new.strip('\n')+'\n'+s[m.end():]
def rep(a,b):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b)
i=s.index('setl(tam.BZ'); j=s.index('\n',i)
s=s[:i]+"""setl(tam.BZ,[14,35,50,70,90,104,112,118,122,130,140,148,155,160,165,169]); setl(tam.BW,[34.6,31.6,28.8,25.4,21.6,18.0,16.0,15.0,14.8,15.8,17.4,18.4,18.2,16.8,14.2,10]); setl(tam.BF,[21.6,20.9,20.2,19.2,17.8,16.4,15.3,14.6,14.4,14.8,14.8,14.2,13.2,12.4,11.2,9.8]); setl(tam.BB,[23,21.6,20.2,17.6,14.6,12.4,11.2,10.6,10.6,11.8,13,13.4,13.4,13.0,12.2,11.2])"""+s[j:]
rep("HEM=19.\n","""HEM=19.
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
    \"\"\"painted colour: rgb linear from the sheet; dark cloth relative to its middle tone, blue cloth as brightness of the team colour\"\"\"
    two=lambda a:np.concatenate([a.reshape(-1,*a.shape[2:])]*(2 if len(p.v)==2*a.shape[0]*a.shape[1] else 1)) if a.ndim>1 else a
    c,t=two(rgb),two(tm); a,b=fuzz(p,seed,.55); L=c@A(.2126,.7152,.0722); w=(1+.07*a+.10*b)[:,None]; p.col=lerp(base*np.clip(c/med,.25,9)*w,blue*(np.clip(L/blmed,.25,3.)[:,None])*w,t[:,None]); p.team=t.copy(); p.rough=np.clip(.82+.05*b,.5,.95); p.metal[:]=0; return p
""")
fn('edge_in','def edge_in(z): return crv(z,[HEM,65,100,119,139,165],[11.1,9.8,8.4,7.4,6.7,6.4])')
fn('edge_out','def edge_out(z): return crv(z,[HEM,65,100,119,139,165],[20.6,17.4,15.2,14.2,13.0,12.6])')
fn('gap','def gap(z): return .14+3.7*np.clip((113-z)/94,0,1)**.95')
fn('ofolds','''
def fview(t,z,P):
    """front of the coat: piece by piece between slit, blue band and side seam, so that every painted edge lies on the modelled one"""
    d=P[...,1]*100; q=np.abs(d); y=ypx(SH_,z); Y=[205,290,380,480,620,827]; I=lambda *v:np.interp(y,Y,v); g,a,b,e=gap(z),edge_in(z),edge_out(z),np.maximum(np.abs(body(np.pi/2+0*z,z)[...,1]*100),edge_out(z)+1)
    def side(x):
        g0=0*g; o=np.where(q<a,x[0]+(q-g)/np.maximum(a-g,.1)*(x[1]-x[0]),np.where(q<b,x[1]+(q-a)/(b-a)*(x[2]-x[1]),x[2]+(q-b)/(e-b)*(x[3]-x[2]))); return o
    r=side((I(303,303,305,309,316,326),I(338,335.5,340,345,353,363),I(362,361,370,374,387,400),I(372,382,378,410,433,463))); l=side((I(301,301,300,298,293,287),I(272,274.5,273,272,263,255),I(244,245,241,237,225,214),I(232,222,225,197,177,152))); return np.where(d>=0,r,l),y
def coatmap(t,z,P):
    a=np.abs((t+np.pi)%(2*np.pi)-np.pi); x,y=fview(t,z,P); y=np.where((y>346)&(y<367),692-y,np.where((y>=367)&(y<388),776-y,y)); f=(P[...,0]*100-X0); xs=665-f/tuch.K; m=68.; xs=622+np.abs((xs-622+m)%(2*m)-m); ys=ypx(SH_,z); ys=np.where(ys<552,552+(552-ys)*.65,ys); w=sst(1.22,1.02,a); A_,B_=tex('cf')(x,y),tex('cs')(xs,ys); return A_[0]*TX['cf'].med*w[...,None]+B_[0]*TX['cs'].med*(1-w)[...,None],A_[1]*w+B_[1]*(1-w),A_[2]*w+B_[2]*(1-w)
def ofolds(t,z):
    t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float)); return coatmap(t,z,body(t,z))[1]*1.0
''')
fn('coat','''
def coat():
    u,v=grid(2600,1350); z=lerp(166.,HEM+.35*np.sin(u*40)*.5,v); e=tof(gap(z),np.maximum(z,HEM),0.); t=lerp(e,2*np.pi-e,u); P0=body(t,z); rgb,big,fine=coatmap(t,z,P0); ts=(t+np.pi)%(2*np.pi)-np.pi; big=big*lerp(1.,.5,sst(116,124,z)); P=body(ts,z,big+.35); d=np.abs(P0[...,1])*100; ft=np.cos(t)>0
    lu,lv=bdist(P); ed=np.minimum(lu,lu[-1:]-lu)/c_; eb=(lv[:,-1:]-lv)/c_; a,b=edge_in(z),edge_out(z); cord=np.maximum.reduce([g_(ed-.25,.16),ft*g_(d-a,.15),ft*g_(d-b,.15),g_(eb-.3,.18)]); seam=np.maximum(g_((np.abs(ts)-1.62)*22,.16),g_((np.abs(ts)-2.65)*22,.16))
    bl=ft*sst(a-.35,a+.15,d)*sst(b+.35,b-.15,d)*sst(1.02,1.30,rgb[...,2]/np.maximum(rgb[...,0],1e-4)); L=rgb@A(.2126,.7152,.0722); bm=np.median(L[bl>.8]); dm=np.median(rgb[(d>b+2)&ft&(z<110)],0); p=sheet(P,.55*c_,(fine+.18*cord-.12*seam)*c_,c=C(0,0,95),bone='hips',name='coat'); cols(p,rgb,COAT*A(1.,.97,.93),dm,BLUE*1.05,bm,bl,61); two=lambda a:np.r_[a.ravel(),a.ravel()]; m=two(np.clip(cord*1.3,0,1)); p.col=lerp(p.col,PIPE*(.8+.35*noise(p.v,300,4))[:,None],(.6*m)[:,None]); p.team*=1-.7*m; p.col[t.size:]*=.45; p.mat='cloth'; p.wfun=WB; add(p)
''')
rep("z=lerp(119,27,v); p=sheet(body(t,z,-3.4+.5*np.sin(t*14)*v)","z=lerp(116,21.5,v); p=sheet(body(t,z,-2.6+.5*np.sin(t*14)*v)"); rep("hexc('#14110f'),1.,.1); p.mat='black'","hexc('#12131a'),1.,.1); p.mat='black'")
# belts
rep("Q=body(t,125.,1.9); Q[:,2]=1.25; N=nrm((Q-C(0,0,125))","Q=body(t,122.,1.7); Q[:,2]=1.22; N=nrm((Q-C(0,0,122))"); rep("c=body(tof(A(-1.2),A(125.),2.),A(125.),2.4)[0]; c[2]=1.25","c=body(tof(A(-.4),A(122.),2.),A(122.),2.2)[0]; c[2]=1.22"); rep("q=body(a+u*.036,125.+0*u,2.35+.2*np.sin(vv*np.pi)); q[...,2]=1.25+","q=body(a+u*.036,122.+0*u,2.1+.2*np.sin(vv*np.pi)); q[...,2]=1.22+")
rep("z=148.2+1.85*d; z=np.minimum(z,166.3)","z=146.+1.77*d; z=np.minimum(z,165.)"); rep("o=1.55+.5*sst(125,118,z)","o=1.45+1.1*sst(128,123,z)*(1-back)"); rep("dl,dr=9.6,-17.6","dl,dr=10.4,-17.4"); rep("168.8+1.1*np.sin(np.linspace(.3,np.pi-.3,7))","166.9+.9*np.sin(np.linspace(.3,np.pi-.3,7))"); rep("z0=148.2+1.85*dr","z0=146.+1.77*dr"); rep("low=body(tl,z0-1.2*np.sin(np.linspace(0,np.pi,7))[1:-1],2.0)","low=body(tl,z0-11.*np.sin(np.linspace(0,np.pi,7)[1:-1])**.8,2.3)")
rep("body(tof(A(1.6),A(151.),1.5),A(151.),1.5)","body(tof(A(1.7),A(149.),1.5),A(149.),1.5)")
rep("    q,T,N_,S,L=ribbon(Q,N,2.25,84,'belt',wf=WS,k=1.45,n=1700);","    q,T,N_,S,L=ribbon(Q,N,2.1,84,'belt',wf=WS,k=1.45,n=1700); sp=parts[-1]; sp.f=sp.f[~((sp.v[sp.f][:,:,0]<-.055)&(sp.v[sp.f][:,:,2]>1.12)).any(1)]     # behind, the strap lies under the cape\n   ")
# cape
fn('capeP','''
def capeP(u,z,o=0.):
    """cape behind body and arms: u -1 his right .. 1 his left"""
    w=crv(z,[26,50,82,110,130,146,155,163],[40.6,38.,33.8,30.,27.6,25.4,22.,14.8]); b=crv(z,[26,50,82,110,130,146,155,163],[28.6,26.4,22.6,19.2,17.8,17.4,16.8,14.6]); f0=crv(z,[26,50,90,130,150,163],[-7.2,-7.6,-8.6,-9.5,-8.5,-4.]); th=u*np.pi/2; c,s=np.cos(th),np.sin(th); return C(f0-(b+f0+o)*np.abs(c)**.62,(w+o*.6)*np.sign(s)*np.abs(s)**.95,z)
''')
i=s.index("def cape():"); j=s.index("    def wf(P):\n        z=P[:,2]*100; y=P[:,1]*100; a=sst(162",i)
s=s[:i]+'''def cape():
    u,v=grid(2300,1350,-1,1); z=lerp(164.5,28.2-1.6*np.cos(u*np.pi/2)+RAG(u*40+3)*.75,v**.96); P0=capeP(u,z); d,f=P0[...,1]*100,P0[...,0]*100-X0; y=ypx(SH_,z); y0=y; y=np.where(y<312,312+(312-y)*.6,y); lim=np.interp(y,[280,300,430,620,784],[90,102,124,148,166]); xb=1052-np.clip(d/tuch.K,-lim,lim); xs=665-f/tuch.K; xs=np.clip(xs,706,np.interp(y,[330,430,620,784],[736,744,764,784])); ys=np.where(y<345,690-y,y); a_=np.abs(u); w=sst(.74,.60,a_); A_,B_=tex('kb')(xb,y),tex('ks')(xs,ys); rgb=A_[0]*TX['kb'].med*w[...,None]+B_[0]*TX['ks'].med*(1-w)[...,None]; big=A_[1]*w+B_[1]*(1-w); fine=A_[2]*w+B_[2]*(1-w); big=big*sst(160,140,z)+.5*np.sin(u*31+z*.02)*sst(120,40,z)*(1-w)
    P=capeP(u,z,big); lu,lv=bdist(P); cord=g_(np.minimum(lu,lu[-1:]-lu)/c_-.3,.2); p=sheet(P,.5*c_,(.2*cord+fine)*c_,c=C(10,0,95),bone='chest',name='cape'); bl=sst(1.0,1.30,rgb[...,2]/np.maximum(rgb[...,0],1e-4)); L=rgb@A(.2126,.7152,.0722); cols(p,rgb,COAT,TX['cs'].med,BLUE*.92,np.median(L),bl,34); two=lambda a:np.r_[a.ravel(),a.ravel()]; pipe(p,two(np.clip(cord*1.3,0,1))); p.col[z.size:]*=.8; p.mat='cloth'
'''+s[j:]
rep("fr(P[i,-1],nrm(P[i,-1]-P[i,-10]),2.6,37","fr(P[i,-1],nrm(P[i,-1]-P[i,-10]),1.6,37")
# wings
i=s.index("def wings():"); j=s.index("# ---------------------------------------------------------------- arms and hands")
s=s[:i]+'''def mantO(a,v):
    ph=lerp(.62+.12*np.clip(v,0,1.1),np.pi-.40,a); c,s_=np.cos(ph),np.sin(ph); kx=[0,.2,.4,.6,.8,1.,1.2]; w=crv(v,kx,[11.5,17.5,23.,26.8,29.2,30.4,31.]); f=crv(v,kx,[11.5,14.,15.4,16.2,16.8,17.2,17.4]); b=crv(v,kx,[13.,16.,18.4,19.6,20.2,20.6,20.8]); q=np.where(c>0,f,b); r=(np.abs(c/q)**2.2+np.abs(s_/w)**2.2)**(-1/2.2); zs=crv(v,kx,[167.5,166.6,162.6,155.,146.,137.5,129.]); zf=crv(v,kx,[167.,164.,158.6,152.6,146.6,141.,135.]); return C(r*c-1.6*np.abs(s_)**2,r*s_,lerp(zf,zs,np.abs(s_)**2.))
OC=C(-2,13,148)
def wfW(P):
    s_=sst(12,29,np.abs(P[:,1])*100); g=sst(165,140,P[:,2]*100); return {'chest':.88-.66*s_,'padL':.12+(.50-.18*g)*s_,'armL':(.16+.18*g)*s_}
def wings():
    """pale feathers: the upper rows stand outwards, the lower ones hang over the shoulder"""
    rows=[(.00,.34,13,3.3,.92),(.12,.50,15,3.5,.80),(.24,.66,17,3.7,.56),(.38,.82,18,3.9,.30),(.52,.98,19,4.0,.12),(.66,1.10,18,4.1,.0)]; L=[]
    for k,(v0,v1,n,W,lift) in enumerate(rows):
        for i in range(n):
            rg=np.random.default_rng(300+40*k+i); a=np.clip((i+.5*(k%2)+.15)/(n-.25),0,1); ph=lerp(.68,np.pi-.40,a); ss=np.sin(ph)**2; av=lambda x,y:mantO(A(x),A(y))[0]; sw=.17*(1-2*a)*(1-.4*k/5); ve=v0+(v1-v0)*rg.uniform(.90,1.06)*(1-.16*(1-ss)); R=av(a,v0-.02); T=av(a+sw+rg.uniform(-.012,.012),ve); l=np.linalg.norm(T-R)*1.06+.012; e=1e-3; am=a+sw/2; vm=(v0+ve)/2; N=np.cross(av(am+e,vm)-av(am-e,vm),av(am,vm+e)-av(am,vm-e)); N=nrm(N); N=N if N@((R+T)/2-OC)>0 else -N; O_=nrm(A(.25*np.cos(ph),1.,.10-.16*rg.random())); D=nrm(lerp(nrm(T-R),O_,lift*ss)); T=R+D*l*(1.+.10*lift); N=nrm(N-D*(N@D)+A(0,0,1)*lift*ss*.9); N=nrm(N-D*(N@D)); T=T+N*(.7+.26*(5-k)+.40*(i%2)+rg.uniform(-.2,.2))*c_; R=R+N*(-.4+.22*(5-k))*c_; w=W*rg.uniform(.9,1.1)
            q=blade(R,T,N,w,.6,300+40*k+i,1.,k,[.60,.90,1.,.70,.40,.19,.08,.01]); m=q.shade[:,None]; q.col=q.col/np.maximum(tam.STEEL*A(.80,.81,.83),1e-4)*hexc('#85776a'); q.metal*=.55; q.rough=np.clip(q.rough+.12,.35,.9); q.wfun=wfW; L.append(q)
    both(*L)
    a,v=grid(420,220); Q=mantO(a,lerp(.0,.86,v)); N=gnormals(Q); N=N*np.sign((N*(Q-OC)).sum(-1,keepdims=True)); p=sheet(Q-N*1.2*c_,.4*c_,c=OC,bone='chest',name='padfloor'); lea(p,87,hexc('#231d1a'),1.); p.wfun=wfW; both(p)
'''+s[j:]
# arms
i=s.index("    fo=lambda t,a:(arm.crump(a,t*300"); j=s.index("    import iva; iva.K;")
s=s[:i]+'''    fo=lambda t,a:(arm.crump(a,t*300,91,1.2,.35,.6)*sst(0,.2,t)+.20*g_((t-.985)*60,.5)+.14*g_((t-.955)*60,.25))*c_
    q=tube(Cc,lambda t:np.interp(t,[0,.10,.28,.5,.65,.85,.97,1],[6.0,7.0,6.8,6.3,5.9,5.0,4.7,4.6])*c_,1100,340,up=(1,0,0),bone='armL',name='sleeve',disp=fo); d,f,z=q.v[:,1]*100,q.v[:,0]*100-X0,q.v[:,2]*100; y=ypx(SH_,z); n=q.normals(); w=np.stack([np.clip(n[:,0],0,1)**2,np.clip(n[:,1],0,1)**2+.02,np.clip(-n[:,0],0,1)**2]); w/=w.sum(0); K=tuch.K; L=[tex(k_)(x_,y) for k_,x_ in(('sf',301+(d-1.5)/K),('ss',665-f/K),('sb',1052-(d-1.5)/K))]; rgb=sum(a[0]*TX[k_].med*b[:,None] for a,b,k_ in zip(L,w,('sf','ss','sb'))); h=sum((a[1]+a[2])*b for a,b in zip(L,w)); q.v=q.v+n*(h*c_)[:,None]
    a_,b_=fuzz(q,92,.5); q.col=COAT*np.clip(rgb/np.median(rgb,0),.3,8)*(1+.07*a_+.1*b_)[:,None]; q.rough=np.clip(.82+.05*b_,.5,.95); q.metal[:]=0; q.team[:]=0; q.mat='pad'; m=np.clip(g_((q.t-.985)*60,.5)+g_((q.t-.955)*60,.25),0,1); pipe(q,m); q.wfun=lambda P:(lambda t:{'armL':1-t,'foreL':t})(sst(-.05,.06,(P-EL)@nrm(WR-SH))); both(q)
'''+s[j:]
# staff
rep("SL=207.; GRIP=130.","SL=215.; GRIP=130."); rep("(SL-13.-GRIP)","(SL-22.-GRIP)"); rep("o=np.array([SL-13.,0,0])","o=np.array([SL-22.,0,0])"); rep("shaft_radius=.0155","shaft_radius=.0165")
rep("lathe(4,169,lambda s:0*s+1.55","lathe(9,172,lambda s:0*s+1.65"); rep("*(s<112)*0,","*0+.13*np.maximum(g_(((s*.30+a/np.pi)%1)-.5,.10),g_(((s*.30-a/np.pi)%1)-.5,.10))*sst(116,117,s)*sst(145,144,s),")
rep("((24,2.4,1.95),(112,1.8,1.95),(138,2.6,2.2),(154,1.6,2.15),(168.,3.0,2.5))","((15.8,1.4,2.15),(19.6,1.4,2.15),(25,1.8,2.2),(115.5,1.9,2.2),(146,1.9,2.2),(163.4,1.9,2.35))")
rep("lathe(0,9,lambda s:crv(s,[0,5,6,8.4,9],[.25,1.5,2.1,2.0,1.7])","lathe(0,12,lambda s:crv(s,[0,8.8,9.4,10.4,12],[.15,2.2,2.6,2.5,1.9])"); rep("lathe(169,178,lambda s:crv(s,[169,170.5,174,177,178],[2.1,2.8,2.5,2.2,1.6])","lathe(166,176,lambda s:crv(s,[166,168,170,171,172.4,173.2,176],[2.1,2.1,2.6,3.5,3.4,2.7,2.0])"); rep("lathe(177,187,lambda s:crv(s,[177,181,187],[1.5,.85,.06])","lathe(174,187,lambda s:crv(s,[174,177,181,187],[2.4,1.5,.75,.05])")
rep("s=lerp(173.5,SL,v); mid=crv(v,[0,.12,.35,.62,.85,1],[1.9,2.7,3.7,4.0,3.5,2.7]); w=crv(v,[0,.10,.30,.55,.80,.93,1],[.55,.95,1.45,1.62,1.15,.55,.04])","s=lerp(173.,SL,v); mid=crv(v,[0,.12,.35,.62,.85,1],[1.7,2.7,4.5,5.6,5.4,4.3]); w=crv(v,[0,.10,.30,.55,.80,.93,1],[.7,1.05,1.5,1.7,1.25,.65,.04])")
open('orv.py','w').write(s)
t=open('tam.py').read()
t=t.replace("def blade(R,T,N,W,bulge,seed,k,row):","def blade(R,T,N,W,bulge,seed,k,row,prof=(.62,.84,1.,.88,.62,.38,.17,.02)):").replace("[0,.15,.45,.74,.88,.955,.99,1],[.62,.84,1.,.88,.62,.38,.17,.02]","[0,.15,.45,.74,.88,.955,.99,1],list(prof)")
open('tam.py','w').write(t)
