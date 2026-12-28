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
        L=lin(I); s.w=haar.astype(np.float32); lum=np.log(np.maximum(L@np.array([.3,.55,.15]),1e-4)); g=lambda a,q:cv2.GaussianBlur(a.astype(np.float32),(0,0),q); breit=g(lum*s.w,38)/np.maximum(g(s.w,38),1e-3); mitte=np.median(lum[haar]); s.L=(L*np.exp(-.55*np.clip(breit-mitte,-1.6,1.6))[...,None]).astype(np.float32); s.med=np.median(s.L[haar],0); l0=np.log(s.med@np.array([.3,.55,.15])); l1=np.log(np.maximum(s.L@np.array([.3,.55,.15]),1e-4)); fe=l1-g(l1*s.w,5)/np.maximum(g(s.w,5),1e-3); s.L=(s.med*(s.L/np.maximum((s.L@np.array([.3,.55,.15])),1e-4)[...,None]/(s.med/(s.med@np.array([.3,.55,.15]))))**.5*np.exp(np.clip(.62*(l1-l0-fe)+1.0*fe,-1.6,1.6))[...,None]).astype(np.float32); s.hoch=l1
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
    n=lambda f1,f2,q:kp.noise(a,b,f1,f2,q); w=.0009*n(120,14,31); a=a+w; n=lambda f1,f2,q:kp.noise(a,b,f1,f2,q); return np.tanh(.40*n(420,9,o)+.62*n(1000,14,o+1)+.75*n(2100,20,o+2))
def haarfarbe(f,h,licht):
    """f fine -1..1, h height of the lock 0..1, licht slow brightness"""
    k=np.clip(.46+.42*f+.40*(h-.55)+.16*licht,0,1)*63; return np.stack([np.interp(k,np.arange(64),BL.lut[:,i]) for i in range(3)],-1)
