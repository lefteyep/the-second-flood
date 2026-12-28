"""Selka: long smooth grey hair from the parting over the temples down to the shoulders. python3 s_haar.py [levels 0..4]"""
import sys,cv2,haarkit as hk; from haarkit import *; from s_form import welt,kopf,FW,UP,C0; from scipy.spatial import cKDTree
d=np.load('form.npz'); sv=d['schaedel_v']; CC=np.array([0,-8.,2.6]); m=(sv[:,2]>-3.5)&~((np.abs(sv[:,0])>7.3)&(sv[:,2]<-1.2))&(np.linalg.norm(sv-CC,axis=1)>6.5); S_=sv[m][::3]; T_=cKDTree(un(S_-CC)); R_=np.linalg.norm(S_-CC,axis=1)
def rk(dr): q,i=T_.query(dr,k=16); w=1/(q+.02)**2; return (R_[i]*w).sum(-1)/w.sum(-1)
AL=Pc([0,.35,.8,1.3,1.7,2.1],[-.1,-.1,-.7,-2.6,-5.0,-7.4])          # hairline: how far forward by angle from the parting
def auf(phi,a,h):
    """point on the skull at angle phi round the head and depth a, lifted by h"""
    phi=np.asarray(phi,float); a=np.broadcast_to(a,phi.shape); rad=np.sqrt(np.clip(1-((a+8)/12.3)**2,.02,1)); p=np.stack([8.4*rad*np.sin(phi),a,2.6+8.4*rad*np.cos(phi)],-1); e=un(p-CC); return CC+e*(rk(e)+h)[...,None]
VO=Pc([-40,-31,-28,-26,-24,-22,-19,-14,-6,20],[-12.,-11,-8.8,-5.2,-1.2,2.8,7.4,13,20,40])      # front of shoulder and chest, read from the owner's old locks
def weg(sg,ph0,rho,h,ex,ey,ez,am,sd,n=60):
    """one course: sweeps along the hairline to the side, leaves the head behind the temple and falls"""
    k=26; ph=np.linspace(ph0,1.86+.10*rho*.3,k); q=np.linspace(0,1,k); a=AL(ph)-rho*(.75+.25*q)-1.6*np.sin(np.pi*q)*(1-ph0/2)*.35; p=auf(ph,a,h*np.clip(q/.25,.1,1)**.7+.35*q**2); p[:,0]*=sg; w=welt(p); e=w[-1]; X0=C0[0]
    c=np.array([e,[e[0]+sg*1.1,e[1]-.2,e[2]-4.],[X0+sg*(9.4+.5*ex),.5*e[1]+.5*ey,e[2]-8.],[X0+sg*(8.7+1.0*ex),ey,.45*(e[2]-9)+.55*ez],[X0+sg*(8.3+1.45*ex),ey-.4,ez]]); f=line(np.r_[w[-4:-1:2],c])(np.linspace(0,1,60)); i=np.argmin(np.linalg.norm(f-e,axis=1)); P=np.r_[w[:-1],f[i:]]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; g=np.linspace(0,L[-1],n); P=np.stack([np.interp(g,L,P[:,j]) for j in range(3)],1)
    P[:,1]=np.minimum(P[:,1],VO(P[:,2])-.25*h)
    for _ in range(9): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    s=np.array([sg*1.,0,0]); fr=np.array([0,-1.,0]); t=g/g[-1]; fall=sst(k*.28/n*2,.75,t); P=P+s*(am*fall*np.sin(g/2.9+sd))[:,None]+fr*(.7*am*fall*np.sin(g/3.4+sd*1.7))[:,None]; o=un(P-welt([CC])[0]); aus=np.array([sg*.75,-.65,.0]); o=un(o*(1-fall)[:,None]+aus*fall[:,None]); return P,o
