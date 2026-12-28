"""textures of head 5: skin repainted from version 4, eyes, hair in strand coordinates"""
from basis import *; import cv2; from scipy import ndimage as nd; from scipy.spatial import cKDTree
S=2048; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:(lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055))(np.clip(c,0,1))
DARK,MID,HELL=np.array([.0085,.0032,.0017]),np.array([.036,.0125,.0056]),np.array([.150,.054,.021])
class Blatt:
    """the painted hair of the head sheet: colour for points on the hair, from front, side (mirrored for her right) and back"""
    def __init__(s):
        from haar import SK,EY; s.sk,s.ey=SK,EY; I=np.asarray(Image.open('/mnt/project-files/footmen/bilder/v3/yrsa-koepfe.png').convert('RGB')).astype(np.float32)/255; h=I.sum(2)/3; sat=(I[...,0]-I[...,2])/np.maximum(I[...,0],.02)
        haar=(sat>.42)&(I[...,0]<.72)|((h<.16)&(sat>.12)); skin=(I[...,0]>.55)&(sat<.52)|(h>.42); haar&=~skin; haar=nd.binary_opening(haar,iterations=1); haar=nd.binary_closing(haar,iterations=3); haar[:,:]=nd.binary_erosion(haar,iterations=2); haar[700:]=False
        ears=[(98,340,170,480),(440,340,505,480),(838,330,945,480),(1178,340,1240,490),(1540,340,1608,490)]
        for x0,y0,x1,y1 in ears: haar[y0:y1,x0:x1]&=sat[y0:y1,x0:x1]>.60
        L=lin(I); s.w=haar.astype(np.float32); lum=np.log(np.maximum(L@np.array([.3,.55,.15]),1e-4)); g=lambda a,q:cv2.GaussianBlur(a.astype(np.float32),(0,0),q); breit=g(lum*s.w,38)/np.maximum(g(s.w,38),1e-3); mitte=np.median(lum[haar]); s.L=(L*np.exp(-.55*np.clip(breit-mitte,-1.6,1.6))[...,None]).astype(np.float32); s.med=np.median(s.L[haar],0); l0=np.log(s.med@np.array([.3,.55,.15])); l1=np.log(np.maximum(s.L@np.array([.3,.55,.15]),1e-4)); fe=l1-g(l1*s.w,5)/np.maximum(g(s.w,5),1e-3); s.L=(s.med*(s.L/np.maximum((s.L@np.array([.3,.55,.15])),1e-4)[...,None]/(s.med/(s.med@np.array([.3,.55,.15]))))**.5*np.exp(np.clip(.75*(l1-l0-fe)+1.1*fe,-1.5,1.7))[...,None]).astype(np.float32); s.hoch=l1
        v=s.L[haar]; o=np.argsort(v@[.3,.55,.15]); s.lut=np.stack([v[c].mean(0) for c in np.array_split(o,64)]); s.lut=s.lut*[1.16,1.04,.74]; s.L=s.L*np.array([1.16,1.04,.74],np.float32); s.med=s.med*[1.16,1.04,.74]; print('hair of the sheet, linear, dark/mid/bright',s.lut[[3,32,60]].round(4).tolist())
    def nimm(s,P,N):
        x,y,z=P.T; py=355-(y-s.ey)/s.sk; C=np.zeros((len(P),3)); W=np.zeros(len(P)); a=np.abs(x)
        for px,w in((305+x/s.sk,np.clip(N[:,2]-.12,0,1)**1.5*sst(-.01,.03,z)),(566+(.126-z)/s.sk,np.clip(np.abs(N[:,0])-.18,0,1)**1.5*1.6),(1393-x/s.sk,np.clip(-N[:,2]-.10,0,1)**1.5*1.2)):
            q=[np.clip(py,0,940),np.clip(px,0,1671)]; m=nd.map_coordinates(s.w,q,order=1); w=w*sst(.75,1,m); C+=np.stack([nd.map_coordinates(s.L[...,i],q,order=1) for i in range(3)],1)*w[:,None]; W+=w
        return C/np.maximum(W,1e-5)[:,None],np.clip(W*7,0,1)*sst(.88,.60,N[:,1])
