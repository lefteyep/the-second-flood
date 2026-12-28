"""Colours of Shezra: one set of tones per material taken from the menu painting; where the old sheet shows the same part (face, limbs, blades) its painted drawing goes onto the shape. Writes $OUT (default /root/w/painted_s.pkl)"""
import os,sys,pickle,copy,numpy as np,shezra as w
from ek import hexc,lerp,sst; from sd import noise,K,fbm,A
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
BL=lin(np.asarray(Image.open(w.SH).convert('RGB')).astype(np.float32)/255)
def tone(t,cols,xs): return np.stack([np.interp(t,xs,np.array(cols)[:,i]) for i in range(3)],-1)
XS=[0,.25,.5,.75,1.]
SKIN_=[(.018,.014,.009),(.050,.050,.014),(.108,.122,.026),(.195,.215,.050),(.345,.340,.120)]
KIND=dict(head='haut',body='haut',arm='haut',tuch='tuch',brust='tuch',rock='tuch',streifen='tuch',sash='tuch',wrap='tuch',kamm='eisen',schiene='eisen',axeblade='eisen',axehead='eisen',chain='eisen',ring='eisen',rivet='eisen',band='eisen',mane='haar',maehne='haar',zopf='haar')
def clean(p):
    """faces that use a point twice make the simplifier hang"""
    f=p.f
    if f.shape[1]==4:
        s=np.sort(f,1); bad=(s[:,1:]==s[:,:-1]).any(1); L=[]
        for q in f[bad]:
            u=list(dict.fromkeys(q.tolist())); len(u)==3 and L.append(u+[u[-1]])
        f=np.concatenate([f[~bad],np.array(L,int).reshape(-1,4)])
    else: s=np.sort(f,1); f=f[(s[:,1:]!=s[:,:-1]).all(1)]
    p.f=f
def cavity(p,its=(4,16,60)):
    """edges light, grooves dark, at three sizes"""
    q=copy.copy(p); n=np.nan_to_num(p.normals()); q.v=p.v.copy(); last=q.v.copy(); o=[]; d=0
    for i in its:
        q.smooth(i-d); d=i; h=((last-q.v)*n).sum(1); s=np.percentile(np.abs(h),90)+1e-7; o.append(np.clip(h/s,-1.3,1.3)); last=q.v.copy()
    return o
def occlusion(P,vox=3.2):
    """how much of the figure stands around each point, from blurred volumes"""
    V=np.concatenate([p.v[::2] for p in P if not str(p.bone).startswith('item')])/K; lo=V.min(0)-50; n=((V.max(0)+50-lo)/vox).astype(int)+1; g=np.zeros(n,np.float32); i=((V-lo)/vox).round().astype(int); g[tuple(i.T)]=1
    B=[gaussian_filter(g,s) for s in(1.6,4.,8.)]; O=[]
    for p in P:
        nn=np.nan_to_num(p.normals()); a=0
        for b,dd,wg in zip(B,(6.,15.,30.),(.35,.35,.30)): a=a+wg*map_coordinates(b,((p.v/K+nn*dd-lo)/vox).T,order=1,mode='constant')/(.30 if dd<10 else .16 if dd<20 else .10)
        O.append(np.clip(1.15-a,0,1))
    return O
def look(img,x,y): return map_coordinates(img,[y,x],order=1,mode='nearest')
def drawing(box,s=14.):
    """painted drawing of a region without its broad light"""
    x0,y0,x1,y1=box; l=np.log(BL[y0:y1,x0:x1].mean(2)+.004); m=np.abs(np.asarray(Image.open(w.SH).convert('RGB')).astype(float)[y0:y1,x0:x1]-126.3).max(2)>16; k=gaussian_filter(m.astype(float),s)+1e-3; return np.where(m,l-gaussian_filter(np.where(m,l,0),s)/k,0),(x0,y0)
FRONT,F0=drawing((120,170,310,440)); SEITE,S0=drawing((385,230,560,450)); BEIN,B0=drawing((600,440,960,850)); ARM_D,A0_=drawing((420,300,640,850))
def limb_map(P,b3,b2,side):
    """along the bones of the painted leg/arm; around the limb from its front to its back edge. b2: (x, y, half width)"""
    best=np.full(len(P),1e9); X=np.zeros(len(P)); Y=np.zeros(len(P))
    for (a,b),(q,r) in zip(zip(b3[:-1],b3[1:]),zip(b2[:-1],b2[1:])):
        d=b-a; L=np.linalg.norm(d); e=d/L; t=(P-a)@e/L; tc=np.clip(t,0,1); v=P-a-tc[:,None]*d; dist=np.linalg.norm(v,axis=1); f=np.cross(A(0,1,0),e); f/=np.linalg.norm(f); f=f*np.sign(f[0]+1e-9); s=np.cross(e,f); an=np.arctan2(np.abs(v@s),v@f); u=1-2*an/np.pi      # 1 front, -1 back
        q,r=np.array(q,float),np.array(r,float); d2=(r-q)[:2]; l2=np.linalg.norm(d2); p2=np.array([d2[1],-d2[0]])/l2; p2=p2*(-1 if p2[0]>0 else 1); c=q[:2]+np.clip(t,-.1,1.1)[:,None]*d2; hw=(q[2]+(r[2]-q[2])*tc)*.86; x=c[:,0]+p2[0]*u*hw; y=c[:,1]+p2[1]*u*hw; m=dist<best; best=np.where(m,dist,best); X=np.where(m,x,X); Y=np.where(m,y,Y)
    return X,Y
