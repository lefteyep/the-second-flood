"""shared pieces for the upright Dunefang: torn cloth strips, straps, bronze, discs (sheet pixels, body volume g)"""
from fell import *; import hyaene as H0
def band(c,w): return np.clip((1-np.abs(c)/w)*4,0,1)
def fetzen(g,b,a0,wd,r0,r1,off,flare,seed,bone,col,team=0.,cx=-18.,saum=None,nu=170,nv=100,name='rock',point=.12):
    """one hanging torn piece of cloth; saum = colour of a seam (team cloth when it is gold)"""
    nu,nv=int(nu/V**.5),int(nv/V**.5); u=np.linspace(0,1,nu); s=np.linspace(-1,1,nv); rw=lerp(r0,r1,u); w=wd*np.interp(u,[0,.3,.7,.9,1],[.75,1.,.92,.55,point]); top=H0.ring(g,lambda a:r0,0,240,(cx,0)); rt=np.hypot(top[:,0]-cx,top[:,1]); at_=np.linspace(0,2*np.pi,240); j=lambda k:(noise(np.stack([u*10,0*u+seed+k,0*u],-1),1.,seed)*.20+noise(np.stack([u*34,0*u+seed+k,0*u],-1),1.,seed+2)*.20)*np.clip(u*2.5,0,1.4)
    W=np.where(s[None]<0,(w*(1+j(0)))[:,None],(w*(1+j(5)))[:,None]); rag=ragged(np.stack([0*s,s*wd*70,0*s],-1),.09,seed,14); rw2=rw[:,None]+rag[None]*np.clip(u*1.6-.6,0,1)[:,None]; A_=a0+s[None]*W; Rr=np.interp(A_%(2*np.pi),at_,rt); R0=Rr+off+flare*(u[:,None]**1.1); P=np.stack([cx+np.cos(A_)*R0,np.sin(A_)*R0,ZB-rw2],-1); q=P.reshape(-1,3)
    for _ in range(10): q=q+b.grad(q)*np.clip(off*.5+3-b.at(q),0,4)[:,None]*.8
    P=q.reshape(nu,nv,3); H=(3.4*falte(s[None]*wd*5.5+seed+.5*noise(P,.02,seed))+1.2*falte(s[None]*wd*14+seed*2))*np.clip(u*4,.3,1)[:,None]; p=sheet(P*K,2.6*K,H*K,edge=2.*K,col=GOLD if team else col,rough=.92,team=team,bone=bone,c=np.array([-.05,0,(ZB-460)*K]),name=name); p=clothcol(p,seed)
    if saum is not None: sv=np.tile(np.tile(s,nu),2); uv=np.tile(np.repeat(u,nv),2); m=np.maximum(band(np.abs(sv)-.90,.10),band(uv-.93,.05))*np.clip(.9+.6*noise(p.v/K,.2,seed),0,1); p.col=lerp(p.col,saum*(.8+.3*noise(p.v/K,.4,3))[:,None],m[:,None]); p.team=np.where(m>.5,1.,p.team) if np.allclose(saum,GOLD) else p.team
    return p
