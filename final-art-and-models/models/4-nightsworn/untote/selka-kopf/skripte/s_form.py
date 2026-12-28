"""Selka: skull sculpted after the painted front and side view. Head frame in cm: x her left, a forward, b up, origin between the eye sockets.
python3 s_form.py [voxel cm]  writes form.npz with skull, jaw, teeth, wax in the frame of the figure (cm: x left, y back, z up from 2.33 m)"""
import sys,numpy as np; from skimage.measure import marching_cubes; from scipy.ndimage import map_coordinates,gaussian_filter
H=float(sys.argv[1]) if len(sys.argv)>1 else .16; f32=np.float32; TH=np.radians(36.); C0=np.array([1.4,4.7,8.5]); FW=np.array([0,-np.cos(TH),np.sin(TH)]); UP=np.array([0,np.sin(TH),np.cos(TH)]); BA=np.stack([[1.,0,0],FW,UP])
welt=lambda p:C0+np.asarray(p)@BA; kopf=lambda w:(np.asarray(w)-C0)@BA.T
def rx(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
class Gitter:
    def __init__(s,lo,hi,h): s.lo=np.array(lo,float); s.h=h; s.n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; s.ax=[(s.lo[i]+np.arange(s.n[i])*h).astype(f32) for i in range(3)]; s.P=np.meshgrid(*s.ax,indexing='ij',sparse=True)
    def ell(s,c,r,R=None):
        q=[s.P[i]-f32(c[i]) for i in range(3)]
        if R is not None: q=[sum(q[j]*f32(R[j,i]) for j in range(3)) for i in range(3)]
        k0=np.sqrt(sum((q[i]/f32(r[i]))**2 for i in range(3))); k1=np.sqrt(sum((q[i]/f32(r[i]**2))**2 for i in range(3))); return k0*(k0-1)/(k1+f32(1e-6))
    def box(s,c,h,r,R=None):
        q=[s.P[i]-f32(c[i]) for i in range(3)]
        if R is not None: q=[sum(q[j]*f32(R[j,i]) for j in range(3)) for i in range(3)]
        q=[np.abs(q[i])-f32(h[i]-r) for i in range(3)]; return np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-f32(r)
    def tube(s,pts,rad,k=.4,fl=(1,1,1)):
        d=None
        for (a,b,ra,rb) in zip(pts[:-1],pts[1:],rad[:-1],rad[1:]):
            a,b=[np.array(t,float)/fl for t in(a,b)]; e=b-a; q=[s.P[i]/f32(fl[i])-f32(a[i]) for i in range(3)]; t=np.clip(sum(q[i]*f32(e[i]) for i in range(3))/f32(e@e),0,1); g=np.sqrt(sum((q[i]-t*f32(e[i]))**2 for i in range(3)))-(f32(ra)+t*f32(rb-ra)); d=g if d is None else smin(d,g,k)
        return d
def netz(d,lo,h):
    v,f,n,_=marching_cubes(d,0.,spacing=(h,)*3); return v+lo,f[:,::-1],n
def spiegel(d): return np.concatenate([d[:0:-1],d],0)        # half with x >= 0 to the whole
def bogen(ph,hw,front,back): return np.array([hw*np.sin(ph),back+(front-back)*np.cos(ph)])
def zaehne(g,hw,front,back,b0,b1,sg,n=7):
    """one side of a row: slightly uneven, longer in front, roots visible"""
    d=None; rg=np.random.default_rng(3+sg); w=np.array([1.0,.88,.95,.9,.95,1.15,1.1])*(1. if sg<0 else .86); s=.03; phs=np.linspace(0,1.45,400); ar=bogen(phs,hw,front,back).T; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ar,axis=0),axis=1))]
    for i in range(n):
        m=np.interp(s+w[i]/2,L,phs); c=bogen(m,hw,front,back); s+=w[i]+.05; t=bogen(m+.02,hw,front,back)-c; al=np.degrees(np.arctan2(t[1],t[0])); th=[.36,.36,.45,.48,.5,.62,.62][i]; ln=(b1-b0)*[1.,.94,1.08,.92,.88,.82,.78][i]+rg.normal()*.05; R=rz(al)@rx(sg*-4+rg.normal()*3); mid=(c[0],c[1],b0+ln*.5)
        e=smax(g.box(mid,(w[i]*.47,th,abs(ln)*.5+.25),.26,R),g.ell(mid,(w[i]*.60,th*1.25,abs(ln)*.78),R),.12); d=e if d is None else np.minimum(d,e)
    return d
