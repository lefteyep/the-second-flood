"""Salt caller (sheet 26): pose and body of the hyena warrior, pale skull-like face, salt crystals on the nape, shoulder cape with long tatters, green bronze plates,
dark strips with golden flaps, long staff with a rusty spear and crescent.   V=1.25 python3 rufer.py [parts]"""
import os,sys,pickle; os.environ['FIG']='rufer'
from fell import *; import hyaene as H0; from tuch import *; from hyaene import J,body_sd,head,face,headfur,feet,hands
H0.TAN=hexc('#93705a'); H0.TAN2=hexc('#5f4638'); H0.SPOT=hexc('#2a1e18'); H0.MANE=hexc('#4a382e'); GRIP=H0.GRIP; SHAFT=H0.SHAFT=nrm(A(-.33,-.10,.94)); LEIN=hexc('#9c8168')
_hc=H0.headcol
def headcol(q,N):      # bone-pale paint over brow, cheeks and nose bridge, dark round eyes and lips
    c,nose,muz=_hc(q,N); px=X0-q[:,0]; r=ZB-q[:,2]; ay=np.abs(q[:,1]); w=noise(q,.12,61)*7+noise(q,.5,62)*2.5; m=sst(684,664,px+w)*sst(170,156,r+w*.4)*(1-nose); eye=np.exp(-(((px-636)/11)**2+((r-131)/7.5)**2))*(ay>7); cr=np.exp(-(noise(q,.16,63)/.05)**2); lip=np.exp(-((r-np.interp(px,[600,642],[156,163]))/4)**2)*(px<650)
    m=np.clip(m*(1-1.2*eye)*(1-.9*lip)*(1-.45*cr)*np.clip(1.+.5*noise(q,.3,64),0,1),0,1); return lerp(c,hexc('#c2ad92')*(1+.15*noise(q,.7,65))[:,None],(m*.88)[:,None]),nose,muz
H0.headcol=headcol
def keep(P):
    r=ZB-P[:,2]; k=(r<733)&~((r>372)&(r<432)&(np.abs(P[:,1])<100))
    for a_,b_,t0 in((J['foreR'],J['handR'],.16),(J['foreL'],J['handL'],.34)): d=b_-a_; t=(P-a_)@d/(d@d); k&=~((t>t0)&(np.linalg.norm(P-a_-np.clip(t,0,1.2)[:,None]*d,axis=1)<52))
    return k
H0.fur_keep=keep; body=H0.body; fur=H0.fur; tail=H0.tail
def mane():
    P=H0.mane(); o,up,L,k,c=P[0].tuft; P[0].tuft=(o,up,L*.42,k,H0.MANE); return P
def salt(low=False):
    P=pickle.load(open('cache/rufer_mane.pkl','rb')) if os.path.exists('cache/rufer_mane.pkl') else mane(); o,up,L,_,_=P[0].tuft; rg=np.random.default_rng(6); i=rg.permutation(len(o))[:92]; big=np.arange(92)<34; o,up=o[i],up[i]; q=np.clip((ZB-o[:,2]-95)/110,0,1)
    return [kristalle(o-up*5,nrm(up+rg.normal(0,.10,(92,3))),np.where(big,rg.uniform(46,66,92),rg.uniform(26,42,92))*np.interp(ZB-o[:,2],[95,102,118,150,190],[.42,.75,1.,1.05,.8]),np.where(big,rg.uniform(8,11.5,92),rg.uniform(4.5,7,92))*np.interp(ZB-o[:,2],[95,105],[.6,1.]),'neck',7,low)]