def riemen(g,rowf,off,w,bone,seed,cx=0.,th=3.2,name='riemen',col=LEA,rivets=0):
    """flat leather strap all the way round the trunk"""
    n=int(520/V**.5); m=int(26/V**.5)+6; s=np.linspace(-1,1,m); R=[H0.ring(g,lambda a,k=k:rowf(a)+w*k,off,n,(cx,0)) for k in np.linspace(-1,1,5)]; R=np.stack(R,1); P=np.stack([np.stack([np.interp(s,np.linspace(-1,1,5),R[i,:,k]) for k in range(3)],-1) for i in range(n)])[:-1]
    p=sheet(P*K,th*K,(1.0*np.exp(-((np.abs(s)-.80)/.10)**2)-.9*np.exp(-((np.abs(s)-.62)/.05)**2))[None]*np.ones((n-1,1))*K,wu=True,edge=2.*K,col=col,rough=.62,bone=bone,c=np.array([cx*K,0,(ZB-300)*K]),name=name); out=[leather(p,seed,col*.8,hexc('#7a4a2a'),.75)]
    for i in range(rivets): c=P[int((i+.5)/rivets*(n-1)),m//2]; d=nrm(c-A(cx,0,c[2])); out.append(rusty(ball(c+d*th,2.6,bone,(.1,)*3,'niete',12),seed+i))
    return out
def bronze(p,seed,base=hexc('#7a5a30')):
    q=p.v/K; N=p.normals(); a=fbm(q,.12,4,seed); p.v=p.v+N*K*(.5*a)[:,None]; c=np.clip(p.curv(2)*2.4,-1,1); g=np.clip(a*2.6-.15,0,1); col=lerp1(base*(1+.4*noise(q,.6,seed))[:,None],hexc('#33392c'),g*.55); p.col=np.clip(lerp(col,hexc('#b08a50'),(np.clip(c,0,1)*.6)[:,None])*(1-.6*np.clip(-c,0,1))[:,None],.003,1); p.metal=np.clip(.75-.5*g,0,1); p.rough=np.clip(.45+.3*g+.15*a,.3,1); return p
def scheibe(c,n,r,bone,seed):
    """domed bronze plate, dented, plain rim"""
    n=nrm(n); x=nrm(np.cross(n,A(0,0,1.))); y=np.cross(n,x); R=np.stack([x,y,n],1); g=S3(c-r-8,c+r+8,V*.4,m=5); g.ell(c,(r,r*.94,5.5),1,R); g.ell(c+n*1.,(r*.80,r*.75,8.5),1.5,R); rg=np.random.default_rng(seed)
    for _ in range(0): a,k=0,0; q=c+(x*np.cos(a)+y*np.sin(a))*r*k+n*(9.5-4*k); g.ell(q,(rg.uniform(2,5),rg.uniform(2,5),1.6),1.5,R,op='-')
    return bronze(g.mesh('scheibe',bone,hexc('#7a5a30'),1,1),seed)
def ring3(pts,r,bone,seed,name='ring',lip=1.6,metal=True):
    t=lambda x:K*(r+lip*np.exp(-((x-.08)/.09)**2)+lip*np.exp(-((x-.92)/.09)**2)); p=tube(np.array(pts)*K,t,n=int(90/V**.5),m=int(80/V**.5),bone=bone,name=name); return bronze(p,seed) if metal else p
def holz(a,b,r,bone,seed,name='schaft',col=hexc('#5a3a22')):
    d=nrm(b-a); X=nrm(np.cross(d,A(.2,1,.1))); Y=np.cross(d,X); L=np.linalg.norm(b-a); p=tube(np.stack([a,(a+b)/2,b])*K,lambda t:K*(r+.5*np.sin(t*L*.05)+.4*np.sin(t*L*.12+2)),n=int(L*1.5/V**.5)+8,m=int(60/V**.5),col=col,rough=.82,bone=bone,name=name); q=p.v/K; s,x,y=(q-a)@d,(q-a)@X,(q-a)@Y; gr=noise(np.stack([s*.05,x*.6,y*.6],-1),1.,seed)+.7*noise(np.stack([s*.08,x*1.7,y*1.7],-1),1.,seed+1); p.v=p.v+p.normals()*K*(.55*gr)[:,None]; p.col=np.clip(p.col*(1+.45*gr)[:,None],.003,1); return p

BRONZE=hexc('#8a6a3c')
def kristalle(R,Dn,Ln,Ra,bone,seed=1,low=False,PI_='#b8a89c',WH_='#efe9e2'):
    """salt crystals: roots, directions, lengths, half widths (px)"""
    rg=np.random.default_rng(seed); n=len(R)
    v=[];f=[];c=[];k0=0; t_=np.array([0,.10,.62,1.]); W=np.array([.80,1.,.93,.03]); PI=hexc(PI_); WH=hexc(WH_)
    for k in range(n):
        a=np.linspace(0,2*np.pi,7)[:6]+rg.uniform(0,1); X=nrm(np.cross(Dn[k],A(.2,.9,.1))); Y=np.cross(Dn[k],X); rr=Ra[k]*rg.uniform(.75,1.2,6); lt=Ln[k]*(t_[:,None]+np.array([0,0,1,0])[:,None]*rg.uniform(-.10,.10,6)[None]); off=(X*rg.normal(0,.2)+Y*rg.normal(0,.2))*Ra[k]
        ring=R[k]+Dn[k]*lt[...,None]+(X*(np.cos(a)*rr)[:,None]+Y*(np.sin(a)*rr)[:,None])[None]*W[:,None,None]+off*t_[:,None,None]; tone=rg.uniform(.75,1.1)
        for j in range(3):
            for e in range(6):      # flat facets: own points per face, finely divided for veins and worn edges
                q00,q01,q11,q10=ring[j,e],ring[j,(e+1)%6],ring[j+1,(e+1)%6],ring[j+1,e]; mu=2 if low else max(2,int(6*Ln[k]/40/V)+1 if j!=1 else int(14*Ln[k]/40/V)+2); mv=2 if low else max(2,int(5/V)+1); s,t=np.meshgrid(np.linspace(0,1,mu),np.linspace(0,1,mv),indexing='ij'); s=s[...,None];t=t[...,None]; g=(q00*(1-t)+q01*t)*(1-s)+(q10*(1-t)+q11*t)*s; h_=(t_[j]+(t_[j+1]-t_[j])*s)[...,0]; ed=np.maximum(np.abs(t[...,0]*2-1)**5,np.abs(s[...,0]*2-1)**7*.8); cc=lerp1(PI,WH,np.clip(-.05+.45*h_+.55*ed+.25*(e%2),0,1))*tone*np.interp(h_,[0,.2],[.45,1.])[...,None]; v.append(g.reshape(-1,3)); c.append(cc.reshape(-1,3)); f.append(grid_f(mu,mv)+k0); k0+=mu*mv
    v=np.concatenate(v); c=np.concatenate(c)*(1+.22*noise(v,.35,3)+.18*noise(v*[1,1,.4],1.1,4))[:,None]; p=Part(v*K,np.concatenate(f)[:,::-1],np.clip(c,.01,.95),rough=.30,bone=bone,name='salz'); p.kr=(R,Dn,Ln,Ra); p.glow[:]=.03; return p
def bleich(p,m,seed):      # pale unpainted linen applied on the gold
    q=p.v/K; m=np.clip(m*np.clip(.92+.6*noise(q,.25,seed),0,1),0,1); p.col=lerp(p.col,hexc('#b8967a')*(p.col.mean(1)/.30)[:,None],m[:,None]); p.team=p.team*(1-m); return p
def bronze_(p,seed):
    q=p.v/K; N=p.normals(); a=fbm(q,.12,4,seed); p.v=p.v+N*K*(.5*a)[:,None]; c=np.clip(p.curv(2)*2.4,-1,1); g=np.clip(a*2.6-.15,0,1); col=lerp1(BRONZE*(1+.4*noise(q,.6,seed))[:,None],hexc('#3c4a3e'),g*.55); p.col=np.clip(lerp(col,hexc('#c08a50'),(np.clip(c,0,1)*.6)[:,None])*(1-.6*np.clip(-c,0,1))[:,None],.003,1); p.metal=np.clip(.75-.5*g,0,1); p.rough=np.clip(.45+.3*g+.15*a,.3,1); return p
def tafel(c,n,down,w,h,bone,seed,two=False):
    """turquoise tablet in a bronze frame"""
    n=nrm(n); d=nrm(down-n*(down@n)); x=np.cross(d,n); R=np.stack([x,d,n],1); m=max(w,h)+10; g=S3(c-m,c+m,V*.34,m=5); g.bx(c,(w,h,2.6),1,R,1.2); g.bx(c+n*2.6,(w-2.8,h-2.8,2.2),.6,R,.5,op='-'); two and g.bx(c,(w,1.5,2.6),.6,R,.8); g.cap(c-d*(h+1),c-d*(h+4),2.4,2.2,1); f=bronze_(g.mesh('rahmen',bone,BRONZE,1,1),seed)
    g=S3(c-m,c+m,V*.34,m=5); g.bx(c+n*.4,(w-2.2,h-2.2,1.3),1,R,.4); s=g.mesh('stein',bone,(.2,)*3,0,1,rough=.35); q=s.v/K; N=s.normals(); k=noise(q,.16,seed+3); v=np.exp(-(noise(q+3*np.stack([noise(q,.2,1),noise(q,.2,2),noise(q,.2,3)],-1),.14,seed+5)/.05)**2); s.v=s.v+N*K*(-.5*v+.2*k)[:,None]; s.col=np.clip(lerp1(lerp1(hexc('#2f6a66'),hexc('#5f9484'),np.clip(.5+k,0,1)),hexc('#8a6a3c'),v*.85),.003,1); return [f,s]
def onto(b,y,r,off):
    o=A(150,y,ZB-r)
    for _ in range(90): o=o-A(1,0,0)*max(min(float(b.at(o[None])[0])-off,6),0.)
    return o
