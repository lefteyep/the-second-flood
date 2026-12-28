"""Sculpting volume in sheet pixels (1 px = K m). X = forward, Y = his left, Z = up. Primitives only touch their own box, so fine grids stay quick."""
from ek import *
import os
FIG=os.environ.get('FIG','hyaene')
# metres per sheet pixel, front centre column, side column of x=0, ground row
K,CF,X0,ZB=dict(hyaene=(.00304,273.,755.,757.),werf=(.00304,273.,755.,757.),rufer=(.00304,273.,755.,757.),wolf=(.00304,273.,755.,757.),rauk=(.0041,228.,680.,749.),salz=(.00428,240.,625.,762.))[FIG]
def p3(px,f,y): return A(X0-px, f-CF, ZB-y)          # side px, front px, sheet row
def pc(px,y_off,y): return A(X0-px, y_off, ZB-y)
class S3:
    def __init__(s,lo,hi,vox,m=9.):
        s.vox=vox; s.lo=A(*lo); s.n=np.ceil((A(*hi)-s.lo)/vox).astype(int)+1; s.m=m
        s.ax=[(s.lo[i]+np.arange(s.n[i])*vox).astype(F) for i in range(3)]; s.d=np.full(s.n,1e3,F)
    def box_(s,lo,hi,k):
        a=[]
        for i in range(3):
            q=int(np.clip(np.floor((lo[i]-k-s.m-s.lo[i])/s.vox),0,s.n[i])); r=int(np.clip(np.ceil((hi[i]+k+s.m-s.lo[i])/s.vox)+1,0,s.n[i])); a.append(slice(q,r))
        return tuple(a)
    def off(s,sl,c): return s.ax[0][sl[0]][:,None,None]-F(c[0]), s.ax[1][sl[1]][None,:,None]-F(c[1]), s.ax[2][sl[2]][None,None,:]-F(c[2])
    def put(s,sl,d,k,op):
        D=s.d[sl]
        if D.size==0: return s
        s.d[sl]=smin(D,d,F(k)) if op=='+' else -smin(-D,d,F(k)); return s
    def ell(s,c,r,k=6,R=None,op='+'):
        c,r=A(*c),A(*r); e=np.sqrt(((np.eye(3) if R is None else R)*r)**2@np.ones(3)); sl=s.box_(c-e,c+e,k); x,y,z=s.off(sl,c)
        if R is not None: R=np.asarray(R,F); x,y,z=[R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3)]
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); return s.put(sl,(a*(a-1)/np.maximum(b,1e-6)).astype(F),k,op)
    def cap(s,a,b,ra,rb=None,k=6,sy=1.,op='+'):
        a,b=A(*a),A(*b); rb=ra if rb is None else rb; e=max(ra,rb)*max(1,1/sy); sl=s.box_(np.minimum(a,b)-e,np.maximum(a,b)+e,k); u=(b-a); L=float(u@u); x,y,z=s.off(sl,a); u=u.astype(F)
        t=np.clip((x*u[0]+y*u[1]+z*u[2])/F(L),0,1); return s.put(sl,(np.sqrt((x-t*u[0])**2+((y-t*u[1])*F(sy))**2+(z-t*u[2])**2)-(F(ra)+F(rb-ra)*t)).astype(F),k,op)
    def limb(s,pts,k=8,op='+'):
        """pts: [(point, radius fore/aft, radius sideways)]"""
        for (a,ra,wa),(b,rb,wb) in zip(pts[:-1],pts[1:]): s.cap(a,b,ra,rb,k,(ra+rb)/(wa+wb),op)
        return s
    def bx(s,c,h,k=2,R=None,rd=2.,op='+',taper=None):
        c,h=A(*c),A(*h); Ra=np.eye(3) if R is None else np.asarray(R); e=np.abs(Ra)@h*1.05; sl=s.box_(c-e,c+e,k); x,y,z=s.off(sl,c); R_=Ra.astype(F); x,y,z=[R_[0,i]*x+R_[1,i]*y+R_[2,i]*z for i in range(3)]
        q=[np.abs(v)-F(g-rd) for v,g in zip((x,y,z),h)]; o=np.sqrt(sum(np.maximum(v,0)**2 for v in q)); return s.put(sl,(o+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-F(rd)).astype(F),k,op)
    def band(s,fn,w=8.):
        """d -= fn(points) close to the surface"""
        i=np.nonzero(np.abs(s.d)<w)
        for a in range(0,len(i[0]),4000000):
            j=tuple(q[a:a+4000000] for q in i); P=np.stack([s.ax[k][j[k]] for k in range(3)],-1); s.d[j]-=fn(P).astype(F)
        return s
    def cut(s,fn,w=14.):
        """intersect with fn(points)<0, evaluated near the surface only"""
        i=np.nonzero(s.d<w)
        for a in range(0,len(i[0]),4000000):
            j=tuple(q[a:a+4000000] for q in i); P=np.stack([s.ax[k][j[k]] for k in range(3)],-1); s.d[j]=np.maximum(s.d[j],fn(P).astype(F))
        return s
    def at(s,P): return map_coordinates(s.d,((np.asarray(P)-s.lo)/s.vox).T,order=1,mode='nearest')
    def grad(s,P,e=1.5): return nrm(np.stack([s.at(P+np.eye(3)[i]*e)-s.at(P-np.eye(3)[i]*e) for i in range(3)],-1))
    def snap(s,P,off=0.,it=12):
        P=np.asarray(P,float).copy()
        for _ in range(it): P-=s.grad(P)*np.clip(s.at(P)-off,-8,8)[:,None]*.8
        return P
    def mesh(s,name,bone,col=(.5,)*3,sm=1,keep=1,**k):
        from skimage.measure import marching_cubes
        v,f,_,_=marching_cubes(np.pad(np.minimum(s.d,50),1,constant_values=50.),0.,allow_degenerate=False); v=(v-1)*s.vox+s.lo
        if keep:   # drop crumbs
            from scipy.sparse.csgraph import connected_components
            n=len(v); g=coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)); _,l=connected_components(g,False); c=np.bincount(l); big=c>=(c.max() if keep==1 else keep); ok=big[l]; m=np.cumsum(ok)-1; f=m[f[ok[f].all(1)]]; v=v[ok]
        p=Part(v*K,f,col,bone=bone,name=name,**k).orient(); return p.smooth(sm)
def px(p): return p.v/K