def cape():
    P=[H0.scarf()[0]]; b=body_sd(2.6,False,34.); a=np.linspace(0,2*np.pi,int(900/V**.5),endpoint=False); nu=len(a); nv=int(230/V**.5); v=np.linspace(0,1,nv); deg=np.degrees(a); I=lambda ys:np.interp(deg,[0,30,60,90,125,155,180,205,235,270,300,330,360],ys)
    Up=np.stack([I([86,76,52,8,-36,-70,-80,-70,-36,8,52,76,86]),I([0,36,68,88,76,40,0,-40,-76,-88,-68,-36,0]),ZB-I([256,244,216,190,188,200,212,200,188,190,216,244,256])],-1)
    Lo=np.stack([I([94,88,66,10,-56,-92,-100,-92,-56,10,66,88,94]),I([0,50,120,160,136,66,0,-66,-136,-160,-120,-50,0]),ZB-I([300,290,284,292,312,346,384,346,312,292,284,290,300])],-1)
    k=int(nu/40); sm=lambda X:np.stack([gaussian_filter(X[:,i],k,mode='wrap') for i in range(3)],-1); Up,Lo=sm(Up),sm(Lo); out=nrm(np.stack([np.cos(a),np.sin(a),0*a+.75],-1)); t=v[None,:,None]; Q=Up[:,None]*(1-t)+Lo[:,None]*t+out[:,None]*(20*np.sin(np.pi*t**.8)); q=Q.reshape(-1,3)
    for _ in range(16): d=b.at(q); q=q+b.grad(q)*np.where(d<11,np.clip(11-d,0,4),np.clip(13-d,-3,0)*.6)[:,None]*.8
    Q=q.reshape(nu,nv,3); Q=np.stack([gaussian_filter(Q[...,i],(nu/130,nv/40),mode=('wrap','nearest')) for i in range(3)],-1); ang=a[:,None]; C_=np.stack([np.cos(ang)*1.6+0*v,np.sin(ang)*1.6+0*v,0*ang+v*1.2],-1); w=noise(C_,1.1,3)*.9+noise(C_,2.3,5)*.35; u=v[None]*3.+w*1.2+.8*np.sin(ang+.8)+.5*np.sin(2*ang+2); am=(.75+.6*noise(C_,1.7,31))*np.interp(v,[0,.45,1],[1.,.8,.45])[None]; H_=5.*falte(u*1.7+.3*w)*am+1.2*falte(u*4.1+w*3+1)*am; ends=np.sin(np.pi*np.clip(v,.02,.98))**.35
    p=clothcol(sheet(Q*K,3.*K,H_*ends[None]*K,wu=True,edge=2.6*K,col=GOLD,rough=.92,team=1.,bone='chest',c=np.array([0,0,(ZB-290)*K]),name='mantel'),7); vv=np.tile(np.tile(v,nu),2); aa=np.tile(np.repeat(a,nv),2); n_=.012*np.sin(aa*17)+.02*noise(p.v/K,.05,4); P.append(bleich(p,np.maximum(band(vv-.62+n_,.055),band(vv-.80+n_,.035)),3))
    rg=np.random.default_rng(8); N=54
    for x in range(N):      # torn strips from the hem: long over the arms, short in front and behind
        i=int((x+rg.uniform(.1,.9))/N*nu)%nu; wd=int(nu*rg.uniform(.007,.016)); sa=abs(np.sin(a[i])); ln=rg.uniform(.6,1.15)*np.interp(sa,[0,.45,.8,1],[18,44,92,104]); m,k_=int(70/V**.5)+4,int(18/V**.5)+5; u_=np.linspace(0,1,m); s_=np.linspace(-1,1,k_); hw=np.interp(u_,[0,.3,.75,1],[1.2,1.,.7,.08])*(1+.25*noise(np.stack([u_*7,0*u_+x,0*u_],-1),1.,x)); ii=(i+np.outer(hw*wd,s_)); i0=np.floor(ii).astype(int); fr=(ii-i0)[...,None]; top=Q[i0%nu,-3]*(1-fr)+Q[(i0+1)%nu,-3]*fr
        pp=top+np.array([0,0,-1.])*(u_[:,None]*ln-4)[...,None]*(1+.2*noise(np.stack([0*s_,s_*3,0*s_+x],-1),1.,x+5))[None,:,None]; qq=pp.reshape(-1,3)
        for _ in range(8): qq=qq+b.grad(qq)*np.clip(10+x%3*2-b.at(qq),0,4)[:,None]*.8
        P.append(clothcol(sheet(qq.reshape(m,k_,3)*K,2.2*K,(1.6*np.sin(s_*4+x)[None]*np.clip(u_*3,0,1)[:,None])*K,edge=1.6*K,col=GOLD,rough=.92,team=1.,bone='chest',c=np.array([0,0,(ZB-320)*K]),name='mantel'),x))
    return P
def belt():
    g=body_sd(2.6,False,34.,False); P=[]; row=lambda a:np.interp(np.cos(a),[-1,-.4,.3,1],[384,388,392,396]); col=hexc('#4a3226')
    for i,(dr,of,w) in enumerate(((-17,7,8.),(-1,10,9.5),(15,8,8.5))): P+=riemen(g,lambda a,dr=dr,i=i:row(a)+dr+3*np.sin(a*2+i*1.7),of,w,'hips',20+i,cx=-18.,name='guertel',col=col*(1-.12*i))
    return P