BL=None
def raster(U,F,X):
    """position per texel"""
    o=np.zeros((S,S,3),np.float32); m=np.zeros((S,S),bool); q=U[F]*S-.5
    for t,x in zip(q,X[F]):
        a=np.floor(t.min(0)).astype(int)-1; b=np.ceil(t.max(0)).astype(int)+2; a=np.maximum(a,0); b=np.minimum(b,S)
        if (b<=a).any(): continue
        gx,gy=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1])); d=(t[1,1]-t[2,1])*(t[0,0]-t[2,0])+(t[2,0]-t[1,0])*(t[0,1]-t[2,1])
        if abs(d)<1e-9: continue
        l0=((t[1,1]-t[2,1])*(gx-t[2,0])+(t[2,0]-t[1,0])*(gy-t[2,1]))/d; l1=((t[2,1]-t[0,1])*(gx-t[2,0])+(t[0,0]-t[2,0])*(gy-t[2,1]))/d; l2=1-l0-l1; e=-1.2/np.sqrt(abs(d)); k=(l0>=e)&(l1>=e)&(l2>=e); o[gy[k],gx[k]]=l0[k][:,None]*x[0]+l1[k][:,None]*x[1]+l2[k][:,None]*x[2]; m[gy[k],gx[k]]=True
    return o,m
def fein(kp,a,b,o):
    """fine strands: a across (metres), b along (metres) -> -1..1"""
    n=lambda f1,f2,q:kp.noise(a,b,f1,f2,q); w=.0010*n(40,9,31); a=a+w; n=lambda f1,f2,q:kp.noise(a,b,f1,f2,q); return np.tanh(.10*n(420,5,o)+.30*n(1300,6,o+1)+.85*n(2700,8,o+2))
def haarfarbe(f,h,licht):
    """f fine -1..1, h height of the lock 0..1, licht slow brightness"""
    k=np.clip(.55+.27*f+.50*(h-.55)+.20*licht,0,1)*63; return np.stack([np.interp(k,np.arange(64),BL.lut[:,i]) for i in range(3)],-1)