def schaedel(h=H,haut=False):
    g=Gitter((0,-21.5,-18.6),(10.6,7.2,12.),h); E,T=g.ell,g.tube
    d=E((0,-8,2.6),(8.3,12.,8.2)); d=smin(d,E((0,-1.6,4.0),(6.9,5.7,5.4)),2.5); d=smax(d,-E((10.2,-2.0,1.2),(3.0,4.2,5.0)),1.6); d=smin(d,E((0,-8.5,-3.6),(6.0,6.0,3.4)),2.)
    d=smin(d,E((0,0.4,-5.4),(4.6,3.9,4.6)),1.6); d=smin(d,E((4.9,.2,-1.6),(2.7,2.6,4.2)),1.4)
    d=smin(d,T([(.8,4.0,3.0),(3.3,4.35,3.05),(5.9,2.9,1.7),(6.9,1.0,-.4),(6.3,1.2,-3.2)],[.85,.90,.85,.80,.95],.7),1.0)
    d=smin(d,T([(2.6,3.4,-3.7),(4.9,2.6,-4.4),(6.9,.1,-4.2),(8.2,-3.6,-3.7),(8.2,-7.0,-3.2),(7.4,-9.3,-3.0)],[1.0,1.35,1.15,.62,.60,.85],.7),1.0)
    d=smin(d,T([(0,3.9,2.4),(0,4.35,.4),(0,5.0,-1.9)],[.95,.82,.55],.5),.8); d=smin(d,E((7.0,-10.4,-5.0),(1.5,1.6,2.4)),1.2)
    # upper jaw with the bed of the teeth
    ar=[tuple(bogen(p,3.2,4.0,-1.6))+(-8.7,) for p in np.linspace(0,1.4,7)]; d=smin(d,T(ar,[.95]*7,.3,(1,1,1.25)),1.1)
    d=smax(d,-E((6.2,1.9,-7.6),(2.1,2.9,2.5)),1.2); d=smax(d,-E((0,-1.0,-10.6),(2.35,4.2,2.6)),.5)
    if haut: d=d-f32(.30)
    k=.86 if haut else 1.
    d=smax(d,-smin(E((4.0,4.0,-.05),(2.85*k,3.3,2.5*k),rz(-14)@rx(-8)),E((3.2,.4,-.1),(2.0*k,3.4,1.8*k)),1.),.55 if not haut else .8)
    d=smax(d,-np.minimum(E((.86,5.6,-4.4),(1.15*k,3.6,2.0*k),rx(8)),E((0,5.6,-2.9),(1.0*k,3.4,1.7*k))),.30); d=smin(d,T([(0,2.6,-2.6),(0,3.6,-5.6)],[.10,.18],.2),.2)
    if haut:
        d=smin(d,T([(1.2,4.9,3.7),(3.2,5.0,3.3),(5.6,3.7,1.8)],[.42,.50,.32],.4),.6)          # frowning brow, inner end high
        d=smin(d,T([(1.3,3.7,-1.9),(3.6,3.7,-2.35),(6.0,2.2,-1.5)],[.32,.42,.35],.4),.6); d=smin(d,T([(1.6,3.2,1.2),(3.8,3.4,1.75),(6.0,2.0,.8)],[.30,.34,.30],.4),.5)     # dried lids
        d=smin(d,T([(.4,4.9,-8.0),(2.2,4.3,-8.3),(3.6,2.2,-8.6),(4.6,-.6,-9.3)],[.45,.50,.50,.45],.4),.6)     # lip drawn back
        d=smin(d,E((6.3,-3.9,-10.6),(.85,3.9,7.6),rx(-20)),1.8); d=smin(d,T([(6.6,-.2,-4.6),(6.0,-.4,-9.0),(5.9,-2.6,-14.8)],[.6,.45,.45],.5),1.2)       # cheek stretched over the hollow
    return g,d
def ohr(g):
    o=g.ell((8.9,-10.4,-4.6),(.62,1.75,2.7),rx(-14)@rz(-24)); o=smax(o,-g.ell((9.5,-10.0,-4.2),(.62,1.05,1.8),rx(-14)@rz(-24)),.25); return smin(o,g.ell((8.2,-9.6,-5.0),(1.1,.7,1.2)),.5)
AUF=22.; GEL=np.array([0,-9.0,-4.2])
def kiefer(h=H,haut=False):
    g=Gitter((0,-11.5,-19.2),(9.6,7.4,-2.6),h); T,E=g.tube,g.ell; o=.28 if haut else 0.
    d=T([(0,4.0,-16.2),(2.3,3.4,-16.2),(4.5,.4,-15.3),(6.1,-3.6,-14.0),(6.7,-7.0,-12.2)],[1.5,1.5,1.35,1.3,1.35],.6,(.85,1,1.2))
    d=smin(d,T([(6.6,-6.6,-12.0),(6.8,-8.0,-8.2),(6.7,-9.0,-4.6)],[1.5,1.3,.95],.6,(.62,1,1)),1.); d=smin(d,T([(6.5,-5.0,-11.8),(6.6,-5.0,-8.4),(6.4,-4.7,-5.6)],[1.35,.95,.45],.6,(.55,1,1)),1.1); d=smin(d,E((0,4.7,-17.0),(2.2,1.25,1.15)),.9); d=smin(d,E((1.5,4.6,-17.2),(1.,.9,.8)),.6)
    ar=[tuple(bogen(p,3.15,3.9,-1.9))+(-14.4,) for p in np.linspace(0,1.4,7)]; d=smin(d,T(ar,[.85]*7,.3,(1,1,1.4)),.9)-f32(o)
    if haut: d=smin(d,T([(0,5.0,-14.6),(2.2,4.2,-14.5),(3.9,1.4,-14.2),(5.0,-1.8,-13.6)],[.34,.38,.40,.4],.4),.6); d=smin(d,E((6.4,-5.6,-9.6),(.65,2.6,4.0)),1.2)
    return g,d
