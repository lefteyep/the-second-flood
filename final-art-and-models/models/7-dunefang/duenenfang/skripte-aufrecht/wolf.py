"""Blade wolf (sheet 25): body and pose of the hyena warrior, wolf head after Rauk (rk/rauk.py), layered iron shoulder with tusks, torn strips in gold, red and violet, old curved sabre.
V=1.25 python3 wolf.py [parts]"""
import os,sys,pickle; os.environ.setdefault('FIG','wolf'); sys.path.append('/root/dune/rk')
from fell import *; import hyaene as H0; from tuch import *; from hyaene import J,GRIP,SHAFT,body_sd,feet,hands; from werfer import straps,belt
import rauk as RK, sdr as SR
H0.TAN=hexc('#8f8072'); H0.TAN2=hexc('#584b42'); H0.SPOT=hexc('#40362f'); H0.MANE=hexc('#6a5d53'); HELL=hexc('#b3a290'); DUNK=hexc('#40352e')
def furcol(P):      # no spots: grey brown, dark and light bands of hair, lighter inside and on the shins
    c=lerp1(H0.TAN,H0.TAN2,np.clip(.45+1.2*fbm(P*[1,1,.6],.022,4,7),0,1)); c=lerp1(c,DUNK,np.clip(noise(P*[1,1,.5],.06,8)*1.3-.25,0,.8)); r=ZB-P[:,2]; return lerp1(c,HELL,.35*sst(560,680,r)+.25*np.clip(noise(P,.09,9),0,1))
H0.furcol=furcol
def keep(P):
    r=ZB-P[:,2]; k=(r<733)&~((r>378)&(r<430)&(np.abs(P[:,1])<100))
    for a_,b_,t0 in((J['foreR'],J['handR'],.16),(J['foreL'],J['handL'],.34)): d=b_-a_; t=(P-a_)@d/(d@d); k&=~((t>t0)&(np.linalg.norm(P-a_-np.clip(t,0,1.2)[:,None]*d,axis=1)<52))
    return k
H0.fur_keep=keep; body=H0.body
def fur(): P=H0.fur(); return P
# ---------- head: Rauk's wolf head, set on this neck (his pixels -> ours)
M_=.71*SR.K/K; QR=np.array([SR.SX-612.,0,SR.FL-214.]); QW=pc(700,0,146)
def her(v): return (v/SR.K-QR)*M_+QW          # his metres -> our pixels
def hin(P): return (P-QW)/M_+QR               # our pixels -> his pixels
def _kopf():
    p=RK.head_col(RK.head_sd(V*.5).mesh('head','head',RK.SKIN,1,1,rough=.8)); return p
def head():
    p=_kopf(); q=p.v/SR.K; g_=p.col.mean(1); hell=np.clip(p.col*A(2.1,2.15,2.3),.003,.6); dk=(g_<.012)[:,None]; r=SR.FL-q[:,2]; px=SR.SX-q[:,0]; red=(p.col[:,0]>2.2*p.col[:,1])[:,None]; c=np.where(dk|red,p.col*1.1,hell); p.v=her(p.v)*K; p.col=np.clip(c,.003,1); p.name='kopf'; return [p]
def face():
    P=[]
    for p in RK.bits(): p.v=her(p.v)*K; p.name={'eye':'auge','tooth':'zahn','tongue':'zunge'}[p.name]; P.append(p)
    return P
def _haar(P):       # length of the coat on the head in his pixels; 0 = bare
    x,y,z=P.T; p=SR.SX-x; r=SR.FL-z; ay=np.abs(y); L=np.interp(p,[520,535,549,560,585,605,640,668],[2.4,3.6,6.,11.,19,30,42,46]); q=np.clip((p-522)/55,0,1.6); zm=lerp(259,243,q); mouth=(np.abs(r-zm)<lerp(17,12.5,np.clip(q,0,1)))&(p<590)&(ay<28); eye=np.hypot((p-556)/1.5,np.hypot(ay-19.5,r-207.))<12; nose=((p-511)/15)**2+(y/17)**2+((r-230)/14.5)**2<1; ear=(r<176)&(ay>17)
    L=np.where(ear,np.where(p<594-.0*r,0,np.interp(r,[118,150,176],[4.,6.,13.])),L); L=np.where((r>270)&(p<585),np.interp(p,[540,585],[4,16]),L); return np.where(mouth|eye|nose,0,L)