def malen(P,kp,zo,AU,R,say):
    C=np.zeros((S,S,3)); N=np.zeros((S,S,3)); N[...,2]=1; O=np.zeros((S,S,3)); O[...]=[1,.8,0]; hoehe=np.zeros((S,S),np.float32); staerke=np.zeros((S,S),np.float32)
    global BL; BL=Blatt()
    # ---- skin
    n,p,nn,u,f=P[0][:5]; X,m=raster(u,f,p); say('raster'); alt=lambda c:np.asarray(Image.open(G+f'T_YrsaKopf_{c}_2048.png').convert('RGB'))/255.; c=lin(alt('C')); X=X[m]; c=c[m]; L=lm('s1.jpg0.png')[:468]; pos=np.c_[(L[:,0]-65)*K,(895-L[:,1])*K-HY]
    x,y,z=X.T; g=lambda px,py,rx,ry:np.exp(-((x-px)/rx)**2-((y-py)/ry)**2)*sst(-.02,.02,z); YY=c@[.3,.55,.15]; med=np.median(YY)
    sat=(c[:,0]-c[:,2])/np.maximum(c[:,0],1e-4)
    # broad, warm light skin; keep pores and dirt, calm the wrinkles of the jaw
    lo=np.zeros((S,S,3),np.float32); lo[m]=c; ma=m.astype(np.float32); bl=lambda im,s:np.dstack([cv2.GaussianBlur(im[...,i],(0,0),s) for i in range(3)])/np.maximum(cv2.GaussianBlur(ma,(0,0),s),1e-3)[...,None]; b1=bl(lo,9)[m]; det=np.log((c+.004)/(b1+.004)).mean(1)
    haarig=sst(.055,.030,b1@[.3,.55,.15])*sst(.05,.065,y)*1.      # painted hairline
    c=c*[1.36,1.27,1.17]
    ey=[pos[[33,133]].mean(0),pos[[362,263]].mean(0)]; no=pos[4]; mu=(pos[13]+pos[14])/2 if np.abs(pos[13]).sum()>0 else pos[14]; al=(pos[129]+pos[358])/2
    rot=np.clip(.85*g(-.043,al[1]+.006,.021,.016)+.85*g(.043,al[1]+.006,.021,.016)+.95*g(no[0],no[1],.012,.011)+.45*g(0,no[1]+.022,.011,.02)+.30*g(0,pos[152][1]+.012,.022,.012)+.7*sst(.068,.078,np.abs(x))*sst(.03,.01,z)*sst(-.08,-.05,y)*sst(.06,.04,y),0,1)*(.8+.35*np.tanh(kp.noise(x,y,130,130,41)+.4*kp.noise(x,y,420,420,42))); c=c*np.exp(rot[:,None]*np.array([.10,-.24,-.24]))
    for e in ey: c=c*np.exp(-g(e[0],e[1]-.009,.016,.005)[:,None]*np.array([.10,.26,.20]))
    # softer: shadow under the cheek and jaw painted in v4 was made for the old wide jaw
    kinn=sst(-.052,-.075,y)*sst(.0,.03,z)*sst(.02,.05,np.abs(x)); c=c*np.exp(kinn[:,None]*.22)
    # lips: fuller and redder
    d=np.abs(x-mu[0]); lp=g(mu[0],mu[1]-.001,.0235,.0072)**.5; lp=sst(.58,.80,lp)*sst(.05,.07,z); c=c*np.exp(lp[:,None]*np.array([.10,-.30,-.24]))
    # brows: warm brown and lighter
    br=np.zeros(len(x))
    for q in([70,63,105,66,107],[300,293,334,296,336]): 
        for a_,b_ in zip(q[:-1],q[1:]): A,B=pos[a_],pos[b_]; t=np.clip(((x-A[0])*(B-A)[0]+(y-A[1])*(B-A)[1])/((B-A)**2).sum(),0,1); br=np.maximum(br,np.exp(-(((x-A[0]-t*(B-A)[0])**2+(y+.0015-A[1]-t*(B-A)[1])**2)/.0052**2)))
    dk=sst(.9,.45,c@[.3,.55,.15]/(np.median(c@[.3,.55,.15])))*sst(.35,.8,br)*(z>.03); c=c*(1-dk[:,None]*.55)+np.array([.085,.040,.020])*dk[:,None]*.55
    # hairline: grey stubble becomes copper hair roots
    hl=sst(.16,.07,b1@[.3,.55,.15])*np.maximum(sst(.062,.074,y),sst(.0,-.02,z)*(np.abs(x)<.068)); ff=fein(kp,x+y*.3,y+z,33); c=c*(1-hl[:,None])+haarfarbe(ff,np.full(len(x),.45),0*x-.25)*hl[:,None]
    # two old cuts on her left cheek, thin and red, as on the sheet
    for A,B,wd,st in(((.036,.012),(.030,-.010),.0007,.8),((.047,.004),(.039,-.028),.0005,.55)):
        A,B=np.array(A),np.array(B); t=np.clip(((x-A[0])*(B-A)[0]+(y-A[1])*(B-A)[1])/((B-A)**2).sum(),0,1); dd=np.hypot(x-A[0]-t*(B-A)[0]+.0006*np.sin(t*9),y-A[1]-t*(B-A)[1]); k=np.exp(-(dd/(wd*(1.1-t*.6)))**2)*st*(z>.02)*sst(0,.1,t)*sst(1,.85,t); c=c*np.exp(k[:,None]*np.array([-.25,-1.25,-1.1]))+0*c
    C[m]=np.clip(c,0,.62); Na=alt('N')*2-1; ru=.55+.45*np.maximum(np.maximum(g(ey[0][0],ey[0][1],.02,.014),g(ey[1][0],ey[1][1],.02,.014)),np.maximum(g(0,mu[1],.028,.010),g(no[0],no[1],.02,.02))); q=Na[m]; q[:,:2]*=(ru*np.where(hl>.5,.5,1))[:,None]; N[m]=unit(q); O[m]=alt('O')[m]*[1,1,0]; o_=O[m]; o_[:,0]=np.clip(o_[:,0]*1.0+.05,0,1); o_[:,1]=.56-.10*g(no[0],no[1],.012,.014)-.10*lp-.05*g(0,.05,.04,.02)+.25*hl; O[m]=o_; say('skin')
    # ---- eyes
    for i,(c0,r) in enumerate(AU):
        x0,y0,x1,y1=R['A'][i]; gx,gy=np.meshgrid(np.linspace(-1,1,x1-x0),np.linspace(1,-1,y1-y0)); q=np.hypot(gx,gy)*np.sin(1.25)*r; th=np.arctan2(gy,gx); ir=.0068; n1=kp.noise(th*3,q*300,4.,1.,50+i); c=np.array([.27,.205,.165])*(1-.35*sst(.007,.012,q))[...,None]; ad=np.exp(-(kp.noise(gx,gy,9,9,52)/.10)**2)*sst(.0065,.011,q); c=c*(1-ad[...,None]*np.array([.1,.4,.4])); t=q/ir; iris=np.array([.062,.047,.034])*(1+.45*np.tanh(n1))[...,None]*np.interp(t,[0,.36,.5,.8,1],[.9,1.5,1.15,.8,.25])[...,None]*np.interp(t,[.36,.6,1],[1,1,1])[...,None]; iris=iris+np.array([.022,.010,.0])*np.exp(-((t-.45)/.13)**2)[...,None]; k=sst(ir*1.06,ir*.94,q)[...,None]; c=c*(1-k)+iris*k; c=c*(1-sst(.0023,.0019,q)[...,None]*.985)
        py=gy*np.sin(1.25)*r; c=c*(1-.72*sst(.0008,.0052,py))[...,None]; C[y0:y1,x0:x1]=np.clip(c,0,1); O[y0:y1,x0:x1]=[.8,.30,0]; N[y0:y1,x0:x1]=[0,0,1]
    # ---- hair surface, in strand coordinates
    x0,y0,x1,y1=R['K']; T,Sg=np.meshgrid((np.arange(x0-6,x1+6)+.5-x0)/(x1-x0)*2-1,(np.arange(y0-6,y1+8)+.5-y0)/(y1-y0)); T=np.clip(T,-1,1); Sg=np.clip(Sg,0,1); h,rn,fr,_=kp.locks(T,Sg); a=T*.30+rn*.013+.006*(fr-.5)*np.sin(Sg*7+rn*5); f=fein(kp,a,Sg*.25+rn*.1,60); li=kp.noise(T,Sg,7,3,63)*.6+.35*np.tanh(rn)*sst(.02,.2,Sg)+.5*np.exp(-((Sg-.42)/.17)**2)-.9*sst(.80,1.,Sg)-.35*sst(.10,0,Sg); hh=np.clip(h,0,1); c=haarfarbe(f,hh,li); rand=sst(.03,.0,Sg); ys,xs=slice(y0-6,y1+8),slice(x0-6,x1+6)
    Pg=kp.at(T[::2,::2],Sg[::2,::2],0.,.25,0.); du=np.gradient(Pg,axis=1); dv=np.gradient(Pg,axis=0); Nn=unit(np.cross(du,dv)); from haar import C0; Nn*=np.sign((Nn*(Pg-C0)).sum(-1,keepdims=True)); Nn=unit(nd.gaussian_filter(Nn,(6,6,0))); up=lambda A:cv2.resize(A.astype(np.float32),(T.shape[1],T.shape[0]),interpolation=cv2.INTER_LINEAR); Pg,Nn=up(Pg),unit(up(Nn)); cb,wb=BL.nimm(Pg.reshape(-1,3),Nn.reshape(-1,3)); cb=cb.reshape(c.shape); wb=wb.reshape(f.shape); print('hair painted from the sheet',wb.mean().round(3))
    wb=wb*sst(1.,.93,Sg); lg=np.log(np.maximum(cb@[.3,.55,.15],1e-4)); lb=np.log(np.maximum(BL.med@[.3,.55,.15],1e-4)); wbs=cv2.GaussianBlur(wb.astype(np.float32),(0,0),4)*wb; c=c*(1-wbs[...,None])+cb*np.exp(.22*f)[...,None]*wbs[...,None]; hh=hh*(1-wbs)+np.clip(.5+.45*(lg-lb),0,1)*wbs; C[ys,xs]=c; O[ys,xs]=np.stack([np.clip(.55+.5*sst(.05,.75,hh)-.45*sst(.9,1,Sg),.15,1),.80-.14*f,.95+0*f],-1); hoehe[ys,xs]=f*1.0+np.clip(h,0,1)*1.2+hh*.3; staerke[ys,xs]=.8; say('cap')
    # ---- braid strands
    x0,y0,x1,y1=R['Z']; A,B=np.meshgrid((np.arange(x0-8,min(x1+6,S))+.5-x0)/(x1-x0)*3,(np.arange(y0-8,min(y1+6,S))+.5-y0)/(y1-y0)); f=fein(kp,A*.075+.02*B,B*.62,70); bu=kp.noise(A,B,3.2,9,73); q=np.abs(np.sin(A*np.pi*5+bu*1.8+B*30)); li=.45*bu+.3*np.sin(B*60)+.35*B; c=haarfarbe(f*1.3,-.05+1.0*q**.6,li); ys,xs=slice(y0-8,min(y1+6,S)),slice(x0-8,min(x1+6,S)); C[ys,xs]=c; O[ys,xs]=np.stack([np.clip(.55+.5*q**.6,0,1),.80-.14*f,.95+0*f],-1); hoehe[ys,xs]=f*.5+q**.6*1.2; staerke[ys,xs]=.8
    x0,y0,x1,y1=R['L']; A,B=np.meshgrid((np.arange(x0-8,x1+8)+.5-x0)/(x1-x0),(np.arange(y0-8,min(y1+6,S))+.5-y0)/(y1-y0)); f=fein(kp,A*.045,B*.12,80); li=.9*np.tanh(kp.noise(A,B,9,1.2,83))+.3*sst(.4,1,B); c=haarfarbe(f*1.3,.62+0*f,li); ys,xs=slice(y0-8,min(y1+6,S)),slice(x0-8,x1+8); C[ys,xs]=c; O[ys,xs]=np.stack([.95+0*f,.80-.14*f,.95+0*f],-1); hoehe[ys,xs]=f*.5; staerke[ys,xs]=.7
    gx=cv2.Sobel(hoehe,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hoehe,cv2.CV_32F,0,1,ksize=3)/8; k=staerke>0; k=nd.binary_erosion(k,iterations=2); st=np.array([1.5]); 
    # texture u and v against the surface: green up
    N[k]=unit(np.stack([-gx[k]*staerke[k]*1.7,gy[k]*staerke[k]*1.7,np.ones(k.sum())],-1)); 
    rest=(C.sum(2)==0); ix=nd.distance_transform_edt(rest,return_indices=True)[1]
    for A in(C,N,O): A[...]=A[ix[0],ix[1]]
    return dict(C=srgb(C),N=N*.5+.5,O=np.clip(O,0,1))