def skirt():
    g=body_sd(2.6,False,34.,False); b=body_sd(2.6,False,34.); D=[hexc('#3d2b23'),hexc('#4c372b'),hexc('#2f211b')]; S=[]; rg=np.random.default_rng(3)
    for i,(a0,r1,o) in enumerate([(x,560+rg.uniform(-30,28),6) for x in np.linspace(-np.pi,np.pi,13)[:-1]]+[(x+.26,500+rg.uniform(-22,20),12) for x in np.linspace(-np.pi,np.pi,13)[:-1]]+[(0,628,9)]): S.append(fetzen(g,b,a0,.36,404,r1,o,14+8*abs(np.sin(a0)),70+i,'skirtF' if np.cos(a0)>0 else 'skirtB',D[i%3]))
    for i,(a0,r1) in enumerate(((.98,540),(-.98,520),(2.25,530),(-2.25,520))):
        p=fetzen(g,b,a0,.40,402,r1,19,26,120+i,'skirtF' if abs(a0)<1.6 else 'skirtB',GOLD,1.); r=ZB-p.v[:,2]/K; S.append(bleich(p,np.maximum(band(r-(r1-52)+3*noise(p.v/K,.06,i),4.5),band(r-(r1-70)+3*noise(p.v/K,.06,i),2.6)),130+i))
    return S
def plates():
    b=pickle.load(open('cache/rufer_cape.pkl','rb')) if os.path.exists('cache/rufer_cape.pkl') else cape(); sk=np.concatenate([p.v/K for p in b]); g=body_sd(2.6,False,34.,False); P=[]
    def vorn(r,off):      # in front of body and cloth
        o=onto(g,0,r,14); m=(np.abs(sk[:,1])<14)&(np.abs(ZB-sk[:,2]-r)<12); return A(max(o[0],sk[m,0].max()+3 if m.any() else -99)+off,0,ZB-r)
    def kette(o,r0,r1,bone,s): 
        for i in range(2): v,f=link(A(o[0]+1,0,ZB-lerp(r0,r1,(i+.5)/2)),A(0,0,-1),A(1,0,0) if i%2 else A(0,1,0),6.,4.2,1.6,40,14); P.append(bronze(Part(v*K,f,(.1,)*3,bone=bone,name='oese').orient(),s+i))
    a=vorn(296,3); P+=tafel(a,A(1,0,.12),A(0,0,-1),24,13,'chest',5); c=vorn(352,5); P+=tafel(c,A(1,0,-.05),A(0,0,-1),16,33,'chest',6); kette(lerp(a,c,.4),309,318,'chest',8)
    a=onto(g,0,394,22); P+=tafel(a,A(1,0,.05),A(0,0,-1),25,13,'hips',15); c=a+A(9,0,-58); P+=tafel(c,A(1,0,.05),A(0,0,-1),15,38,'skirtF',16); kette(lerp(a,c,.5),407,415,'hips',18)
    for p in P:
        if p.name=='stein': q=p.v/K; k=np.clip(.45+1.1*noise(q,.10,77)+.5*noise(q,.4,78),0,1); p.col=np.clip(lerp1(hexc('#7a5530'),hexc('#527a6c'),k)*(.8+.3*noise(q,.8,79))[:,None],.003,1); p.metal=.35*(1-k); p.rough=.55+.25*k
    return P
def wraps():
    P=[p for p in H0.wraps() if p.name=='binde']
    for p in P: q=p.v/K; g_=p.col.mean(1,keepdims=True); p.col=np.clip(LEIN*(g_/g_.mean())*(1+.2*noise(q,.3,5))[:,None]*.9,.003,1)
    return P