def _fl(P,N):
    Q=hin(P); x,y,z=Q.T; p=SR.SX-x; r=SR.FL-z; s=sst(6,40,np.abs(y))*np.sign(y); o=np.stack([-1.+0*x,s*(.55-.25*sst(205,235,r)),.35*sst(214,196,r)*(p<600)-1.0*sst(205,240,r)-.1],-1); ear=(r<171)&(np.abs(y)>17); return np.where(ear[:,None],A(-.12,0,1.),o)
def _col(P): Q=hin(P); r=SR.FL-Q[:,2]; m=RK.mask_(Q); br=sst(9,3,np.abs(Q[:,1]))*sst(236,224,r); return lerp1(lerp1(hexc('#5a4e45'),hexc('#7d6e61'),np.clip(.5+noise(Q,.06,5),0,1)),hexc('#b5a592'),np.clip(m*.85,0,1))*(1-.40*br)[:,None]
def headfur():
    m=RK.head_sd(1.7).mesh('kopf','head'); m.v=her(m.v)*K; m.name='kopf'
    out=[coat(m,int(120000/V),_fl,lambda P:_haar(hin(P))*M_*1.0,lambda P:np.interp(_haar(hin(P)),[2,8,30],[.26,.42,.85])*V**.3,lambda P:np.interp(_haar(hin(P)),[2,8,30],[.09,.16,.24]),_col,21,lambda P:_haar(hin(P))>1.5,'head',name='fell',curl=.10)]
    def kr(P): Q=hin(P); p=SR.SX-Q[:,0]; r=SR.FL-Q[:,2]; return (p>592)&(r>np.interp(p,[592,640],[222,190]))&(np.abs(Q[:,1])>8)
    out.append(coat(m,int(9000/V**.5),lambda P,N:np.stack([-.95+0*P[:,0],np.sign(P[:,1])*.35,-.75+0*P[:,0]],-1),lambda P:np.interp(SR.SX-hin(P)[:,0],[592,640],[20,38]),1.0*V**.2,.30,lambda P:_col(P)*1.1,22,kr,'head',name='krause',curl=.16)); return out
