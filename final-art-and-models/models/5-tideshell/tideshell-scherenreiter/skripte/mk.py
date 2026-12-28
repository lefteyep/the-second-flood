s=open('/root/k/krabbe.py').read()
def r(a,b,n=1):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
r('LEGS=[58,86,114,143]','LEGS=[50,79,107,140]'); r('RX,RY,ZR,ZT=1.66,1.88,1.80,.62','RX,RY,ZR,ZT=1.27,.88,.74,.72')
r('**.72+.05*np.exp(-((x-1.2)/.3)**2)','**.60+.03*np.exp(-((x-.95)/.2)**2)')
r("H=d*[1.30,1.45,0]+[0,0,1.22]; L=(1.,1.06,1.06,.98)[i]; f=lambda r,z:H+d*r*L+[0,0,z]; return H,f(.80,.52),f(1.42,.22),f(1.70,-1.22),d",
  "H=d*[.96,.66,0]+[0,0,.58]; L=(1.,1.04,1.04,1.)[i]; f=lambda r,z:H+d*r*L+[0,0,z]; return H,f(.42,.20),f(.78,.06),f(.99,-.58),d")
r("[.24,.29,.31,.27],5","[.135,.155,.165,.145],5"); r("[.27,.30,.27,.22],4","[.145,.160,.148,.125],4"); r("[.215,.19,.115,.012],4","[.122,.108,.066,.007],4")
r("H+(K-H)*.5+[0,0,.07]","H+(K-H)*.5+[0,0,.03]"); r("(K+E)/2+[0,0,.10]","(K+E)/2+[0,0,.05]")
r("E-[0,0,-.03]-d*.05,E+d*.24-[0,0,.42],E+d*.30-[0,0,.95],T","E-[0,0,-.02]-d*.03,E+d*.13-[0,0,.18],E+d*.18-[0,0,.40],T")
r("(K,.235,'knee'+n),(E,.19,'foot'+n)","(K,.128,'knee'+n),(E,.106,'foot'+n)"); r("if (i+k)%2: o+=weed(K+(E-K)*.35-[0,0,.18],6,.48,'knee'+n,sd)","")
r("shell(p,.15,.007,seed,.05","shell(p,.11,.0045,seed,.05")
# Scheren
r("'R':(A(1.62,-2.22,1.34),A(1.94,-2.50,1.86),basis((.62,.78,.02),(-.50,.25,.83)),1.0)","'R':(A(1.22,-1.02,.80),A(1.30,-1.24,1.10),basis((.70,.70,.04),(-.40,.22,.88)),.50)")
r("'L':(A(1.84,1.86,1.32),A(2.02,2.12,1.84),basis((.62,-.70,.24),(-.50,-.15,.83)),.56)","'L':(A(1.24,.86,.62),A(1.42,1.02,.86),basis((.72,-.62,.24),(-.50,-.15,.83)),.23)")
r("k=1.0 if big else .56","k=CL[n][3]"); r("vx=.0125 if big else .0095","vx=.0072 if big else .0045")
r("S=A(1.22,s*.72,1.38); aR=(.36,.42,.40,.36) if big else (.21,.25,.24,.20)","S=A(.92,s*.50,.60); aR=(.20,.23,.22,.20) if big else (.115,.13,.125,.105)")
r("(S+E)/2-[0,0,.06]","(S+E)/2-[0,0,.03]"); r(".40*k+.04","(.40*k+.02)")
r("bk,170,.056","bk,85,.036"); r("bk,150,.056","bk,80,.036"); r(".075,.20-.012*a","(.040),.11-.006*a")
r("for a,(x,y) in enumerate(((-.55,-.25),(-.2,-.33),(.2,-.30))): o+=weed(T+R@A(x,y,-.52),8,.72,'claw'+n,80+a)","pass"); r("else: o+=weed(W-[0,0,.18],6,.45,'wrist'+n,90)","")
# Gesicht
r("b=A(1.42,s*.42,1.66); t=b+A(.20,s*.10,.60)","b=A(1.10,s*.17,.66); t=b+A(.16,s*.06,.20)")
r("[b-[.15,0,.05],b+[.10,s*.02,.16],t],[.12,.095,.085,.10]","[b-[.08,0,.02],b+[.08,s*.01,.05],t],[.065,.055,.050,.056]")
r("[t-[0,0,.05],t+[.02,0,.27]],lambda x:np.sqrt(np.maximum(1-(2*x-1)**2,.002))*.105","[t-[.02,0,.045],t+[.03,0,.105]],lambda x:np.sqrt(np.maximum(1-(2*x-1)**2,.002))*.066")
r("enumerate(((.13,1.38,.40),(.30,1.42,.44)))","enumerate(((.075,.52,.25),(.17,.55,.28)))")
r("[(1.42,s*y,z+.12),(1.64,s*(y+.02),z-.04),(1.66,s*(y-.02),z-l*.8)],[.10,.115,.10,.03]","[(1.02,s*y,z+.06),(1.17,s*(y+.01),z-.02),(1.19,s*(y-.02),z-l*.8)],[.055,.064,.052,.012]")
r("[(1.55,s*.16,1.66),(1.95,s*.32,1.86),(2.25,s*.62,1.66)],lambda x:.018*(1-x)+.004","[(1.12,s*.08,.66),(1.32,s*.15,.76),(1.46,s*.30,.66)],lambda x:.010*(1-x)+.002")
r("o+=weed((1.70,0,1.52),12,.62,'jaw',5,(1,0,0)); return o","return o")
# Leib
r("g=G((-1.65,-1.75,.50),(1.75,1.75,2.0),.0125); g.d=g.ell((0,0,1.60),(1.36,1.54,.86)); g.add(g.ell((.95,0,1.42),(.62,.80,.42)),.25)","g=G((-1.4,-1.05,.12),(1.5,1.05,.95),.0085); g.d=g.ell((0,0,.70),(1.12,.74,.36)); g.add(g.ell((.82,0,.62),(.42,.40,.20)),.12)")
r("d*[1.18,1.32,0]+[0,0,1.22],(.36,.36,.34)),.16","d*[.88,.60,0]+[0,0,.60],(.20,.20,.18)),.08"); r("d*[1.35,1.45,0]+[0,0,1.35],(.42,.42,.40)),.18","d*[.95,.95,0]+[0,0,.62],(.22,.22,.19)),.09")
r("g.Z-1.93","g.Z-.84"); r("(z<1.3)","(z<.55)"); r("np.sin(r*13)","np.sin(r*22)"); r(".035*np.clip(np.abs","(.018)*np.clip(np.abs")
r("-.16*sst(.86,1,r)**1.5+.02*np.sin(5*t+1)*r**5; P","-.10*sst(.86,1,r)**1.5+.012*np.sin(5*t+1)*r**5; P"); r("p=sheet(P,.095,disp=g","p=sheet(P,.06,disp=g")
a=s.index('def saddle():'); b=s.index('def face():'); s=s[:a]+'''
def topz(x,y):
    """Oberkante Panzer an (x,y), auch ausserhalb des Randes nach unten weiter"""
    r=np.sqrt((x/RX)**2+(y/RY)**2); return dome(x,y)-.10*sst(.86,1,np.minimum(r,1))**1.5
def straps():
    """zwei breite Lederriemen laengs ueber den Panzer, Naht, Nieten, um den Rand geschlagen"""
    o=[]
    for y0 in(-.36,.36):
        xe=RX*np.sqrt(1-(y0/RY)**2)*.985; x=xe*np.sin(np.linspace(-1,1,33)*np.pi/2); P=[(a,y0,topz(a,y0)+.018) for a in x]; P=[(-xe-.045,y0,ZR-.16),(-xe-.06,y0,ZR-.05)]+P[1:-1]+[(xe+.06,y0,ZR-.05),(xe+.045,y0,ZR-.16)]
        C=spline(np.asarray(P,float),700); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S_=np.array([0,1.,0]); N=np.cross(T,S_); w=np.linspace(-1,1,60); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
        W=.066*(1+.03*noise(np.stack([L*6,0*L,0*L+y0],-1),1,3)); h=.004*fbm(np.stack([np.repeat(L[:,None],60,1)*6,np.repeat(w[None],700,0),0*np.repeat(w[None],700,0)],-1),2,3,5)+.007*sst(.72,.80,np.abs(w))[None]*(1-sst(.93,1.,np.abs(w)))[None]
        Q=C[:,None]+S_*(W[:,None,None]*w[None,:,None])+N[:,None]*h[...,None]*1.; p=sheet(Q,.022,bone='hips',name='strap'); p.col=np.broadcast_to(LEA*1.5,p.v.shape).copy(); p.rough[:]=.62; p.mott(.4,9).wear(hexc('#8a6a46'),.6,5); o.append(p)
        for i in range(24,690,34):
            for t in(-.045,.045): o.append(iron(ball(C[i]+S_*t+N[i]*.006,.0115,9,bone='hips',name='rivet'),.2,hexc('#6b665e')))
    return o
def blanket():
    """Wolldecke quer ueber den Panzer, geschlossen unter dem Sattel, haengt ueber beide Flanken, zerrissener Saum, helle Borte"""
    nu,nv=int(560*q),int(900*q); u=np.linspace(0,1,nu)[:,None]; w=np.linspace(-1,1,nv)[None]; aw=np.abs(w); x=-.72+1.14*u; x=x+(x+.15)*.16*aw**2
    # Bogen quer: auf dem Panzer bis zum Rand, danach frei fallend
    ye=RY*np.sqrt(np.maximum(1-(x/RX)**2,.05)); a=np.minimum(aw/.62,1.); y=ye*np.sin(a*np.pi/2)*1.0; z=topz(x,np.minimum(y,ye*.999)); f=np.maximum(aw-.62,0)/.38
    rag=noise(np.concatenate([np.broadcast_to(u*26,(nu,nv))[...,None],np.zeros((nu,nv,1)),np.sign(w)[...,None]*np.ones((nu,1,1))*3],-1),1,7); fold=np.sin(u*2*np.pi*5.5+1.2*np.sin(u*7)+np.sign(w)*.8); fr=sst(.25,1,aw)
    y=y+.045+.05*f+fr*(.030*fold); z=z-f*(.40+.05*rag+.035*np.sin(u*9+w))*1.; x=x+.022*fr*np.cos(u*2*np.pi*5.5+1.2*np.sin(u*7)+np.sign(w)*.8)
    z=z+.030*(1-sst(.5,.75,aw))+.006*fbm(np.stack(np.broadcast_arrays(x,y*np.sign(w),0*x),-1),4,3,5); P=np.stack(np.broadcast_arrays(x,y*np.sign(w),z),-1); P=np.where(np.abs(P[...,1:2])<.05,P*[1,1,1],P)
    i=np.abs(w[0]).argsort()[:nv//8]; i.sort(); 
    P[:,i,1]=np.linspace(P[:,i[0],1],P[:,i[-1],1],len(i)).T; p=sheet(P,.014,bone='hips',name='blanket'); U,Wd=np.broadcast_arrays(u,aw); m=((np.abs(Wd-.925-.004*np.sin(U*60))<.014)).astype(float); he=np.zeros_like(m); L=lambda a_:np.r_[a_.ravel(),a_.ravel()]; return [cloth(p,L(m),L(he),21,.9)]
'''+s[b:]
a=s.index('Z0=ZR+ZT'); b=s.index('def build():'); s=s[:a]+'''Z0=ZR+ZT
def seat():
    """Ledersattel: Mulde, Wulst vorn und hinten"""
    x0=-.24; g=G((-.75,-.42,1.20),(.28,.42,1.85),.0075); X=g.X-x0; top=Z0+.10+.55*np.maximum(-X-.10,0)**1.5*2.2+.9*np.maximum(X-.10,0)**1.6; sh=np.maximum((np.abs(X)/.40)**2.6+(np.abs(g.Y)/.27)**2.6,1e-4)**.385-1
    dz=dome(g.X,g.Y)+.035; g.d=np.maximum(np.maximum(sh*.27,g.Z-top+.25*g.Y**2),dz-g.Z).astype(F); p=g.mesh(col=LEA*1.6,rough=.6,bone='hips',name='seat'); p.smooth(2); p.v=p.v+p.normals()*(.004*fbm(p.v,12,3,4))[:,None]; p.mott(.4,9).wear(hexc('#8a6a46'),.7,5); return [p]
'''+s[b:]
a=s.index('    o=body()+carapace()+saddle()'); b=s.index("if __name__=='__main__'"); s=s[:a]+'''    o=body()+carapace()+blanket()+straps()+face()+seat()
    for i in range(4): o+=leg(i,1)+leg(i,-1)
    return o+claw(True)+claw(False)
'''+s[b:]
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
# dunkler Rueckenpanzer: Stein mit Rissen, heller gebrochener Rand
r("p=shell(p,.26,.010,5,.12,ax=lambda v:nrm(v*[1,1,0])); return [p]","return [back(p)]")
a=s.index('def carapace():'); s=s[:a]+'''STONE=hexc('#4b4039'); OCH=hexc('#a5713d')
def back(p):
    p.smooth(1); v=p.v; N=p.normals(); n=len(v); R_=np.sqrt((v[:,0]/RX)**2+(v[:,1]/RY)**2); big=fbm(v,2.2,4,3); mid=fbm(v,9,4,5); fine=fbm(v,46,3,4)
    w=v+.10*np.stack([fbm(v,3.2,3,50+k) for k in range(3)],-1); rg=np.random.default_rng(4); sd=v[rg.permutation(n)[:26]]; d,_=cKDTree(sd).query(w,k=2,workers=-1); cr=(1-sst(.0,.022,d[:,1]-d[:,0]))*(noise(v,2.1,41)>-.35)
    w2=v+.05*np.stack([fbm(v,7,3,70+k) for k in range(3)],-1); sd=v[rg.permutation(n)[:240]]; d,_=cKDTree(sd).query(w2,k=2,workers=-1); c2=(1-sst(.0,.010,d[:,1]-d[:,0]))*(noise(v,3.3,47)>.05)
    ri=sst(.86,.97,R_+.05*mid+.02*noise(v,16,8)); st=np.abs(np.sin(R_*30+2.5*big)); h=.013*mid+.006*fine-.013*cr-.006*c2+.004*st**3*(1-ri)+.022*ri*np.clip(.5+noise(v,11,9),0,1)
    c=STONE*(1+.45*big+.45*mid+.30*fine)[:,None]; c=lerp(c,hexc('#6e6258'),(sst(.10,.45,mid+.5*fine)*.5)[:,None]); c=lerp(c,hexc('#2a221d'),(c2*.6)[:,None]); e=np.clip(cr*.8,0,1); c=lerp(c,OCH*(.55+.4*noise(v,30,3))[:,None],(e*.75)[:,None])
    c=lerp(c,lerp(SH*.85,OCH,np.clip(.35+.9*mid,0,1)[:,None])*(1+.3*fine)[:,None],(ri*.85)[:,None]); p.v=v+N*h[:,None]; p.col=np.clip(c,0,1); p.rough=np.clip(.66+.2*fine+.1*cr-.12*sst(.1,.5,big),.35,.95); p.metal=np.zeros(n); p.team=np.zeros(n); p.glow=np.zeros(n); return p
def knobs(p):
    """wenige grosse, stumpfe Hoecker auf dem Panzer, vorn und hinten, nicht unter Decke und Riemen"""
    o=[]; N=p.normals(); rg=np.random.default_rng(12); v=p.v; ok=np.flatnonzero((N[:,2]>.1)&((v[:,0]>.62)|(v[:,0]<-.88))&(np.abs(np.abs(v[:,1])-.36)>.12)); used=[]
    for i in rg.permutation(ok):
        if len(used)>=17: break
        if all(np.linalg.norm(v[i]-u)>.19 for u in used): used.append(v[i]); r_=rg.uniform(.026,.048); o.append(spike(v[i],N[i]+rg.normal(0,.12,3),r_,r_*rg.uniform(.9,1.5),'hips',len(used)))
    return o
'''+s[a:]
r("o=body()+carapace()+blanket()","c_=carapace(); o=body()+c_+knobs(c_[0])+blanket()")
# groessere Schere, dickere Beine
r("(-.40,.22,.88)),.50)","(-.40,.22,.88)),.60)"); r("A(1.22,-1.02,.80),A(1.30,-1.24,1.10)","A(1.16,-1.04,.78),A(1.20,-1.28,1.10)"); r("(-.50,-.15,.83)),.23)","(-.50,-.15,.83)),.27)")
r("[.135,.155,.165,.145],5","[.160,.185,.190,.165],5"); r("[.145,.160,.148,.125],4","[.166,.180,.168,.140],3"); r("[.122,.108,.066,.007],4","[.138,.124,.078,.007],3"); r("(.42,.20),f(.78,.06),f(.99,-.58)","(.44,.17),f(.84,.02),f(1.10,-.58)")
r("bk,85,.036","bk,60,.040"); r("bk,80,.036","bk,60,.040")
# Maul: zwei gebogene, spitze Kieferzangen, darunter Schnabel
a=s.index("        for k,(y,z,l) in enumerate(("); b=s.index("        o.append(tube([(1.12,s*.08"); s=s[:a]+'''        p=tube([(1.02,s*.17,.60),(1.19,s*.20,.52),(1.24,s*.15,.41),(1.22,s*.055,.33)],lambda t:.062*(1-t)**.6+.004,110,36,flat=1.15,bone='jaw',name='mouth'); p=shell(p,.10,.004,20+s,0,bumps=0); p.col=lerp(p.col,OCH*.6,(p.t*.7)[:,None]) if hasattr(p,'t') else p.col; o.append(p)
        for j in range(3): p=tube([(1.04,s*(.03+.045*j),.55),(1.14,s*(.035+.045*j),.50),(1.13,s*(.02+.03*j),.40+.015*j)],lambda t:.024*(1-t)**.5+.003,50,16,bone='jaw',name='mouth'); p.col=hexc('#4a3322')*(1+.4*noise(p.v,40))[:,None]; o.append(p)
'''+s[b:]
r("P=[(a,y0,topz(a,y0)+.018) for a in x]","P=[(a,y0,topz(a,y0)+.050-.020*(abs(a+.15)>.75)) for a in x]"); r("W=.066*","W=.074*")
r("z=z+.030*(1-sst(.5,.75,aw))","z=z+.036*(1-sst(.6,.8,aw))"); r("y=y+.045+.05*f+fr*(.030*fold)","y=y+.045+.05*f+sst(.42,1,aw)*(.050*fold)"); r("z=z-f*(.40+","z=z-f*(.27+"); r(".022*fr*np.cos",".034*fr*np.cos")
r("+.55*np.maximum(-X-.10,0)**1.5*2.2+.9*np.maximum(X-.10,0)**1.6","+.13*sst(.12,.36,-X)+.09*sst(.16,.36,X)"); r("top+.25*g.Y**2","top+.9*g.Y**2")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("A(1.16,-1.04,.78),A(1.20,-1.28,1.10)","A(1.12,-1.10,.70),A(1.14,-1.42,.93)"); r("(-.40,.22,.88)),.60)","(-.40,.22,.88)),.57)")
r("y=y+.045+.05*f+sst(.42,1,aw)*(.050*fold)","y=y+.045+.085*sst(.34,.60,aw)+.05*f+sst(.42,1,aw)*(.045*fold)")
r("H=d*[.96,.66,0]+[0,0,.58]","H=d*[.96,.66,0]+[0,0,.54]"); r("f(1.10,-.58)","f(1.10,-.54)")
r("return [cloth(p,L(m),L(he),21,.9)]","p=cloth(p,L(m),L(he),21,.9); p.col=p.col*.62; return [p]")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
# heller Rand nur unten am Panzer, ueber den Augen dunkler Stein
r("ri=sst(.86,.97,R_+.05*mid+.02*noise(v,16,8))","ri=sst(ZR+.10,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8))")
r("((v[:,0]>.62)|(v[:,0]<-.88))","((v[:,0]>.62)|(v[:,0]<-1.0))")
r("def shell(p,size=.30,relief=.014,seed=0,gold=.10","def shell(p,size=.30,relief=.014,seed=0,gold=0."); r("    if gold:","    if False:")
r("c=c*(1-.35*np.exp(-((d-r0*1.8)/(r0*.7))**2))[:,None]","c=c*(1-.10*np.exp(-((d-r0*1.8)/(r0*.7))**2))[:,None]"); r("r0=.020; b=np.exp(-(d/r0)**2); h=h+.013*b","r0=.013; b=np.exp(-(d/r0)**2)*(.35+.65*(noise(v[m],3.,5)>0))[_]; h=h+.009*b")
r("d,_=cKDTree(v[m]).query(v,workers=-1); r0","d,_=cKDTree(v[m]).query(v,workers=-1); _=_.astype(int); r0")
open('rkrab.py','w').write(s)
# ===== zweite Form, nach den Umrissen des Blatts gemessen (5,3 mm je Bildpunkt)
import re
s=open('rkrab.py').read()
def cut(a,b,new):
    global s; i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
