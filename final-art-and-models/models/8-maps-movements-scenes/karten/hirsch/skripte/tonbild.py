import sys,importlib; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from form import *; from PIL import Image
@njit(parallel=True,fastmath=True)
def bild(A,W,H,o,R,U,F,hoch):
    n=len(A); B=np.zeros((H,W,3),np.uint8)
    for j in prange(H):
        for i in range(W):
            a=(i-W/2)/H*hoch; b=(H/2-j)/H*hoch; x,y,z=o+R*a+U*b; t=0.; tr=False
            for _ in range(110):
                D=feld(x+F[0]*t,y+F[1]*t,z+F[2]*t,A,0,n); yb=y+F[1]*t; D=min(D,yb)
                if D<.06: tr=True; break
                t+=D*.85
                if t>420: break
            if not tr: B[j,i]=np.array([108,110,114],np.uint8); continue
            X,Y,Z=x+F[0]*t,y+F[1]*t,z+F[2]*t; e=.12
            if Y<.12: nx,ny,nz=0.,1.,0.; al=.55
            else:
                nx=feld(X+e,Y,Z,A,0,n)-feld(X-e,Y,Z,A,0,n); ny=feld(X,Y+e,Z,A,0,n)-feld(X,Y-e,Z,A,0,n); nz=feld(X,Y,Z+e,A,0,n)-feld(X,Y,Z-e,A,0,n); l=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx/=l;ny/=l;nz/=l; al=.78
            ao=1.
            for s in (1.5,4.,9.): ao*=min(1.,max(.35,.35+.65*feld(X+nx*s,Y+ny*s,Z+nz*s,A,0,n)/s))
            dl=max(0.,-.55*nx+.62*ny+.56*nz); v=al*((.30+.18*ny)*ao+.72*dl*(.4+.6*ao)); g=min(255.,255*max(0.,v)**.62)
            B[j,i,0]=int(g);B[j,i,1]=int(g*.97);B[j,i,2]=int(g*.93)
    return B
def blick(ri,ziel,hoch,W=820,H=760):
    F=V(*ri);F/=np.linalg.norm(F);R=np.cross(F,V(0,1,0));R/=np.linalg.norm(R);U=np.cross(R,F); return Image.fromarray(bild(A,W,H,V(*ziel)-F*200,R,U,F,hoch))
if __name__=='__main__':
    T=[blick((0,-.03,-1),(5,86,0),190),blick((-1,-.05,0),(0,86,10),190),blick((-d[0],-.05,-d[2]),(45,86,14),190),blick((-d[0],.02,-d[2]),(48,84,20),62),blick(np.cross(d,V(0,1,0))*V(1,0,1),(50,82,22),62),blick((.2,-.22,-1),(5,86,0),190)]
    W=Image.new('RGB',(2460,1520))
    for i,b in enumerate(T): W.paste(b,(i%3*820,i//3*760))
    W.save('tonbild.jpg',quality=90)