def mane():          # rough ruff from the nape to the shoulders instead of a crest
    P=H0.mane(); o,up,L,k,c=P[0].tuft; m=(X0-o[:,0])>712; o,up,L=o[m],up[m],L[m]; P[0].tuft=(o,nrm(up+A(-.55,0,-.1)),L*.80,k,lerp1(np.broadcast_to(H0.MANE,(len(o),3)),DUNK,np.random.default_rng(3).uniform(0,.8,len(o))))
    P[0].v=P[0].v[:0+18*0] if 0 else P[0].v
    for p in P:      # hairs before the ears go
        n=18 if len(p.v)%18==0 else 0; v=p.v.reshape(-1,18,3); kp=(X0-v[:,0,0]/K)>712; p.f=grid_f(6,3,False,True) if 0 else p.f; fk=kp[p.f[:,0]//18]; new=np.cumsum(np.repeat(kp,18))-1; p.f=new[p.f[fk]]; kk=np.repeat(kp,18)
        for a in('v','col','rough','metal','team','glow'):
            x=getattr(p,a); setattr(p,a,x[kk] if np.ndim(x) and len(x)==len(kk) else x)
    P=[p for p in P if len(p.v)]
    return P
def tail():
    P=H0.tail()
    for p in P:
        if p.name=='quaste': p.col=p.col*A(1.15,1.2,1.3)
    return P
scarf=H0.scarf
def shoulder():
    """three overlapping iron plates on the sword arm, forged edges, rivets, two tusks, crossed bone splinters on top"""
    b=body_sd(2.6,False,34.); s_=J['armR']; c=s_+A(-4,-4,-6); lo,hi=c-A(80,80,72),c+A(80,66,78); g=S3(lo,hi,V*.6); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=map_coordinates(gaussian_filter(np.minimum(b.d,40),2.6),((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n); P=[]; rs=ZB-s_[2]
    for i,(off,r1,y0) in enumerate(((21.,rs-12,-52),(15.5,rs+22,-66),(10.,rs+54,-78))):
        h=S3(lo,hi,V*.6); h.d=(np.abs(d-F(off))-F(2.6)).astype(F); r0=r1-46
        def m(P_,r1=r1,r0=r0,y0=y0,i=i): r=ZB-P_[:,2]; rg=2.4*noise(P_,.09,i)+1.2*noise(P_,.3,i+3); an=(P_[:,0]-c[0])/60; e=np.maximum(np.maximum(r-(r1+7*an**2)+rg,P_[:,1]-y0-12*(i==0)+rg),r0-r-(60 if i==0 else 0)); return np.maximum(e,np.abs(P_[:,0]-c[0])-58+rg)*.7
        h.cut(m); h.band(lambda P_,i=i,r1=r1:1.9*np.exp(-((ZB-P_[:,2]-(r1+7*((P_[:,0]-c[0])/60)**2)+5)/2.4)**2)+1.6*noise(P_,.05,i+5)+.7*noise(P_,.16,i+8),7); pl=rusty(h.mesh('platte','armR',(.1,)*3,1,1),31+i,base=hexc('#3f3b38'),amt=1.3,pit=.8,mehr=-.40); k=np.clip(pl.curv(3)*2.2,0,1); pl.col=lerp(pl.col,hexc('#85807a'),(k*.45)[:,None]); P.append(pl)
        for x in np.linspace(-44,44,6):
            q=A(c[0]+x,y0-60,ZB-(r1+7*(x/60)**2-11))
            for _ in range(60): q=q-nrm(A(.2*x/44,-1,.25))*np.clip(float(b.at(q[None])[0])-off-3,-5,5)*.7
            P.append(rusty(ball(q,2.9,'armR',(.1,)*3,'niete',12),50+i))
    def auf(q,o):
        q=np.array(q,float)
        for _ in range(16): q=q+b.grad(q)*np.clip(o-b.at(q),0,6)[:,None]*.8
        return q
    for i,(x,ln) in enumerate(((50,78),(-52,66))):      # tusks hanging before and behind the plates
        sg=np.sign(x); q=auf([c+A(x*.72,-34,34),c+A(x*1.02,-44,16),c+A(x*1.16,-50,-10),c+A(x*1.02,-54,-36),c+A(x*.74,-56,-ln+14)],24); cc=spline(q,60); P.append(tusk(q,11.5,'armR',190,48,40+i,False)); [P.append(cord(cc[k],cc[k+1]-cc[k-1],10.5,'armR',5,1.6,11,k+i)) for k in(6,14)]
    t=auf([c+A(0,-22,60)],26)[0]
    for i,(u,l) in enumerate((((.75,-.62,.10),34),((.70,.66,-.10),30))): u=nrm(A(*u)); q=[t-u*l+A(0,0,-4),t-u*l*.3+A(0,0,3+i*4),t+u*l*.3+A(0,0,3+i*4),t+u*l+A(0,0,-3)]; P.append(tusk(q,6.2,'armR',120,36,44+i,True))
    P.append(cord(t+A(0,0,4),A(1,0,0),9.,'armR',4,1.7,9,48)); return P
def skirt():
    g=body_sd(2.6,False,34.,False); b=body_sd(2.6,False,34.); ro,vi=hexc('#6a251d'),hexc('#452029'); rg=np.random.default_rng(5); S=[]; F_=[GOLD,ro,vi,ro]
    for i,a in enumerate(np.linspace(-np.pi,np.pi,15)[:-1]):
        for j,(o,l0) in enumerate(((7,590),(14,520))):
            k=(i*3+j*2+i//3)%4; x=a+j*.22; r1=l0+rg.uniform(-34,44)+(60 if abs(x)<.25 or abs(abs(x)-np.pi)<.3 else 0)*(j==0); S.append(fetzen(g,b,x,.27 if j else .31,402,min(r1,684),o,(12+16*abs(np.sin(x)))*(1.2 if j else 1.),70+i*2+j,'skirtF' if np.cos(x)>0 else 'skirtB',F_[k],1. if k==0 else 0.,nu=130,nv=70))
    for x,w,r1,tm in((.75,.5,458,1),(-1.0,.5,448,1),(2.2,.5,462,1),(-2.4,.5,458,1)): S.append(fetzen(g,b,x,w,392,r1,20,16,120+int(x*10),'skirtF' if np.cos(x)>0 else 'skirtB',GOLD,1.))
    return S
def wraps():
    P=[p for p in H0.wraps() if p.name=='binde']; return P
def sabre():
    """old curved sabre: worn leather grip, bronze guard, dark pitted blade with a notched, bare edge"""
    d=SHAFT; P=[]; W=nrm(np.cross(d,np.cross(A(0,0,-1),d))); T=np.cross(d,W); at=lambda t,w=0.:GRIP+d*t+W*w; P.append(leather(holz(at(-46),at(30),8.2,'itemR',3),31)); P[-1].name='griff'
    cyl=S3(at(0)-60,at(0)+60,2.); cyl.cap(at(-46),at(30),8.6,8.6,1); P.append(sleeve(cyl,[at(-38),at(-5),at(26)],8.5,1.4,.3,51,bone='itemR',name='griff',cols=(hexc('#4d3222'),hexc('#38251b')),nu=240,nv=200,th=2.,r0=22,fold=.3,rough=.75))
    P+=[ring3([at(-62),at(-52),at(-44)],10.5,'itemR',5),ring3([at(28),at(33),at(38)],12.,'itemR',6)]; g=S3(at(34)-34,at(34)+34,V*.45,m=5); g.ell(at(34),(25,17,3.6),1,np.stack([W,T,d],1)); g.ell(at(34),(20,12.5,5.2),1.5,np.stack([W,T,d],1)); P.append(bronze(g.mesh('scheibe','itemR',(.2,)*3,1,1),7))
    n=int(420/V**.5); m=int(46/V**.5)+5; t=np.linspace(0,1,n); L=292.; bow=-15*np.sin(np.pi*t*.9)+58*t**2.6; wd=np.interp(t,[0,.08,.45,.72,.9,1],[10.5,11.5,13.5,14.5,9.,.6]); s=np.linspace(-1,1,m); rg=np.random.default_rng(9); nick=np.zeros(n)
    for c_,w_,h_ in zip(rg.uniform(.08,.93,13),rg.uniform(.004,.012,13),rg.uniform(1.6,5.5,13)): nick=np.maximum(nick,h_*np.clip(1-np.abs(t-c_)/w_,0,1))
    C=np.array([at(36+L*x-10*x**3,b_) for x,b_ in zip(t,bow)]); tg=nrm(np.gradient(C,axis=0)); wv=nrm(np.cross(np.cross(tg,W[None]),tg)); hi=wd-nick; lo_=-wd*(1+.05*np.sin(t*40)); X=(lo_[:,None]+(hi-lo_)[:,None]*(s+1)/2); th=3.6*np.interp(s,[-1,-.92,-.6,.1,.75,1],[.35,.9,1.,.95,.45,.05])[None]*np.interp(t,[0,.7,1],[1.,.75,.12])[:,None]; fl=-1.0*np.exp(-((s[None]+.45)/.13)**2)*sst(.86,.76,t)[:,None]
    V_=np.concatenate([(C[:,None]+wv[:,None]*X[...,None]+T*(sg*(th+fl))[...,None]).reshape(-1,3) for sg in(1,-1)]); f=grid_f(n,m); N_=n*m; i=np.arange(n-1)*m; j=np.arange(m-1); rand=np.concatenate([np.stack([i,i+m,i+m+N_,i+N_],1),np.stack([i+m-1,i+m-1+N_,i+2*m-1+N_,i+2*m-1],1),np.stack([j,j+N_,j+1+N_,j+1],1),np.stack([(n-1)*m+j,(n-1)*m+j+1,(n-1)*m+j+1+N_,(n-1)*m+j+N_],1)]); gr=np.concatenate([f,f[:,::-1]+N_]); ed={(x,y) for k_ in range(4) for x,y in zip(gr[:,k_],gr[:,(k_+1)%4])}
    rand=np.array([r_[::-1] if any((r_[k_],r_[(k_+1)%4]) in ed for k_ in range(4)) else r_ for r_ in rand]); p=Part(V_*K,np.concatenate([gr,rand]),(.1,)*3,bone='itemR',name='klinge').orient()
    p=rusty(p,61,base=hexc('#4b4845'),amt=1.3,pit=.35,mehr=-.42); ss=np.tile(np.tile(s,n),2); k=sst(.62,.86,ss)*np.clip(.75+.8*noise(p.v/K,.12,4),0,1); p.col=lerp(p.col,hexc('#96918a'),(k*.75)[:,None]); p.metal=np.clip(p.metal+.5*k,0,1); p.rough=np.clip(p.rough-.25*k,.28,1); P.append(p); return P
GROUPS=dict(body=body,scarf=scarf,straps=straps,belt=belt,skirt=skirt,shoulder=shoulder,fur=fur,head=head,face=face,headfur=headfur,mane=mane,tail=tail,feet=feet,hands=hands,wraps=wraps,sabre=sabre)
def load(which=None): return [p for k in(which or GROUPS) for p in pickle.load(open(f'cache/wolf_{k}.pkl','rb'))]
if __name__=='__main__': baue(sys.modules['__main__'])