def rauschen(p,fr,seed,okt=3):
    """smooth noise on points, -1..1"""
    r=np.random.default_rng(seed); g=gaussian_filter(r.normal(size=(48,)*3).astype(f32),.8,mode='wrap'); g/=g.std()*2; o=0; a=1.; s=0
    for k in range(okt): o=o+a*map_coordinates(g,(np.asarray(p)*fr*2**k+k*7.3).T,order=1,mode='grid-wrap'); s+=a*a; a*=.5
    return o/np.sqrt(s)
naht=lambda p:-.15+.30*rauschen(p,.7,31,2)          # edge of the skin: her right side (x below) keeps it
def oeffnen(p,s=1): R=rx(-AUF*s); return (np.asarray(p)-GEL)@R.T+GEL
if __name__=='__main__':
    import time; t0=time.time(); out={}
    def ganz(fn,name):
        g,b=fn(H); _,s=fn(H,True)
        if name=='schaedel': s=smin(s,ohr(g),.5)
        B,S=spiegel(b),spiegel(s); lo=np.array([-g.ax[0][-1],g.lo[1],g.lo[2]]); n=B.shape; ax=[(lo[i]+np.arange(n[i])*H).astype(f32) for i in range(3)]; c=4
        gr=np.stack(np.meshgrid(*[a[::c] for a in ax],indexing='ij'),-1); nh=naht(gr.reshape(-1,3)).reshape(gr.shape[:3]); ii=np.meshgrid(*[np.arange(m)/c for m in n],indexing='ij',sparse=True); nh=map_coordinates(nh.astype(f32),np.stack(np.broadcast_arrays(*ii)).reshape(3,-1),order=1,mode='nearest').reshape(n)
        sk=smax(S,ax[0][:,None,None]-nh,.10); D=np.minimum(B,sk); v,f,nn=netz(D,lo,H); q=((v-lo)/H).T; hb=map_coordinates(B,q,order=1); return v,f,nn,hb
    for fn,name in((schaedel,'schaedel'),(kiefer,'kiefer')): v,f,nn,hb=ganz(fn,name); out.update({name+'_v':v,name+'_f':f,name+'_n':nn,name+'_h':hb}); print(name,len(f),round(time.time()-t0,1),flush=True)
    hz=min(H,.10)
    for name,a in(('zahn_o',(3.35,4.35,-1.6,-9.3,-11.35,-1)),('zahn_u',(3.2,4.1,-1.9,-14.0,-12.1,1))):
        g=Gitter((-.0,-3.,min(a[3],a[4])-1),(4.6,5.6,max(a[3],a[4])+1),hz); d=zaehne(g,*a); v,f,nn=netz(d,g.lo,hz); m=v*[-1,1,1]; out.update({name+'_v':np.r_[v,m],name+'_f':np.r_[f,f[:,::-1]+len(v)],name+'_n':np.r_[nn,nn*[-1,1,1]]}); print(name,len(f)*2)
    # throat: closed thin bowl behind the teeth, so that the mouth stays deep and dark from every side
    u=np.linspace(-1,1,41)[:,None]*np.pi/2; w=np.linspace(-1,1,31)[None]*np.pi/2; X=4.9*np.sin(u)*np.cos(w*.55); A=-.6-7.2*np.cos(u)**.8*np.cos(w)**.7-1.6*(1-np.sin(w))/2; B=-13.0+6.2*np.sin(w); g=np.stack(np.broadcast_arrays(X,A,B),-1); a_,b_=g.shape[:2]; k=(np.arange(a_-1)[:,None]*b_+np.arange(b_-1)[None]).ravel(); f=np.concatenate([np.stack([k,k+1,k+b_+1],1),np.stack([k,k+b_+1,k+b_],1)]); v=g.reshape(-1,3); v2=v+[0,-.12,0]; fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f if fn[:,1].mean()>0 else f[:,::-1]; out.update(rachen_v=np.r_[v,v2],rachen_f=np.r_[f,f[:,::-1]+len(v)])
    np.savez('form.npz',**out); print(round(time.time()-t0,1))