def head_draw(q,n):
    """q: head points in sheet pixels (local), n normals"""
    f=look(FRONT,217+q[:,1]-F0[0],352-q[:,2]-F0[1]); s=look(SEITE,450-q[:,0]-S0[0],355-q[:,2]-S0[1]); a=np.clip(n[:,0],0,1)**2; b=np.clip(np.abs(n[:,1]),0,1)**2; a=np.where(np.abs(q[:,1])>40,.0,a); return (f*a+s*b)/(a+b+.12)
def paint(P):
    O=occlusion(P); out=[]
    for p,oc in zip(P,O):
        kd=KIND.get(p.name,p.name); q=p.v/K; n=np.nan_to_num(p.normals()); N=lambda f,s,k=(1,1,1):noise(q*np.array(k),f,s)
        if kd=='haut':
            a,b,c=cavity(p,(5,24,110)); up=n[:,2]*.5+.5; dr=0
            if p.name=='head': loc=p.lok; dr=head_draw(loc,n)*1.0
            if p.name=='body':
                for s in(1,-1):
                    m=(q[:,1]*s>0)&(q[:,2]<300); X,Y=limb_map(q[m],[A(4,s*40,300),A(40,s*47,192),A(-42,s*50,88),A(8,s*54,20),A(52,s*58,10)],[(872,520,46),(700,605,30),(842,718,17),(752,800,15),(700,815,10)],s); d_=np.zeros(len(q)); d_[m]=look(BEIN,X-B0[0],Y-B0[1]); dr=dr+d_*(1-sst(270,300,q[:,2]))
            if p.name=='arm':
                s=np.sign(q[:,1].mean()); X,Y=limb_map(q,[A(-9,s*65,500),A(-15,s*97,390),A(0,s*109,318),A(7,s*113,284),A(12,s*118,225)],[(584,350,30),(590,470,20),(566,560,17),(518,700,11),(486,790,22)],s); dr=look(ARM_D,X-A0_[0],Y-A0_[1])*sst(-1,1,0*X+1)*np.where((q[:,2]<385)&(q[:,2]>292),0,1)
            big=.5*fbm(q,.018,3,5); t=.50+(.045 if p.name=='head' else .025)*a+.085*b+.13*c+.20*(up-.5)+.46*(oc-.70)+(.22 if p.name=='head' else .025)*np.clip(dr,-1.2,1.)+.10*big+.05*N(.6,3)
            if p.name=='head': t=t-.24*np.exp(-(((loc[:,0]-14)/16)**2+((np.abs(loc[:,1])-19)/14)**2+((loc[:,2]+3)/8)**2))
            t=np.clip(t,0,1); col=tone(t,SKIN_,XS)
            yl=np.clip(N(.05,31)*1.5+.2,0,1)[:,None]; col=col*lerp(np.ones(3),np.array([1.03,1.,.88]),yl)      # patches of older, yellower skin
            sc=np.zeros(len(q))
            if p.name=='head':      # nose and lips grey brown, inside of the ears pinkish, mouth dark
                y=np.abs(loc[:,1]); r_=352-loc[:,2]; x_=loc[:,0]; na=1.25*np.exp(-(((x_-37)/11)**2+(y/14)**2+((r_-374)/9)**2)); li=np.exp(-((r_-400)/9)**2-(y/22)**4)*(x_>16)*.65; k=np.clip(np.maximum(na,li),0,.85); g=col.mean(1,keepdims=True); col=lerp(col,g*np.array([1.30,1.02,.78]),k[:,None]); ear=np.clip((y-33)/8,0,1)*(n[:,0]>.2)*np.clip(-b+.2,0,1); col=lerp(col,g*np.array([1.5,.95,.62]),(ear*.6)[:,None]); mo=(x_>4)*(x_<36)*(y<21)*np.exp(-((r_-399)/4.)**2)*np.clip(1-oc*1.0,0,1); col=col*(1-.75*np.clip(mo*2,0,1))[:,None]
            for sp in getattr(p,'narben',[]): pass
            z=q[:,2]; kn=np.clip(b*1.2-.2,0,1)*(np.clip((274-z)/10,0,1) if p.name=='arm' else np.clip((50-z)/14,0,1)*.8 if p.name=='body' else .5*sst(-6,8,z*0+n[:,0]*10)); ell=np.exp(-((z-390)/16)**2)*(p.name=='arm')*.7+np.exp(-((z-190)/18)**2)*(p.name=='body')*.7
            col=col*lerp(np.ones(3),np.array([1.36,.98,.86]),(kn*.8)[:,None])*lerp(np.ones(3),np.array([.82,.66,.62]),(np.clip(ell+.3*np.clip(-c,0,1),0,1)*.75)[:,None])      # warm knuckles, dark joints
            po=np.clip(noise(q,1.5,91)*1.6-.5,0,1); fl_=np.clip(noise(q,.13,92)*2-.7,0,1); col=lerp(col*(1-.32*po)[:,None],col*np.array([.66,.54,.60]),fl_[:,None]*.7)      # pores, age spots
            if p.name=='head':      # war paint: two dark claw strokes over the cheek and a red bar under the eyes
                y=loc[:,1]; r_=352-loc[:,2]; fx=np.clip(n[:,0]*2,0,1); ay=np.abs(y); w_=1.5*noise(q,.4,95)
                for k in range(3): u=(r_-362)/30.; yy=15+5.5*k+5*u; d=np.abs(ay-yy); st_=np.clip((2.0-1.0*np.clip(u,0,1)-d+w_)/1.0,0,1)*(u>-.02)*(u<1.-.18*k)*np.clip(n[:,0]*2+.6,0,1); col=lerp(col,np.array([.020,.016,.013]),(st_*.82)[:,None])
                ba=np.clip((3.4-np.abs(r_-334+.10*ay)+w_)/1.6,0,1)*(ay<31)*fx*np.clip(.75+.6*N(.5,96),.2,1); col=lerp(col,np.array([.19,.022,.014]),(ba*.8)[:,None])
            mu=np.clip(.15+.9*b+.7*c+.25*(up-.5),0,1)*np.clip((oc-.45)/.35,0,1)*(p.name!='head')      # raised muscles and tendons: lighter and shinier
            p.musk=mu.astype(np.float32); p.col=col*np.array([.80,.90,.92])*(1+.34*mu-.16*np.clip(-b,0,1)*(p.name!='head'))[:,None]; p.rough=np.clip(.66-.10*a-.10*(up-.5)+.10*(1-oc)-.24*mu,.36,.85); p.metal=0*p.metal
        elif kd=='tuch':
            a,b,c=cavity(p,(4,20,90)); t=.57+.10*a+.17*b+.18*c+.42*(oc-.62)+.10*(n[:,2])+.10*N(.02,3,(1,1,.4))+.08*N(.16,7)+.06*N(.45,5)+.05*N(1.1,6,(1,1,.3)); y=np.interp(t,[0,.25,.5,.75,1.],[.045,.125,.29,.46,.64])
            z=q[:,2]; an_=((np.arctan2(q[:,1],q[:,0])+np.pi)/(2*np.pi)*48).astype(int)%48; mz=np.full(48,1e9); np.minimum.at(mz,an_,z); mz=np.convolve(np.r_[mz[-2:],mz,mz[:2]],np.ones(5)/5,'valid'); so_=np.exp(-np.maximum(z-mz[an_]+10*N(.07,61),0)/(34. if p.name in('rock','streifen') else 12.))*(p.name!='wrap')      # hems soaked dark
            lo=np.clip((210-z)/150,0,1) if p.name in('rock','streifen') else np.clip((445-z)/60,0,.6)*(p.name=='tuch'); fl=np.clip(noise(q*[1,1,.45],.035,51)*1.6-.05,0,1); di=np.clip(np.maximum(lo*.7,1.2*so_)+.5*fl,0,1)*.68; dirt=y[:,None]*np.array([.62,.40,.26])
            if p.name=='wrap': di=.35+0*y; y=y*.8; dirt=y[:,None]*np.array([.62,.40,.26])
            p.col=lerp(y[:,None]*np.array([1.,.96,.92]),dirt,di[:,None]); p.team=(1-.55*di); p.rough=0*p.rough+.92; p.metal=0*p.metal
        elif kd=='eisen' and hasattr(p,'fest'): p.col=p.col*(.62+.5*oc)[:,None]
        elif kd=='eisen':
            big=len(p.v)>1500 and p.name not in('chain','ring'); a,b,c=cavity(p,(4,18,70)) if big else (0*q[:,0],)*3; dr=0
            if hasattr(p,'blatt'): l=np.log(BL.mean(2)+.006); x,y=p.blatt.T; dr=look(l,x,y); md=np.median(dr); dr=np.clip(dr-md,-1.6,1.4)
            if p.name in('chain','ring'): nn=N(.9,7); y=.050*(1+.55*nn+.5*N(.12,8))*(.35+.75*oc)*(1+.35*n[:,2]); ru=np.clip(N(.10,9)*1.6+.25,0,.75); ed=np.clip(n[:,2]*.6+.3*nn-.25,0,1)*.6
            else: y=.052*np.exp(.62*dr)*(1+.35*a+.28*b)*(.55+.55*oc)*(1+.35*N(.3,8)); ru=np.clip((fbm(q,.06,4,9)+.3*N(.45,8)+.02)*2.2-.3*np.clip(b,0,1),0,.75); ed=np.clip(b*.75+.35*a-.45,0,1)
            y=np.clip(y,.006,.30); col=y[:,None]*np.array([1.16,1.,.88])*(1-ru)[:,None]+np.array([.105,.044,.020])*(np.clip(y/.05,.35,1.8)*ru)[:,None]; col=lerp(col,np.array([.21,.178,.150]),(ed*.6)[:,None]); k=getattr(p,'schneide',0*y); col=lerp(col,np.array([.255,.220,.188])*np.clip(1+.35*N(.3,5)+.25*a+.25*dr,.35,1.5)[:,None],(k*.85)[:,None]); p.col=col; p.metal=np.clip(.55-.4*ru-.25*k,.1,.6); p.rough=np.clip(.80-.08*ed+.10*ru-.05*k,.64,.95)
        elif kd=='haar':
            f=(.45+.75*oc); p.col=p.col*f[:,None]*(1.05 if p.name=='mane' else .8)*np.array([1.,.98,.95]); p.rough=0*p.rough+.68; p.metal=0*p.metal
            if p.name=='maehne': a,b,_=cavity(p,(4,16,40)); p.col=p.col*np.clip(1+.6*a+.4*b,.2,2.)[:,None]
        elif p.name in('tusk','tooth'):
            z=p.v[:,2]; t=(z-z.min())/np.ptp(z); st=1+.45*N(.7,61,(1,1,.12))+.35*N(1.7,62,(1,1,.15)); p.col=np.clip(lerp(np.array([.16,.085,.040]),np.array([.60,.43,.24])*(1 if p.name=='tusk' else .85),(np.clip(t,0,1)**.8)[:,None])*np.clip(st,.5,1.4)[:,None],0,1)*(.6+.4*oc)[:,None]; p.rough=0*p.rough+.45
        elif p.name=='claw': p.col=p.col*np.clip(1+.4*N(.8,5,(1,1,1)),.5,1.5)[:,None]*(.6+.5*oc)[:,None]; p.rough=0*p.rough+.45
        elif p.name=='haft': a,b,_=cavity(p,(4,16,40)); p.col=np.array([.070,.044,.028])*np.clip((1+.6*a+.35*b)*(.55+.6*oc)*(1+.4*N(.5,3,(.15,1,1))),.2,2.4)[:,None]; p.rough=0*p.rough+.82
    return P