NB=9; _c=np.random.default_rng(6); B=[[(_c.random(),_c.random(),_c.uniform(0,6.3),_c.uniform(-31,-20)) for _ in range(NB)] for _ in range(2)]       # bunches: x, y, phase, end
def haar():
    r=hk.r; hk.Z0=welt([CC])[0]; L=hk.LOD
    # closed cap under everything, back to where the veil covers it
    na,nb=((60,26),(18,8),(14,6),(10,5),(8,4))[L]; ph=np.linspace(-2.05,2.05,na)[:,None]; q=np.linspace(0,1,nb)[None]; hc=(.30,.42,.5,.6,.7)[L]; g=auf(np.broadcast_to(ph,(na,nb)),AL(np.abs(ph))-.35-q*(16.5-1.5*np.abs(ph)/2),np.broadcast_to(hc*np.clip(q/.12,0,1)**.6-.05,(na,nb))); flaeche(welt(g),hk.Z0,rep=9)
    for sg in(1,-1):
        bb=B[int(sg>0)]
        if L:       # closed curtain below the locks for the smaller sizes
            n=(6,5,4,3)[L-1]; k=(12,9,7,6)[L-1]; g=np.stack([(lambda P:P[np.linspace(12,56,k).astype(int)])(weg(sg,1.2,1.+5*u,.3,1.+3.5*u,5.2+4.6*u,-19.-6.5*(int(round(u*(n-1)))%2),.0,0)[0]) for u in np.linspace(0,1,n)]); flaeche(g,g.mean((0,1))-[sg*9,-8,0],rep=3)
        for n,h,ra,am,bs in((60,.6,.80,.45,0),(90,1.4,.50,.75,.0),(120,2.3,.30,1.0,.0)):
            n=max(int(n*(1,.38,.19,.095,.04)[L]),2 if L<3 or ra>.3 else 0)
            for j in range(n):
                u=(j+r.uniform(0,1))/n; b=bb[min(int(u*NB),NB-1)]; ph0=r.uniform(.03,.55) if r.random()<.62 else r.uniform(.5,1.35); rho=5.8*u**1.2+r.uniform(-.1,.35); mix=.72; ex=6.4*(mix*b[0]+(1-mix)*r.random()); ey=4.4+6.2*(mix*u+(1-mix)*b[1])+r.normal()*.4; ez=b[3]+r.normal()*1.6
                P,o=weg(sg,ph0,max(rho,0),h*r.uniform(.85,1.1),ex,ey,ez,am*r.uniform(.5,1.4),b[2]+r.normal()*.4); lock(P,ra*r.uniform(.7,1.25)*.62,art='lang',up=o,tip=(.3,.06),flat=.5,mixn=.4,anl=.10)
        if L<2:
            for j in range((190,16)[L]):           # single hairs and the soft edge at the forehead
                e=j%3==0; P,o=weg(sg,r.uniform(.02,1.5),r.uniform(-.35,.3) if e else r.uniform(0,5),r.uniform(.2,1.2),r.uniform(-.8,8.),r.uniform(3.8,10.5),r.uniform(-31,-8),r.uniform(.5,1.8),r.uniform(0,6.3)); lock(P,.026 if L==0 else .05,art='lang' if L==0 else 'fein',up=o,flat=1,tip=(.7,.3))
def strandtex(w=1024,h=512):
    g=np.random.default_rng(3); H=np.zeros((h,w),np.float32); C=np.zeros_like(H); x=np.arange(w)
    for i in range(1900):
        y0=g.uniform(-10,h+10); wd=int(g.choice([1,1,1,2,2,3])); y=y0+g.uniform(1,4)*np.sin(x/g.uniform(160,420)+g.uniform(0,6.3)); a=int(g.uniform(-w*.5,w*.8)); e=a+int(g.uniform(.5,1.3)*w); pt=np.stack([x,y],1)[max(a,0):max(min(e,w),2)][::8]
        if len(pt)>2: v=float(g.uniform(.1,1)**1.1); q=[np.round(pt*8).astype(np.int32)]; cv2.polylines(H,q,False,v,wd,cv2.LINE_AA,3); cv2.polylines(C,q,False,float(g.random()),wd,cv2.LINE_AA,3)
    X=np.broadcast_to((x/w)[None],(h,w)); yb=np.arange(h); tone=(np.interp(yb,np.linspace(0,h,36),g.random(36))*.6+np.interp(yb,np.linspace(0,h,11),g.random(11))*.4)[:,None]; sh=(np.interp(yb,np.linspace(0,h,24),g.normal(size=24))*.05)[:,None]; bump=lambda c,s:np.exp(-((X+sh-c)/s)**2); L=(.62+.42*bump(.22,.12)+.25*bump(.62,.16))*(.70+.55*tone); k=np.clip(H*1.25+.10,0,1)[...,None]; c_=np.clip(C*.85+.4*(L-.7),0,1)[...,None]**1.2
    col=(np.array([.070,.064,.060])*(1-k)+(np.array([.215,.203,.193])*(1-c_)+np.array([.60,.58,.55])*c_)*k)*np.clip(L,.3,1.5)[...,None]; b_=cv2.GaussianBlur(H,(0,0),.8)+cv2.GaussianBlur(np.broadcast_to(tone,H.shape).astype(np.float32),(0,0),3)*2.2; n=np.stack([-np.gradient(b_,axis=1)*.8,np.gradient(b_,axis=0)*1.2,np.ones_like(H)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); o=np.stack([.5+.5*np.clip(H*1.4,0,1)*np.clip(.5+tone,0,1),.55+.15*(1-H),np.zeros_like(H)],-1)
    sr=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
    for f_,a in(('C',sr(col)),('N',n*.5+.5),('O',o)): cv2.imwrite(f'aus/T_SelkaHaar_{f_}.png',(a.clip(0,1)*255+.5).astype(np.uint8)[...,::-1])
if __name__=='__main__':
    strandtex(); fig=lambda w:np.c_[-w[:,1],w[:,0],w[:,2]]
    for l in ([int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else range(5)):
        v,f,u,n=hk.bau(l,[haar]); print(l,len(f),np.isfinite(v).all(),v.min(0).round(1),v.max(0).round(1)); np.savez_compressed(f'aus/haar_{l}.npz',haar_v=(fig(v)/100+[0,0,2.33]).astype(np.float32),haar_n=fig(n).astype(np.float32),haar_f=f.astype(np.int32),haar_uv=np.c_[u[:,0],1-u[:,1]].astype(np.float32))
