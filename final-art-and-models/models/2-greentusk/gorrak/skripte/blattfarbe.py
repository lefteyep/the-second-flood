"""blattfarbe.py : colour and fine structure straight from the paintings: head sheet (koepfe-gorrak-b) onto the face, model sheet onto the cloth"""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G, map_coordinates as M, distance_transform_edt as E; from sd import K
B='/mnt/project-files/footmen/bilder/v3/'; S=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); lin=lambda f:(np.asarray(Image.open(B+f).convert('RGB'))/255.)**2.2
def fuell(im,ok): i=E(~ok,return_indices=True)[1]; return im[i[0],i[1]]
def hol(im,u,v): return np.stack([M(im[...,k],[v,u],order=1,mode='nearest') for k in range(3)],1) if im.ndim==3 else M(im,[v,u],order=1,mode='nearest')
def kopf(p,staerke=.92,relief=.0011):
    im=lin('koepfe-gorrak-b.png'); s=im**(1/2.2)*255; r,g,b=s.transpose(2,0,1); y=s.mean(2)
    ok=(g>=r*.90)&(y<150)&(g>b+4)|((y<95)&(np.abs(r-g)<22)&(y>22)); grau=(np.abs(r-g)<7)&(np.abs(g-b)<7)&(y>105); ok&=~grau; vv0=np.arange(im.shape[0])[:,None]; ok&=~((vv0<512)&(r>g*1.03)); ok&=y<122
    F=np.zeros(ok.shape,bool); F[425:830,120:480]=1; Q=np.zeros_like(F); Q[450:850,560:900]=1; from scipy.ndimage import binary_erosion as er
    ok=er(ok,iterations=2); f=fuell(im,ok&F); q=fuell(im,ok&Q); ly=lambda a:np.log(a.mean(2)+.004); hf,hq=[np.clip(ly(a)-G(ly(a),9),-.9,.9) for a in(f,q)]
    v=p.v; x,yy,z=v.T; n=np.nan_to_num(p.normals()); Z=[1.30,1.335,1.401,1.452,1.528,1.608,1.655,1.72,1.775]; V=[828,808,752,722,641,590,546,488,455]; vv=np.interp(z,Z,V)
    ku=np.interp(z,[1.34,1.40,1.50,1.60,1.655,1.75],[620,640,690,680,740,690]); uf=296+np.sign(yy)*np.minimum(np.abs(yy)*ku,190)
    xm=np.interp(z,[1.34,1.45,1.53,1.608,1.655,1.72],[1,1,1,1,1,1])*x.max(); us=597+(xm-x)*560
    wf=S(.25,.62,np.abs(n[:,0])*(n[:,0]>0)+.25*S(.6,.72,x)); cf,cq=hol(f,uf,vv),hol(q,us,vv); m=G(im,0) if 0 else None
    cq*=np.median(cf[wf>.8].mean(1))/np.median(cq[wf<.2].mean(1)); c=cq*(1-wf[:,None])+cf*wf[:,None]; h=hol(hq,us,vv)*(1-wf)+hol(hf,uf,vv)*wf
    a=staerke*S(.40,.52,x)*S(1.30,1.36,z)*(1-S(1.76,1.80,z)); mund=np.clip(getattr(p,'loch',0*x),0,1); a=a*(1-.9*mund)
    ziel=np.median(p.col[(a>.7)&(p.col[:,1]>p.col[:,0])].mean(1)); hast=np.median(c[(a>.7)&(c[:,1]>c[:,0])].mean(1)); print('gain',ziel/hast,ziel); c=c/hast; e=c.mean(1,keepdims=True); c=c*hast/e*e**.88*float(__import__('os').environ.get('GG','1.95'))
    c=c*np.array([1.,1.,1.]); p.col=np.clip(p.col*(1-a[:,None])+c*a[:,None],0,1); p.v=(v+n*(relief*h*a)[:,None]).astype(v.dtype); p.rough=p.rough*(1-a)+a*np.clip(.66-.10*h,.5,.85)
def tuch(p,q,klasse='tuch'):
    """fibres of the painted cloth as light/dark factor, by view"""
    im=lin('orcs-gorrak-v4-modellblatt.png'); r,g,b=im.transpose(2,0,1); ok=(r>g*2.6)&(r>.02); ok=ok if klasse=='tuch' else (g>r*.8)&(g>b*1.25)&(r<g*1.9)&(im.mean(2)<.35); l=np.log(im.mean(2)+.004); hs=[]
    n=np.nan_to_num(p.normals()); v=850-q[:,2]; W=np.clip(np.stack([n[:,0],np.abs(n[:,1]),-n[:,0]],1),0,1)**2.5+1e-4; W/=W.sum(1,keepdims=True)
    for a,b_,u in((0,540,270+q[:,1]),(540,956,790-q[:,0]),(956,1490,1226-q[:,1])):
        o=np.zeros_like(ok); o[:,a:b_]=ok[:,a:b_]; e=fuell(l,o); hs.append(hol(np.clip(e-G(e,14),-1.1,1.1),np.clip(u,a+4,b_-4),v))
    return (np.stack(hs,1)*W).sum(1)