def light_scars(P):      # pale scar tissue
    S={'body':[(A(40,54,270),A(44,34,232)),(A(26,-66,268),A(46,-52,240)),(A(24,-22,398),A(27,8,382)),(A(27,8,372),A(20,28,362)),(A(12,-54,176),A(34,-60,160))],'arm':[(A(10,s*86,470),A(-6,s*106,446)) for s in(1,-1)]+[(A(11,s*92,430),A(-8,s*109,414)) for s in(1,-1)]}
    for p in P:
        for a,b in S.get(p.name,[]):
            q=p.v/K; d=b-a; t=np.clip((q-a)@d/(d@d),0,1); m=lerp(a[None],b[None],t[:,None]); e=q-m; ax=d/np.linalg.norm(d); nn=np.nan_to_num(p.normals())[np.argmin((e**2).sum(1))]; s=np.cross(ax,nn); s/=np.linalg.norm(s); w_=np.abs(e@s+1.2*np.sin(t*9)*.6)*(1); k=np.exp(-(w_/1.7)**2)*(np.abs(e@nn)<16)*(np.linalg.norm(e,axis=1)<22)*np.sin(np.pi*np.clip(t,.02,.98))**.4; k=k*(p.normals()@nn>.2); p.col=lerp(p.col,np.array([.42,.30,.165])*np.clip(p.col.mean(1)/np.median(p.col.mean(1)),.6,1.3)[:,None],(k*.75)[:,None])
    return P
if __name__=='__main__':
    P=w.load(); [clean(p) for p in P]; P=light_scars(paint(P)); print({p.name:tuple(np.median(p.col,0).round(3)) for p in P}); pickle.dump(P,open(os.environ.get('OUT','/root/w/painted_s.pkl'),'wb'),4)
