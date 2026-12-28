import re
s=open('tam.py').read()
def fn(name,new):
    global s
    m=re.search(r'(?ms)^def '+name+r'\(.*?(?=^(?:def |[A-Za-z_#]))',s); assert m,name; s=s[:m.start()]+new.strip('\n')+'\n'+s[m.end():]
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b)
rep("from footbase import BLACK\n","from footbase import BLACK\nimport tuch; from tuch import Tuch,Blatt,ypx\n")
i=s.index('BZ=['); j=s.index('def body(');
s=s[:i]+"""BZ=[22,35,50,70,90,104,112,116,120,130,140,148,155,160,165,169]
BW=[36,34.4,31.6,27.4,23.2,19.2,17.0,16.3,16.7,18.7,19.6,19.8,19.0,17.4,14.3,10.]
BF=[20.2,19.9,19.4,18.6,17.6,16.4,15.6,15.4,15.7,16.6,16.6,15.8,14.2,12.8,11.2,9.8]
BB=[20.6,19.4,17.8,15.6,13.4,11.6,10.4,10.0,10.4,12.0,13.4,14.0,14.2,13.8,12.8,11.2]
"""+s[j:]
fn('zb2','''
def zb2(t):
    """height of the slanting second belt round the body: from the buckle down to his left hip and up again behind"""
    t=np.asarray(t,float)%(2*np.pi); t=np.where(t>2*np.pi-.75,t-2*np.pi,t); from scipy.interpolate import PchipInterpolator as pc; return pc([-.75,-.62,0,.55,1.15,1.62,2.1,2.65,3.14,3.79,6.],[117.5,117.5,110.6,103.6,97,94.6,95.8,102,109,117.5,117.5])(t)
''')
fn('folds','''
SH_=Blatt('tamrin-modellblatt-b',908,(285,665,1031)); TX={}
def tex(n):
    """the cloths of the painted sheet, read once"""
    if TX: return TX[n]
    B=SH_; w=(B.lum>.27)&(B.sat>.15)&~B.blue&B.fg; cl=lambda m:tuch.binary_erosion(tuch.binary_opening(m,iterations=1),iterations=2); y=B.yy
    TX['cf']=Tuch(B,cl(w)&(y>196)&(y<795)&~B.box(236,342,0,941)&~((y>195)&(y<345)&(np.abs(B.xx-289)>78)),box=(110,460,190,820))
    TX['cs']=Tuch(B,cl(w)&(y>556)&(y<795)&~B.box(0,592,0,941)&~B.box(712,800,0,941),box=(560,770,540,820)); TX['cb']=Tuch(B,cl(w)&(y>285)&(y<795)&~B.box(976,1092,0,941)&~((y<345)&(np.abs(B.xx-1033)>78)),box=(860,1205,280,820))
    hd=cl(w)&(y>112)&(y<222); TX['hb']=Tuch(B,hd&B.box(950,1112,122,218),big=1.0,fine=.10,vert=2.2,wide=10.,box=(945,1118,112,222)); TX['hs']=Tuch(B,hd&B.box(640,765,112,212)&((y-B.xx*-.9)>0),big=.8,fine=.10,vert=2.2,wide=10.,box=(600,770,105,222)); TX['hf']=Tuch(B,hd&B.box(210,355,120,180),big=.6,fine=.10,vert=2.2,wide=10.,box=(205,360,115,185))
    sl=cl(w)&(y>262)&(y<378); TX['sf']=Tuch(B,sl&B.box(376,490,262,378),big=.9,fine=.12,vert=2.,wide=9.,box=(370,495,255,385)); TX['ss']=Tuch(B,sl&B.box(605,718,300,378),big=.9,fine=.12,vert=2.,wide=9.,box=(600,725,290,385)); TX['sb']=Tuch(B,sl&B.box(830,955,285,384),big=.9,fine=.12,vert=2.,wide=9.,box=(825,960,275,390))
    TX['pf']=Tuch(B,B.box(242,336,480,741)&B.fg,big=0.,fine=.03,box=(240,338,478,742)); TX['pb']=Tuch(B,B.box(982,1086,480,747)&B.fg,big=0.,fine=.03,box=(980,1088,478,748))
    dk=B.fg&(B.lum<.62)&~((B.lum>.42)&(B.sat>.2)); bt=lambda x0,x1:Tuch(B,tuch.binary_erosion(dk&B.box(x0,x1,822,909),iterations=1),big=.45,fine=.07,vert=1.4,stain=0.,wide=7.,box=(x0-6,x1+6,812,914)); TX['bf']=bt(345,430); TX['bs']=bt(562,712); TX['bb']=bt(890,965)
    h=np.array([tuch.rand(w,755,822,a,b) for a,b in((118,452),(565,760),(868,1194))],object); TX['hem']=h; return TX[n]
def viewmix(t,z,P,names,up=None,side=(.80,1.02)):
    """colour and height of a cloth from the three views. P: smooth shell in m; t: angle round the body"""
    a=np.abs((t+np.pi)%(2*np.pi)-np.pi); wf=sst(side[1],side[0],a); wb=sst(np.pi-side[1],np.pi-side[0],a); ws=1-wf-wb
    if up is not None: k=sst(up[0],up[1],z); h=sst(1.75,1.40,a); wf=lerp(wf,h,k); wb=lerp(wb,1-h,k); ws=ws*(1-k)
    d,f=P[...,1]*100,P[...,0]*100; y=ypx(SH_,z); c=0; b=0; e=0
    for n,w,x in((names[0],wf,SH_.cx[0]+d/tuch.K),(names[1],ws,SH_.cx[1]-(f-X0)/tuch.K),(names[2],wb,SH_.cx[2]-d/tuch.K)):
        yy=y
        if n=='cs': yy=np.where(y<600,600+(600-y)*.88,y); yy=lerp(yy,np.minimum(yy,785),1.)       # where hand and glove hang in front, the cloth below is repeated upwards
        r=tex(n)(x,yy); c=c+r[0]*w[...,None]; b=b+r[1]*w; e=e+r[2]*w
    return c,b,e
def folds(t,z):
    """broad folds of the coat, read from the painted sheet"""
    t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float)); P=body(t,z); _,b,_e=viewmix(t,z,P,('cf','cs','cb'),(112,122)); a=np.abs((t+np.pi)%(2*np.pi)-np.pi); return b*lerp(1.,.45,sst(118,128,z))
def paint(p,rel,base,k=1.,g=1.):
    """colour of the sheet on a two-sided or one-sided part; rel (nu,nv,3) relative colour"""
    r=rel.reshape(-1,3); r=np.r_[r,r] if len(p.v)==2*len(r) else r; p.col=np.asarray(base)*r**g*k; return p
''')
s=s.replace("def under(d,z): return sst(12.,8.2,np.abs(d))","def under(d,z): return sst(12.,9.4,np.abs(d))")
fn('coat','''
def hemz(t):
    """the torn hem as painted"""
    f,sd,b=tex('hem'); t=(np.asarray(t,float)+np.pi)%(2*np.pi)-np.pi; a=np.abs(t); q=body(t,24.); d,x=q[...,1]*100,q[...,0]*100-X0; zz=lambda L,x0,px:(908-np.interp(px-x0,np.arange(len(L)),L)-755)*tuch.K
    F=zz(f,118,285+d/tuch.K); S=zz(sd,565,665-x/tuch.K); R=zz(b,868,1031-d/tuch.K); wf=sst(1.0,.8,a); wb=sst(np.pi-1.0,np.pi-.8,a); return F*wf+R*wb+S*(1-wf-wb)
def coat():
    t,v=grid(2400,1250,-np.pi,np.pi,wrap=True); z=lerp(166.,hemz(t)-.6,v**.97); P0=body(t,z); rel,big,fine=viewmix(t,z,P0,('cf','cs','cb'),(112,122)); un=under(P0[...,1]*100,z); big=big*lerp(1.,.45,sst(118,128,z)); big=lerp(big,.2*big,un); b2=g_(z-zb2(t),2.3); big=big*(1-.5*b2)-.35*b2*(1-un); hm=sst(34,23,z); big=big+hm*.9*fbm(np.stack([np.cos(t)*3,np.sin(t)*3,z*.10],-1).reshape(-1,3),1.7,3,48).reshape(t.shape)
    P=body(t,z,big+.4*sst(121,126,z)); lu,lv=bdist(P,True); p=sheet(P,.7*c_,fine*(1-.8*un)*c_,wu=True,c=C(0,0,95),bone='hips',name='coat'); n=t.size
    a,b=fuzz(p,1,.8); paint(p,rel,LWOOL); p.col*=(1+.07*a+.10*b)[:,None]; p.col[n:]*=.35; p.rough=np.clip(.92+.04*b,.85,1); p.metal[:]=0; p.team[:]=0; p.mat='pad'; p.wfun=WB; add(p); i=np.linspace(0,P.shape[0]-1,300).astype(int)[:-1]; fr(P[i,-1],nrm(P[i,-1]-P[i,-10]),1.8,2,WB,'hips',LWOOL*.6,.09)
''')
rep("DARK=hexc('#241b16')","DARK=hexc('#241b16'); LWOOL=A(1.,.80,.645)*(lum(hexc('#97836f'))/lum(A(1.,.80,.645))) if True else 0")
fn('panel','''
def panel():
    """one blue cloth panel in front with the golden wing, one behind; braided border and long fringe, both from the sheet"""
    for back in(0,1):
        n='pb' if back else 'pf'; bx=(982,1086) if back else (242,336); yb=747 if back else 741; bot=(908-yb)*tuch.K; wt,wh=(10.9,12.2) if back else (9.9,10.9); u,v=grid(620,1700,-1,1); z=lerp(158. if back else PZ0,bot,v); wd=crv(z,[36,90,125,162],[wh,wt+.3,wt-.2,wt-.5]); d=u*wd; t=tof(d,z,1.2,back); fc=folds(t,z); fo=.10*fc+(.28*np.sin(u*7.5+1.2*np.sin(z*.05)+back)+.12*np.sin(u*17+z*.03)+.25)*sst(112,86,z)*sst(1.02,.72,np.abs(u)); base=.2*fc+1.15+.4*sst(121,126,z)
        P=body(t,z,base+fo); lu,lv=bdist(P); s_=(z-bot)/tuch.K; y=yb-1.5-s_; y0=488.; per=2*(690-y0); m=(690-y)%per; y=np.where(y<690,690-np.minimum(m,per-m),y); x=(bx[0]+bx[1])/2+u*(bx[1]-bx[0]-3)/2; rel,_,fine=tex(n)(x,y); raw=rel*tex.__globals__['TX'][n].med; bl=sst(1.02,1.30,raw[...,2]/np.maximum(raw[...,0],1e-3)); e=np.minimum(np.minimum(lu,lu[-1:]-lu)/c_,(lv[:,-1:]-lv)/c_); inb=sst(1.6,2.0,e); bl=np.maximum(bl*sst(1.1,1.7,e),inb); L=raw@A(.2126,.7152,.0722); L=np.clip(L/np.median(L[bl>.9]),.3,3.5)
        p=sheet(P,.45*c_,(fine*1.5+.10*(1-bl)*sst(.0,.2,e))*c_,c=C(0,0,100),bone='skirtB' if back else 'skirtF',name='panel'); d2=lambda a:np.r_[a.ravel(),a.ravel()]; a,b=fuzz(p,60+back,.7); w=np.sin(p.v[:,2]*1500)*np.sin(p.v[:,1]*1500); k=d2(bl); bo=BORD*np.clip(raw/np.median(raw[bl<.1],0),.25,2.6).reshape(-1,3).clip(0,3)*1.0; bo=np.r_[bo,bo]; p.col=lerp(bo,BLUE*(d2(L)**.9*(1+.06*a+.10*b+.05*w))[:,None],k[:,None]); p.col*=(1+.12*np.tanh(d2(fo)/.4))[:,None]; p.team=k.copy(); p.rough=.88+.04*b; p.metal[:]=0; p.mat='cloth'; p.wfun=wf=WB; add(p)
        s='skirtB' if back else 'skirtF'
        for j,l in((190,6.6),(170,6.2)): i=np.linspace(0,P.shape[0]-1,j).astype(int); fr(P[i,-2]-0*P[i,-2],nrm(P[i,-2]-P[i,-14]),l,63+back+j,wf,s,GOLD*.5,.17,'fransen',.05)
        if not back: emblem(P,u*wd,z,wf)
''')
rep("l=rg.uniform(.35,1.)*ln*c_","l=rg.uniform(.35 if jit>.1 else .86,1.)*ln*c_")
i=s.index("    a=np.asarray(Image.open('/root/w/n_tamrin.png')"); j=s.index('\n',i)
s=s[:i]+"""    a=np.asarray(Image.open('/root/w/bl/tamrin-modellblatt-b.png').convert('RGB').crop((258,206,322,314)).resize((512,864),3)).astype(float)/255; w=np.clip((a[...,0]-a[...,2]*1.02-.02)/.10,0,1); w=gaussian_filter(w,1.6); lb,n=label(w>.5); m=lb==np.argmax(np.r_[0,np.bincount(lb.ravel())[1:]]); from scipy.ndimage import binary_fill_holes,distance_transform_edt as edt"""+s[j:]
rep("s=8/.1223   # picture pixels per cm (8x crop)","s=8/tuch.K   # picture pixels per cm (8x crop)")
rep("dx=lerp(-3.6,5.9,u); zz=lerp(195-(412-97)*.1223+.3,195-(558-97)*.1223-.3,v); px=(dx+(266-232)*.1223)*s; py=(195-(412-97)*.1223-zz)*s;","dx=lerp(-6.6,7.4,u); zz=lerp((908-206)*tuch.K,(908-314)*tuch.K,v); px=(dx+(288-258)*tuch.K)*s; py=((908-206)*tuch.K-zz)*s;")
rep("Q=body(t,zz,.35+1.20+.5+.30)","Q=body(t,zz,.2*folds(t,zz)+1.15+.4+.32)")
rep("l=l/np.median(l[m])","l=l/np.median(l[m])")
# hood
fn('hood','''
def hood():
    """thick wool hood lying on the shoulders: rolled opening in a V at the throat, behind it a pointed pouch with a seam down its middle"""
    t,v=grid(1600,1000,-np.pi,np.pi,wrap=True); c,s=np.cos(t),np.sin(t); a=np.abs(t); bk=sst(1.35,2.5,a); fr_=sst(1.2,.0,a); as_=np.abs(s)
    kx=[0,.10,.20,.32,.44,.60,.80,1.]; R=crv(v,kx,[8.2,8.3,9.0,10.8,12.8,14.4,15.8,16.8]); Z=crv(v,kx,[160,166.0,171.6,173.2,171.2,167.8,164.0,161.6])
    end=156.0+15.5*np.clip(as_/.86,0,1.15)**1.12; Rb=crv(v,kx,[9.2,9.8,11.4,13.9,16.6,19.6,20.2,17.8])*(1-.05*as_); top=176.8-1.5*as_**2; Zb=np.where(v<.32,lerp(160.,top,np.clip(crv(v,[0,.10,.20,.27,.32],[0,.42,.86,.985,1.]),0,1)),lerp(top,end,crv(v,[.32,.44,.60,.80,1.],[0,.09,.36,.72,1.])))
    V=(8.4*np.clip(1-a/1.35,0,1)**1.05)*(1-.62*sst(.45,1,v)); r=lerp(R,Rb,bk); z=lerp(Z,Zb,bk)-V-1.0*sst(.7,1,v)*fr_; r=r*(1-.10*fr_)+.8*fr_*sst(.4,.0,v); P=C(-.6+r*.93*c,r*1.02*s,z)
    rel,big,fine=viewmix(t,z*0+100,P,('hf','hs','hb'),None,(.75,1.0)); d,f=P[...,1]*100,P[...,0]*100; y=ypx(SH_,z); wf=sst(1.2,.9,a); wb=sst(1.95,2.3,a); ws=1-wf-wb; L=[tex('hf')(SH_.cx[0]+d/tuch.K,y),tex('hs')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('hb')(SH_.cx[2]-d/tuch.K,y)]; rel=sum(q[0]*w[...,None] for q,w in zip(L,(wf,ws,wb))); big,fine=[sum(q[i]*w for q,w in zip(L,(wf,ws,wb))) for i in(1,2)]
    vis=sst(.14,.30,v); ro=.7*np.sin(2*np.pi*(v*3.2+.22*np.sin(2*t+.5)))*sst(.30,.45,v)*fr_; seam=np.exp(-((np.pi-a)*r/.35)**2)*sst(.24,.34,v); h=big*vis*sst(1.,.93,v)+ro-.45*seam; q=nrm((P-C(-.6,0,164))*A(1,1,.6)); P=P+q*(h*c_)[...,None]
    p=sheet(P,1.0*c_,fine*vis*c_,wu=True,c=C(-.6,0,160),bone='chest',name='hood'); a_,b_=fuzz(p,3,.8); rel=lerp(np.ones(3),rel,vis[...,None]); paint(p,rel,LWOOL*1.04); p.col*=(1+.07*a_+.10*b_)[:,None]; dk=np.r_[(.55*sst(.16,.02,v)+.35*seam).ravel(),0*v.ravel()+.5]; p.col*=(1-dk)[:,None]; p.rough=np.clip(.92+.04*b_,.85,1); p.metal[:]=0; p.team[:]=0; p.mat='pad'; add(p)
''')
# belts
rep("T0,T1=-.60,5.53","T0,T1=-.62,3.79"); rep("+1.25*under(body(t,z)[...,1]*100,z)*sst(0,.02,1.)+0*z","+1.25*under(body(t,z)[...,1]*100,z)+0*z")
# feathers
i=s.index("    w=crv(v,kx,[13.5,22.6"); 
E_=s[i:s.index("; r=(np.abs(c/q)**2.1",i)]
rep(E_,"    w=crv(v,kx,[13.0,20.6,27.4,33.4,38.6,41.0]); f=crv(v,kx,[12.0,14.8,17.0,18.2,19.0,19.4]); b=crv(v,kx,[13.5,16.6,18.4,19.2,19.6,19.9]); q=np.where(c>0,f,b)")
rep("zs=crv(v,kx,[168.5,167.8,162.5,151.,131.,121.]); zf=crv(v,kx,[165.5,161.5,155.,146.,132.,125.])","zs=crv(v,kx,[168.5,167.4,161.8,150.5,131.,121.]); zf=crv(v,kx,[165.5,162.5,157.,150.,140.,134.])")
rep("rows=[(.05,.29,18,3.8),(.18,.44,22,3.9),(.31,.59,25,4.0),(.44,.74,26,4.0),(.57,.89,26,4.1)]","rows=[(.03,.27,13,5.2),(.14,.43,16,5.6),(.29,.60,18,5.9),(.45,.77,19,6.1),(.61,.94,19,6.3)]")
rep("[0,.15,.45,.70,.86,.95,1],[.78,.92,1.,.88,.58,.28,.02]","[0,.15,.45,.74,.88,.955,.99,1],[.74,.88,1.,.97,.76,.46,.20,.03]")
rep("barb=np.sin((v*L-np.abs(u)*w*1.3)*7.)*sst(.12,.3,np.abs(u)); d=.30*np.exp(-np.abs(u*w)/.20)*sst(1,.85,v)+.010*barb","barb=np.sin((v*L-np.abs(u)*w*1.5)*5.+2*np.sin(v*9+seed))*sst(.10,.25,np.abs(u)); d=.26*np.exp(-np.abs(u*w)/.16)*sst(1,.80,v)+.022*barb")
rep("+.35*np.exp(-np.abs(u*w-.05)/.16)*sst(.2,.5,v)","+.45*np.exp(-np.abs(u*w-.03)/.12)*sst(.15,.4,v)*sst(.93,.8,v)-.13*barb")
open('tam.py','w').write(s)