def staff():
    d=SHAFT; X=nrm(np.cross(d,A(0,1,0))); Y=np.cross(d,X); up=318; lo=-470; P=[]; a,e=GRIP+d*lo,GRIP+d*up; n=9; t=np.linspace(0,1,n); rg=np.random.default_rng(5); w=X*rg.normal(0,1.8,n)[:,None]+Y*rg.normal(0,1.8,n)[:,None]; w[np.abs(t-(-lo/(up-lo)))<.14]=0
    p=tube((a+(e-a)*t[:,None]+w)*K,lambda t_:K*(7.8+.7*np.sin(t_*31)+.6*np.sin(t_*67)),n=int(900/V**.5),m=int(64/V**.5),col=hexc('#4d3222'),rough=.85,bone='itemR',name='schaft'); q=p.v/K; gr=noise(np.stack([(q-GRIP)@d*.05,(q-GRIP)@X*.5,(q-GRIP)@Y*.5],-1),1.,3)+.6*noise(np.stack([(q-GRIP)@d*.08,(q-GRIP)@X*1.4,(q-GRIP)@Y*1.4],-1),1.,4); p.v=p.v+p.normals()*K*(.8*gr)[:,None]; p.col=np.clip(p.col*(1+.45*gr)[:,None],.003,1); P.append(p)
    # iron head: socket, long spear blade with a ridge, crescent below it; notched, pitted, rusty
    g=S3(e-A(70,70,60),e+A(70,70,60)+np.maximum(d*110,0)+np.minimum(d*110,0)*0,V*.6,m=6); W=Y; T=X; R3=np.stack([W,T,d],1); g.cap(e-d*26,e+d*14,10.5,9.,1); 
    for k,(z,wd,th) in enumerate(((16,8,6),(34,17,6),(52,14,5.4),(72,9.5,4.4),(92,4.5,3.))): 
        if k: g.cap(e+d*z0+W*0,e+d*z,th0*.9,th*.8,1.); [g.cap(e+d*z0+W*s*w0*.55,e+d*z+W*s*wd*.55,2.6,2.2,3.) for s in(1,-1)]; [g.cap(e+d*z0+W*s*w0*.9,e+d*z+W*s*wd*.9,1.3,1.1,2.5) for s in(1,-1)]
        z0,w0,th0=z,wd,th
    an=np.linspace(-1.35,1.35,15); C=[e+d*(8+34*(1-np.cos(x)))+W*np.sin(x)*40-d*8 for x in an]; rr=np.interp(np.abs(an),[0,.8,1.35],[6.2,5.,1.]); [g.cap(C[i],C[i+1],rr[i],rr[i+1],1.5) for i in range(14)]
    for x,z,s in((11,46,1),(15,31,-1),(6,82,-1)): g.ell(e+d*z+W*s*(x+3),(4,6,4),1,R3,op='-')
    g.cap(C[2]+d*4,C[2]+d*9,2.5,2.5,1,op='-'); P.append(rusty(g.mesh('eisen','itemR',(.1,)*3,1,1),61,amt=1.,pit=.9)); P.append(cord(e-d*34,d,8.,'itemR',7,1.9,16,3))
    # a rusty hook on two links, and the golden streamer
    h=e-d*18+W*-1*18
    for i in range(3): v,f=link(h-A(0,0,8+11*i),A(0,0,-1),W if i%2 else T,8,5.2,1.9,40,14); P.append(rusty(Part(v*K,f,(.1,)*3,bone='itemR',name='glied').orient(),70+i))
    s=h-A(0,0,42); P.append(rusty(tusk([s,s-A(0,0,16)+W*-3,s-A(0,0,34)+W*-1,s-A(0,0,54)+W*9],5.6,'itemR',120,40,71),72)); P[-1].name='haken'
    for j,(ln,wd,o_) in enumerate(((190,11,0),(150,8,7),(120,7,-6))):
        m,k_=int(230/V**.5),int(50/V**.5); u=np.linspace(0,1,m); s_=np.linspace(-1,1,k_); base=e-d*32+W*(11+j*2)+T*o_; jag=.22*noise(np.stack([u*11,0*u+j,0*u],-1),1.,j); w_=wd*np.interp(u,[0,.12,.6,1],[.45,1.,.85,.12])*(1+jag); c_=base+A(0,0,-1)*(u*ln)[:,None]+W*(6*np.sin(u*3+j))[:,None]+T*(4*np.sin(u*5+j*2))[:,None]; Q=c_[:,None]+W*(w_[:,None]*s_)[...,None]+T*(3.5*np.sin(s_*5+u[:,None]*2+j))[...,None]; P.append(clothcol(sheet(Q*K,2.2*K,edge=1.8*K,col=GOLD,rough=.92,team=1.,bone='itemR',c=base*K,name='wimpel'),80+j))
    return P
GROUPS=dict(body=body,cape=cape,belt=belt,skirt=skirt,fur=fur,head=head,face=face,headfur=headfur,mane=mane,salt=salt,tail=tail,feet=feet,hands=hands,wraps=wraps,staff=staff,plates=plates)
def load(which=None): return [p for k in(which or GROUPS) for p in pickle.load(open(f'cache/rufer_{k}.pkl','rb'))]
if __name__=='__main__': baue(sys.modules['__main__'])