def malen(P,kp,zo,AU,R,say):
    C=np.zeros((S,S,3)); N=np.zeros((S,S,3)); N[...,2]=1; O=np.zeros((S,S,3)); O[...]=[1,.8,0]; hoehe=np.zeros((S,S),np.float32); staerke=np.zeros((S,S),np.float32)
    global BL; BL=Blatt()
    # ---- skin and eyes: the finished square of the faces thread, scaled into its place
    import glob; x0,y0,x1,y1=R['S']; q=lambda c:cv2.resize(np.asarray(Image.open(sorted(f for f in glob.glob(AU+f'T_*_{c}.png') if '1024' not in f and '512' not in f)[0]).convert('RGB')),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)/255.; sl=(slice(y0,y1),slice(x0,x1)); C[sl]=lin(q('C'))*[.71,.645,.61]; N[sl]=unit(q('N')*2-1); O[sl]=q('O')
    n,p,nn,u,f=P[0][:5]; X,m=raster(u,f,p); m[:,x1:]=False; x,y,z=X[m].T; e=lambda ox,oy,rx,ry:np.exp(-((np.abs(x)-ox)/rx)**2-((y-oy)/ry)**2)*sst(.02,.05,z); g=.42*e(.032,.021,.021,.013)+.34*e(.031,.043,.024,.007); C[m]=np.clip(C[m]*np.exp(g[:,None]*np.array([1.,.98,.95])),0,.8); say('skin')
    # ---- hair surface, in strand coordinates
    x0,y0,x1,y1=R['K']; T,Sg=np.meshgrid((np.arange(x0-6,x1+6)+.5-x0)/(x1-x0)*2-1,(np.arange(y0-6,y1+8)+.5-y0)/(y1-y0)); T=np.clip(T,-1,1); Sg=np.clip(Sg,0,1); h,rn,fr,_=kp.locks(T,Sg); a=T*.42+.10*np.tanh(T/.11)+rn*.013+.0025*(fr-.5)*np.sin(Sg*7+rn*5); f=fein(kp,a,Sg*.25+rn*.1,60); li=kp.noise(T,Sg,7,3,63)*.6+.35*np.tanh(rn)*sst(.02,.2,Sg)+.5*np.exp(-((Sg-.42)/.17)**2)-.9*sst(.80,1.,Sg)-.35*sst(.10,0,Sg); hh=np.clip(h,0,1); c=haarfarbe(f,hh,li); rand=sst(.03,.0,Sg); ys,xs=slice(y0-6,y1+8),slice(x0-6,x1+6)
    Pg=kp.at(T[::2,::2],Sg[::2,::2],0.,.25,0.); du=np.gradient(Pg,axis=1); dv=np.gradient(Pg,axis=0); Nn=unit(np.cross(du,dv)); from haar import C0; Nn*=np.sign((Nn*(Pg-C0)).sum(-1,keepdims=True)); Nn=unit(nd.gaussian_filter(Nn,(6,6,0))); up=lambda A:cv2.resize(A.astype(np.float32),(T.shape[1],T.shape[0]),interpolation=cv2.INTER_LINEAR); Pg,Nn=up(Pg),unit(up(Nn)); cb,wb=BL.nimm(Pg.reshape(-1,3),Nn.reshape(-1,3)); cb=cb.reshape(c.shape); wb=wb.reshape(f.shape); print('hair painted from the sheet',wb.mean().round(3))
    wb=wb*sst(1.,.93,Sg); lg=np.log(np.maximum(cb@[.3,.55,.15],1e-4)); lb=np.log(np.maximum(BL.med@[.3,.55,.15],1e-4)); c=c*.55; cb=cb*.62; wbs=cv2.GaussianBlur(wb.astype(np.float32),(0,0),4)*wb; c=c*(1-wbs[...,None])+cb*np.exp(.22*f)[...,None]*wbs[...,None]; hh=hh*(1-wbs)+np.clip(.5+.45*(lg-lb),0,1)*wbs; C[ys,xs]=c; O[ys,xs]=np.stack([np.clip(.55+.5*sst(.05,.75,hh)-.45*sst(.9,1,Sg),.15,1),.80-.14*f,.95+0*f],-1); hoehe[ys,xs]=f*.8+np.clip(h,0,1)*2.0+hh*.4; staerke[ys,xs]=.8; say('cap')
    # ---- braid strands
    x0,y0,x1,y1=R['Z']; A,B=np.meshgrid((np.arange(x0-8,min(x1+6,S))+.5-x0)/(x1-x0)*3,(np.arange(y0-8,min(y1+6,S))+.5-y0)/(y1-y0)); f=fein(kp,A*.075+.02*B,B*.62,70); bu=kp.noise(A,B,3.2,9,73); q=np.abs(np.sin(A*np.pi*5+bu*1.8+B*30)); li=.45*bu+.3*np.sin(B*60)+.35*B; c=haarfarbe(f*1.2,.0+1.0*q**.6,li*1.5)*[.90,.85,.77]; ys,xs=slice(y0-8,min(y1+6,S)),slice(x0-8,min(x1+6,S)); C[ys,xs]=c; O[ys,xs]=np.stack([np.clip(.55+.5*q**.6,0,1),.80-.14*f,.95+0*f],-1); hoehe[ys,xs]=f*.5+q**.6*1.2; staerke[ys,xs]=.8
    x0,y0,x1,y1=R['L']; A,B=np.meshgrid((np.arange(x0-8,x1+8)+.5-x0)/(x1-x0),(np.arange(y0-8,min(y1+6,S))+.5-y0)/(y1-y0)); f=fein(kp,A*.055,B*.25,80); q=.5+.5*np.tanh(.8*kp.noise(A,B,22,2.0,85)+1.0*kp.noise(A,B,70,3,86)+.9*kp.noise(A,B,150,4,87)); li=.9*np.tanh(kp.noise(A,B,5,1.0,83))+.5*np.sin(B*7+A*20); c=haarfarbe(f*1.3,.42+.48*q,li*.8+.35)*[.90,.85,.77]; ys,xs=slice(y0-8,min(y1+6,S)),slice(x0-8,x1+8); C[ys,xs]=c; O[ys,xs]=np.stack([.70+.30*q,.82-.12*f,.95+0*f],-1); hoehe[ys,xs]=f*.8+q*1.6; staerke[ys,xs]=.8
    gx=cv2.Sobel(hoehe,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hoehe,cv2.CV_32F,0,1,ksize=3)/8; k=staerke>0; k=nd.binary_erosion(k,iterations=2); st=np.array([1.5]); 
    # texture u and v against the surface: green up
    N[k]=unit(np.stack([-gx[k]*staerke[k]*1.7,gy[k]*staerke[k]*1.7,np.ones(k.sum())],-1)); 
    rest=(C.sum(2)==0); ix=nd.distance_transform_edt(rest,return_indices=True)[1]
    for A in(C,N,O): A[...]=A[ix[0],ix[1]]
    return dict(C=srgb(C),N=N*.5+.5,O=np.clip(O,0,1))