r('LEGS=[50,79,107,140]','LEGS=[52,83,108,130]'); r('RX,RY,ZR,ZT=1.27,.88,.74,.72','RX,RY,ZR,ZT=1.27,1.00,.72,.74'); r('**.60+.03*','**.68+.03*')
cut('def legpts(i,s):','def leg(i,s):','''def legpts(i,s):
    H=A((.74,.22,-.36,-.84)[i],s*(.62,.78,.76,.58)[i],.56); T=A((1.12,.32,-.70,-1.46)[i],s*(1.20,1.66,1.74,1.38)[i],0.); D=T-H; D[2]=0; L=np.linalg.norm(D); d=D/L; f=lambda r,z:H*[1,1,0]+D*r+[0,0,z]; return H,f(.40,.73),f(.80,.60),T,d
''')
cut("    o.append(seg([H-d*.12","    for c,r,b in((K,","""    o.append(seg([H-d*.14,H+(K-H)*.5+[0,0,.03],K],[.150,.158,.150,.138],4,'hip'+n,sd,flat=.95)); o.append(seg([K-(E-K)*.06,(K+E)/2+[0,0,.05],E],[.142,.146,.130,.112],3,'knee'+n,sd+1,flat=.9,n=130))
    o.append(seg([E-d*.03+[0,0,.02],E+d*.13-[0,0,.13],E*[1,1,0]+(T-E)*[1,1,0]*.98+[0,0,.27]+d*.045,T],[.118,.098,.060,.026,.002],2,'foot'+n,sd+2,True,flat=.82,n=190))
""")
r("(K,.128,'knee'+n),(E,.106,'foot'+n)","(K,.118,'knee'+n),(E,.092,'foot'+n)")
r("x=t*rings+.10*np.sin(2*a+seed)+.05*np.sin(5*a)","x=t*rings+.10*np.sin(2*a+seed)+.13*np.abs(((a*7/6.2832+.13*seed)%1)*2-1)"); r("f=(p.t*rings+.10*np.sin(2*p.a+seed)+.05*np.sin(5*p.a))%1","f=(p.t*rings+.10*np.sin(2*p.a+seed)+.13*np.abs(((p.a*7/6.2832+.13*seed)%1)*2-1))%1"); r(".15*f**1.3-.15*sst",".20*f**1.3-.20*sst")
# Koerper schmaler, Panzer haengt ueber
r("(1.12,.74,.36)","(1.06,.70,.36)")
cut("def rim(t,r):","STONE=hexc",'''def rim(t,r):
    """zerrissener Rand aus ungleichen, spitz auslaufenden Platten"""
    t=np.asarray(t,float); n=27; w=t*n/(2*np.pi)+.33*np.sin(3*t+1)+.21*np.sin(7*t); i=np.floor(w); f=w-i; h=(np.sin(i%n*12.9898+4.1)*43758.5453)%1; back=.55+.45*(np.cos(t)<.2)
    tooth=np.minimum(f/.62,(1-f)/.38)**.8*(.5+.8*h)*back; return 1+sst(.80,1,r)*(.085*tooth-.030)+r**6*.02*noise(np.stack(np.broadcast_arrays(np.cos(t)*4,np.sin(t)*4,0*t),-1),1.4,2)
''')
r("-.10*sst(.86,1,r)**1.5+.012*np.sin(5*t+1)*r**5; P","-.05*sst(.90,1,r)**1.5+.03*sst(.78,.9,r)+.020*np.sin(5*t+1)*r**5; P"); r("-.10*sst(.86,1,np.minimum(r,1))**1.5","-.05*sst(.90,1,np.minimum(r,1))**1.5+.03*sst(.78,.9,np.minimum(r,1))")
i=s.index("    return o\n",s.index("def knobs(p):")); s=s[:i]+'''    for j,a in enumerate(np.linspace(.62,2*np.pi-.62,34)):       # Dornen am Rand, hinten groesser
        a+=.05*np.sin(j*5.1); bk=.5-.5*np.cos(a); q_=A(RX*np.cos(a)*.95,RY*np.sin(a)*.95,0); q_[2]=topz(q_[0],q_[1])+.02; o.append(spike(q_,A(np.cos(a),np.sin(a),.75),.020+.016*bk,.045+.065*bk*(.6+.4*np.sin(j*2.3)),'hips',60+j,.3))
'''+s[i:]
# Scheren: offene Sichel, zwei lange Spitzen
r("'R':(A(1.12,-1.10,.70),A(1.14,-1.42,.93),basis((.70,.70,.04),(-.40,.22,.88)),.57)","'R':(A(1.10,-1.12,.72),A(1.36,-1.40,1.00),basis((.70,.70,.03),(-.12,.12,1)),.57)")
r("'L':(A(1.24,.86,.62),A(1.42,1.02,.86),basis((.72,-.62,.24),(-.50,-.15,.83)),.27)","'L':(A(1.20,.74,.60),A(1.36,.86,.72),basis((.72,.70,.05),(-.12,-.12,1)),.25)")
i=s.index("    g=G(A(-1.0,-.68,-1.36)*k"); j=s.index("    for C_,cr,b_,sx in",i); s=s[:i]+'''    c_=.57; px=lambda Q:np.array([((x-85)/268*1.72-.57,0,(190-y)*.0053) for x,y,_ in Q])/c_*k; pr=lambda Q:np.array([q_[2] for q_ in Q])*.0053/c_*k; ip=lambda V_,m:np.interp(np.linspace(0,1,m),np.linspace(0,1,len(V_)),V_); NS=26
    lo=[(138,222,50),(168,258,48),(210,272,40),(255,280,28),(295,272,18),(336,235,.8)]; up=[(134,182,50),(146,138,49),(185,108,42),(235,95,29),(290,102,18),(354,147,.8)]
    def horn(Q):
        C=spline(px(Q),NS); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(px(Q),axis=0),axis=1)**.5)]; return C,np.interp(np.linspace(0,1,NS),d/d[-1],pr(Q))
    L,Lr=horn(lo); U,Ur=horn(up); tp=lambda C:(lambda v:sst(.62,.98,cKDTree(C).query(v)[1]/(NS-1.))); yk=1.28
    def finger(C,Cr,palm):
        m=Cr.max(); g=G(C.min(0)-[m*1.15,m*1.15,m*1.15],C.max(0)+[m*.6,m*1.15,m*1.15],vx); d=np.full(g.n,9,F)
        for a in range(NS-1): d=smin(d,g.cap(C[a],C[a+1],Cr[a],Cr[a+1]),.018*k)
        g.d=d
        if palm: g.add(g.ell(px([(150,212,0)])[0]-A(.02,0,0)*k,A(.62,.50,.62)*k),.10*k); g.add(g.cap(A(-.62,0,0)*k,A(-.1,0,-.05)*k,.34*k,.42*k),.12*k)
        return g
    p=finger(L,Lr,True).mesh(bone='claw'+n,name='claw'); p=shell(p,.20*k**.6,.026*k**.6,sd+2,0.,tip=tp(L),ax=(1,0,0)); p.v[:,1]*=.84; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); hand=p
    p=finger(U,Ur,False).mesh(bone='pinch'+n,name='claw'); p=shell(p,.20*k**.6,.026*k**.6,sd+3,0.,tip=tp(U),ax=(1,0,0)); p.v[:,1]*=.84; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); top=p
'''+s[j:]
r("teeth(C_[::2],cr[::2],13 if big else 9,.13*k**.7,b_,R,T,sd+sx,A(1.15,0,.08)*k)","teeth(C_,cr,12 if big else 8,.105*k**.7,b_,R,T,sd+sx,px([(268,190,0)])[0])")
r("i=int(34+150*k/(n-1))","i=int(48+128*k/(n-1))")
r("((v-T)@R)[:,0]<.9)&(N[:,2]>-.1)&((N@R)[:,0]<.45)","((v-T)@R)[:,0]<.55)&((N@R)[:,0]<.25)")
r("for a in range(7): u=U[1+a]; o.append(spike(T+R@(u+[0,0,Ur[1+a]*.94]),R@A(-.45,0,1),(.040),.11-.006*a","for a in range(8): u=U[4+2*a]; o.append(spike(T+R@(u+nrm(u-px([(250,190,0)])[0])*Ur[4+2*a]*.92),R@nrm(u-px([(268,190,0)])[0]),(.036),.085-.005*a")
# Augen auf kurzen Stielen, vor den Mundplatten
r("b=A(1.10,s*.17,.66); t=b+A(.16,s*.06,.20)","b=A(1.12,s*.19,.62); t=b+A(.24,s*.065,.20)"); r("[.065,.055,.050,.056]","[.080,.062,.050,.058]")
# Decke mit schweren Falten, Querriemen
r("(.045*fold)","(.075*fold)"); r(".034*fr*np.cos",".050*fr*np.cos"); r("(.27+.05*rag","(.30+.085*rag"); r("W=.074*","W=.088*"); r("for t in(-.045,.045)","for t in(-.058,.058)"); r("np.maximum(aw-.62,0)/.38","np.maximum(aw-.60,0)/.40"); r("aw/.62","aw/.60")
i=s.index("    return o\n",s.index("def straps():")); s=s[:i]+'''    for x0,dx in((.53,.10),(-.83,-.10)):       # breite Baender quer an beiden Kanten der Decke
        w=np.linspace(-1,1,41); ye=RY*np.sqrt(1-(x0/RX)**2); P=[]
        for a in w:
            y=ye*np.sin(np.clip(a/.86,-1,1)*np.pi/2); f=max(abs(a)-.86,0)/.14; P.append((x0+dx*abs(a)**2,y+np.sign(a)*(.055-.03*f),topz(x0,y*.999)+.060*(1-sst(.7,.86,abs(a)))+.02-f*.30))
        C=spline(np.asarray(P,float),700); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S_=np.array([1.,0,0]); S_=S_-T*(T@S_)[:,None]; S_=nrm(S_); N=np.cross(S_,T); w=np.linspace(-1,1,60); h=.007*sst(.72,.80,np.abs(w))*(1-sst(.93,1.,np.abs(w)))
        Q=C[:,None]+S_[:,None]*(.072*w)[None,:,None]+N[:,None]*h[None,:,None]; p=sheet(Q,.022,bone='hips',name='strap'); p.col=np.broadcast_to(LEA*1.5,p.v.shape).copy(); p.rough[:]=.62; p.mott(.4,9).wear(hexc('#8a6a46'),.6,5); o.append(p)
        for i in range(16,690,32):
            for t in(-.047,.047): o.append(iron(ball(C[i]+S_[i]*t+N[i]*.008,.0125,9,bone='hips',name='rivet'),.2,hexc('#6b665e')))
'''+s[i:]
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r('RX,RY,ZR,ZT=1.27,1.00','RX,RY,ZR,ZT=1.27,.95'); r("A(1.10,-1.12,.72),A(1.36,-1.40,1.00)","A(1.08,-1.10,.74),A(1.28,-1.43,1.10)"); r("(-.12,.12,1)),.57)","(-.12,.12,1)),.64)")
r("A(1.20,.74,.60),A(1.36,.86,.72)","A(1.18,.76,.62),A(1.34,.90,.84)"); r(".105*k**.7",".15*k")
r("f(.40,.73),f(.80,.60)","f(.40,.67),f(.78,.53)"); r("[.118,.098,.060,.026,.002]","[.128,.116,.078,.036,.002]"); r("-[0,0,.13],E*[1,1,0]","-[0,0,.11],E*[1,1,0]"); r("+[0,0,.27]+d*.045","+[0,0,.24]+d*.05")
r("ri=sst(ZR+.10,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8))","ri=np.maximum(sst(.90,.98,R_+.05*mid+.02*noise(v,16,8))*sst(1.0,.8,v[:,2]),sst(ZR+.06,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8)))")
r("(.085*tooth-.030)","(.105*tooth+.0)"); r("+.085*sst(.34,.60,aw)","+.055*sst(.34,.60,aw)")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("(.105*tooth+.0)","(.105*tooth*sst(.62,.78,np.abs(np.cos(t))))"); r("A(1.28,-1.43,1.10)","A(1.28,-1.45,1.06)")
r("12 if big else 8,.15*k","12 if big else 7,(.15 if big else .11)*k"); r("L,Lr=horn(lo); U,Ur=horn(up);","L,Lr=horn(lo); U,Ur=horn(up); Lr,Ur=(Lr,Ur) if big else (Lr*.80,Ur*.78);")
r("bumps=.6)); return o\ndef rim","bumps=.6)); o[-1].col*=.55; return o\ndef rim")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r('RX,RY,ZR,ZT=1.27,.95,.72,.74','RX,RY,ZR,ZT=1.27,.93,.60,.88'); r('**.68+.03*','**.56+.03*')
r("R@d,h*.8,h*1.5,bone","R@d,h*.95,h*.80,bone"); r("n):","n):") if False else None
r("12 if big else 7,(.15 if big else .11)*k","15 if big else 9,(.15 if big else .12)*k")
# Beine: ruhigere Ringe, letzte Spitze glattes Horn
r("p=shell(p,.15,.007,seed,.05" if "p=shell(p,.15,.007,seed,.05" in s else "p=shell(p,.11,.0045,seed,.05","p=shell(p,0 if tip else .13,.0035,seed,.05"); r(".10*np.sin(2*a+seed)+.13*np.abs(((a*7",".04*np.sin(2*a+seed)+.11*np.abs(((a*6"); r(".10*np.sin(2*p.a+seed)+.13*np.abs(((p.a*7",".04*np.sin(2*p.a+seed)+.11*np.abs(((p.a*6")
r("[.128,.116,.078,.036,.002],2,'foot'","[.140,.130,.092,.044,.002],1,'foot'"); r("bumps=.5,ax=nrm(np","bumps=0 if tip else .3,ax=nrm(np")
r("[.150,.158,.150,.138],4","[.156,.168,.160,.146],3"); r("H=A((.74,.22,-.36,-.84)[i],s*(.62,.78,.76,.58)[i],.56)","H=A((.74,.22,-.36,-.84)[i],s*(.62,.78,.76,.58)[i],.50)"); r("f(.40,.67),f(.78,.53)","f(.40,.62),f(.76,.50)")
# Decke: tiefe Falten schon ab der Flanke, ausgestellt
r("fr=sst(.25,1,aw)","fr=sst(.18,.85,aw)"); r("sst(.42,1,aw)*(.075*fold)","sst(.30,.8,aw)*(.030+.055*np.maximum(fold,-.35))"); r("np.sin(u*2*np.pi*5.5+","np.sin(u*2*np.pi*6.5+"); r("y=y+.045+","y=y+.045+.10*sst(.6,1,aw)+")
r("(.30+.085*rag","(.24+.085*rag")
# Querriemen nur an den Flanken, oben laeuft der Laengsriemen
r("        w=np.linspace(-1,1,41); ye=","        for sg in(1,-1):\n         w=np.linspace(.30,1,30)*sg; ye=")
i=s.index("; P=[]\n        for a in w:"); j=s.index("def ",i); blk=s[i:j]; k0=blk.index("    return o"); body=blk[:k0].replace("\n        ","\n         "); s=s[:i]+body+blk[k0:]+s[j:]
# Mundplatten und tiefere Augenstiele
r("        for j in range(3): p=tube([(1.04,","        p=tube([(1.06,s*.25,.70),(1.25,s*.18,.66),(1.33,s*.08,.56),(1.31,s*.012,.44)],[.085,.090,.062,.010],110,40,flat=1.25,bone='jaw',name='mouth'); p=shell(p,.12,.005,24+s,0,bumps=0); p.col=lerp(p.col,OCH*.8,.35); o.append(p)\n        for j in range(3): p=tube([(1.04,")
r("(1.19,s*.20,.52),(1.24,s*.15,.41),(1.22,s*.055,.33)","(1.22,s*.21,.48),(1.28,s*.16,.36),(1.25,s*.075,.28)"); r("b=A(1.12,s*.19,.62); t=b+A(.24,s*.065,.20)","b=A(1.12,s*.21,.66); t=b+A(.25,s*.055,.21)")
r("basis((.72,.70,.05),(-.12,-.12,1))","basis((.86,.48,.05),(-.12,-.08,1))")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("R@d,h*.95,h*.80,bone","R@d,h*.95,h*1.10,bone"); r("p.col=p.col*.62; return [p]","p.col=p.col*.50; return [p]")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
# 1 kleine Schere dick und offen
r("(Lr*.80,Ur*.78)","(Lr*1.02,Ur*1.0)"); r("(-.12,-.08,1)),.25)","(-.12,-.08,1)),.33)"); r("basis((.86,.48,.05)","basis((.74,.67,.05)"); r("A(1.18,.76,.62),A(1.34,.90,.84)","A(1.16,.80,.60),A(1.32,.98,.86)")
# 2 Zaehne: breite Dreiecke
r("15 if big else 9,(.15 if big else .12)*k","12 if big else 8,(.20 if big else .19)*k"); r("R@d,h*.95,h*1.10,bone","R@d,h*.80,h*1.30,bone")
# 4 dunkle Randplatten
r("*sst(1.0,.8,v[:,2]),sst(ZR+.06,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8)))","*sst(1.0,.8,v[:,2])*.55,.25*sst(ZR+.06,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8)))")
i=s.index("    for j,a in enumerate(np.linspace(.62,2*np.pi-.62,34)):"); s=s[:i]+'''    AN=np.r_[np.linspace(-.62,.62,9),np.linspace(np.pi-.95,np.pi+.95,15)]; R2=np.random.default_rng(77)
    for lay in(0,1):
        for j,a0 in enumerate(AN):          # gebrochene Platten, Basalt mit Ockerkante, zwei Lagen
            if lay==0 and abs(a0)<.2: continue
            a=a0+R2.normal(0,.03)+lay*.055; hin=abs(a0)>1.5; d=nrm(A(np.cos(a)/RX,np.sin(a)/RY,0)); e=A(RX*np.cos(a),RY*np.sin(a),0); f0=.80-.10*lay; b0=e*f0; b0[2]=topz(b0[0],b0[1])-.01; b1=e*(.97-.09*lay); b1[2]=topz(b1[0],b1[1])+.035; L_=R2.uniform(.10,.19)*(1.25 if hin else .8)*(1-.25*lay); b2=b1+d*L_-[0,0,L_*.30]; w=R2.uniform(.115,.165)*(1-.12*lay)
            p=tube([b0,b1,b2],lambda t:w*(1-np.clip((t-.45)/.55,0,1)**2.2*.93)*(.75+.25*sst(0,.3,t)),90,44,flat=.30,up=A(0,0,1.),bone='hips',name='plate2'); T=p.t.copy(); p=back(p); v=p.v; ed=np.clip(sst(.72,.98,T+.10*noise(v,14,j))+.35*np.clip(fbm(v,20,3,9),0,1),0,1); p.col=lerp(STONE*(.8+.5*fbm(v,9,3,j))[:,None],OCH*(.9+.35*noise(v,24,3))[:,None],(ed*.8)[:,None]); p.v=v+p.normals()*(.008*fbm(v,16,3,j+3))[:,None]; o.append(p)
            if hin and lay==0: o.append(spike(b1+[0,0,w*.25],d*.8+A(0,0,.8),.030,R2.uniform(.07,.13),'hips',200+j,.35))
'''+s[i:]
# 5 Decke: schwere ungleiche Falten, Loecher am Saum
r("fold=np.sin(u*2*np.pi*6.5+1.2*np.sin(u*7)+np.sign(w)*.8)","fold=np.sin(u*2*np.pi*4.3+2.3*np.sin(u*6.1+np.sign(w))+np.sign(w)*.8)*(.75+.45*np.sin(u*11+2*np.sign(w)))+.35*np.sin(u*31+3*np.sin(u*9)+w*2)")
r("return [cloth(p,L(m),L(he),21,.9)]","return [p]") if "return [cloth(p,L(m),L(he),21,.9)]" in s else None
r("p.col=p.col*.50; return [p]","p.col=p.col*.50; return [holes(p,L(sst(.72,.90,Wd)*(1-sst(.985,1.,Wd))),19)]")
i=s.index("def blanket():"); s=s[:i]+'''def holes(p,we,seed,f=17.,th=.52):
    """ausgerissene Loecher: Flaechen fallen weg, wo das Rauschen (nur aus y,z) hoch und das Gewicht we gross ist"""
    q_=p.v*[.55,.55,1]; n=noise(q_,f,seed)+.35*noise(q_,f*2.7,seed+4); k=n>th+(1-we)*3; rim_=sst(th-.35,th,n-(1-we)*3); p.col=p.col*(1-.45*rim_)[:,None]; p.f=p.f[~k[p.f].any(1)]; return p
'''+s[i:]
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
i=s.index("    AN=np.r_["); j=s.index("    for j,a in enumerate(np.linspace(.62,2*np.pi-.62,34)):",i)
s=s[:i]+'''    AN=np.r_[-.70,-.50,-.32,.32,.50,.70,np.linspace(np.pi-.92,np.pi+.92,11)]; R2=np.random.default_rng(77); nu,nv=int(110*q),int(90*q)
    for lay in(1,0):
        for j,a0 in enumerate(AN):          # breite gebrochene Schindelplatten, Basalt mit Ockerkante, zwei Lagen
            hin=abs(a0)>1.5; a=a0+R2.normal(0,.02)+lay*.085; dw=R2.uniform(.115,.145)*(1.15 if hin else .85); u=np.linspace(-1,1,nu)[:,None]; t=np.linspace(0,1,nv)[None]; L_=R2.uniform(.90,1.10)*(1.10 if hin else 1.02)-.17*lay; f0=.70-.12*lay; pk=R2.uniform(-.35,.35)
            ed=1-.10*np.abs(u-pk)**1.5-.035*np.abs(noise(np.stack([u*5+j*3.1,0*u,0*u],-1),1.,lay+5)); f=f0+(L_*ed-f0)*t; th=a+dw*u*(1-.10*t**3); X=RX*f*np.cos(th); Y=RY*f*np.sin(th); fo=np.maximum(f-1,0); Z=topz(X,Y)+.016+.012*(1-lay)+.050*t**2*(1-.5*u**2)+.022*(1-u**2)-fo*.75; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)
            p=sheet(P,.034,wu=True,edge=.02,bone='hips',name='plate2',c=(0,0,0)); T=np.broadcast_to(t,P.shape[:2]).ravel(); T=np.r_[T,T]; U=np.broadcast_to(np.abs(u),P.shape[:2]).ravel(); U=np.r_[U,U]
            if len(T)!=len(p.v): T=np.resize(T,len(p.v)); U=np.resize(U,len(p.v))
            p=back(p); v=p.v; ew=np.clip(sst(.80,.99,T+.09*noise(v,14,j))+.55*sst(.86,1,U)*T+.25*np.clip(fbm(v,20,3,9),0,1),0,1); p.col=np.clip(lerp(STONE*(.85+.6*fbm(v,9,3,j)+.3*fbm(v,40,2,j))[:,None],lerp(OCH,SH*.8,.45)*(.9+.4*noise(v,24,3))[:,None],(ew*.75)[:,None]),0,1); o.append(p)
            if hin and lay==0:
                e=A(RX*.86*np.cos(a),RY*.86*np.sin(a),0); e[2]=topz(e[0],e[1])+.05; o.append(spike(e,A(np.cos(a),np.sin(a),1.),.034,R2.uniform(.08,.14),'hips',200+j,.35))
'''+s[j:]
r(".055*np.maximum(fold,-.35)",".075*np.maximum(fold,-.35)")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("return 1+sst(.80,1,r)*(.105*tooth","return 1-.05*sst(.8,1,r)+sst(.80,1,r)*(.0*tooth"); r("STONE=hexc('#4b4039')","STONE=hexc('#3c3431')"); r("p=back(p); v=p.v; ew=","p=back(p,0.); v=p.v; ew="); r("def back(p):","def back(p,rk=.35):"); r("(ri*.85)[:,None]","(ri*rk)[:,None]")
r("Z=topz(X,Y)+.016+.012*(1-lay)+.050*t**2*(1-.5*u**2)","Z=topz(X,Y)-.03+.070*sst(0,.35,t)+.016*(1-lay)+.055*t**2*(1-.5*u**2)")
r("(1.10 if hin else 1.02)-.17*lay","(1.13 if hin else 1.07)-.20*lay")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("np.linspace(np.pi-.92,np.pi+.92,11)","np.linspace(np.pi-.66,np.pi+.66,8)"); r("f0=.70-.12*lay","f0=.83-.05*lay"); r("dw=R2.uniform(.115,.145)","dw=R2.uniform(.125,.155)")
i=s.index("            if len(T)!=len(p.v)"); j=s.index("            p=back(p,0.)",i); s=s[:i]+"            rr=np.sqrt((p.v[:,0]/RX)**2+(p.v[:,1]/RY)**2); T=np.clip((rr-f0)/(L_-f0),0,1); U=np.clip(np.abs((np.arctan2(p.v[:,1]/RY,p.v[:,0]/RX)-a+np.pi)%(2*np.pi)-np.pi)/dw,0,1)\n"+s[j:]
r("Z=topz(X,Y)-.03+.070*sst(0,.35,t)","Z=topz(X,Y)-.045+.080*sst(0,.40,t)")
open('rkrab.py','w').write(s)
s=open('rkrab.py').read()
r("p=back(p,0.); v=p.v; ew=","v0=p.v.copy(); p=back(p,0.); p.v=v0+(p.v-v0)*.28; v=p.v; ew=")
open('rkrab.py','w').write(s)
