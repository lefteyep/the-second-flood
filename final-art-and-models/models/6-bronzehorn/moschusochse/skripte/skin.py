"""The bare animal (what the wool grows on)."""
from base import *
# head frame: poll -> muzzle
P0=np.array([.99,0,1.375]); AX=nrm(np.array([.60,0,-.80])); FR=np.array([-AX[2],0,AX[0]]); LAT=np.array([0,1.,0])
HS=1.14
EYE=(.235,.128,.040)
def hp(u,y,w): return P0+(AX*u+LAT*y+FR*w)*HS
def up(v): return P0+(np.asarray(v)-P0)*HS
def hp0(u,y,w): return P0+AX*u+LAT*y+FR*w     # u along the head, y to its left, w out of the forehead
RH=np.stack([AX,LAT,FR],1)
def torso(vox=.012):
    V=Vol((-1.5,-.75,.25),(1.25,.78,2.3),vox); x,y,z=V.grid()
    T=np.array([[-1.14,1.0,.10,.12],[-1.06,1.01,.27,.26],[-.85,1.03,.38,.36],[-.5,1.04,.43,.41],[-.1,1.09,.46,.42],[.22,1.215,.565,.43],[.47,1.34,.65,.435],[.70,1.345,.575,.385],[.90,1.245,.375,.275],[1.02,1.24,.12,.12]])
    q=[PchipInterpolator(T[:,0],T[:,i],extrapolate=True)(np.clip(V.x,-1.14,1.02))[:,None,None].astype(F) for i in (1,2,3)]
    a=np.sqrt((y/q[2])**2+((z-q[0])/q[1])**2); d=(a-1)*np.minimum(q[1],q[2])/np.maximum(1,1); ex=np.maximum(np.maximum(-1.14-V.x,V.x-1.02),0)[:,None,None]; V.d=np.sqrt(np.maximum(d,0)**2+ex**2)+np.minimum(d,0); V.d=gaussian_filter(V.d,2.); return V
def head(vox=.0048):
    hp=hp0; O_=P0-np.array([.99,0,1.375]); V=Vol(O_+(.66,-.30,.58),O_+(1.66,.30,1.62),vox); X,Y,Z=np.meshgrid(V.x-P0[0],V.y,V.z-P0[2],indexing='ij'); u=X*AX[0]+Z*AX[2]; w=X*FR[0]+Z*FR[2]; y=Y
    #      u    half width  dorsal  ventral
    T=np.array([[-.10,.11,.03,-.16],[0.,.155,.100,-.26],[.12,.168,.120,-.30],[.24,.156,.108,-.30],[.34,.126,.094,-.265],[.46,.100,.078,-.215],[.56,.092,.064,-.180],[.63,.080,.040,-.150],[.66,.04,-.01,-.10]])
    f=[PchipInterpolator(T[:,0],T[:,i])(np.clip(u,-.10,.66)).astype(F) for i in (1,2,3)]; c=(f[1]+f[2])/2; r=(f[1]-f[2])/2; p=2.5; a=((np.abs(y)/f[0])**p+(np.abs(w-c)/r)**p)**(1/p); d=(a-1)*np.minimum(f[0],r); ex=np.maximum(np.maximum(-.10-u,u-.66),0); V.d=(np.sqrt(np.maximum(d,0)**2+ex**2)+np.minimum(d,0)).astype(F); V.d=gaussian_filter(V.d,1.8)
    M=hp(.590,0,-.030); m=lambda x,y,z:M+np.array([x,y,z]); X3=np.eye(3)      # blunt muzzle, its front stands upright
    V.ell(m(0,0,.0),(.112,.112,.098),.07); V.ell(m(-.02,0,-.075),(.100,.088,.050),.03)
    for s in (1,-1):
        V.ell(m(.052,s*.056,.030),(.056,.050,.052),.035); V.ell(m(.035,s*.062,-.030),(.066,.048,.040),.03)                # nostril wing, upper lip
        V.ell(hp(.185,s*.140,.055),(.075,.040,.030),.05,RH); V.ell(hp(.32,s*.120,.0),(.080,.030,.030),.06,RH)              # brow, cheek bone
        V.ell(hp(.27,s*.125,-.15),(.13,.055,.11),.06,RH); V.ell(hp(.42,s*.070,.045),(.15,.018,.020),.05,RH)                # cheek, ridge beside the nose
        c=hp(*EYE[:1],s*EYE[1],EYE[2]); V.ell(c,(.0425,)*3,.022); L=nrm(LAT*s*.82+FR*.55+AX*.05); T_=nrm(np.cross(AX,L)); A_=np.cross(L,T_); V.ell(c+L*.040,(.030,.0165,.050),.006,np.stack([T_,A_,L],1),'-'); V.ell(c,(.0335,)*3,.002,None,'-')
        V.ell(m(.103,s*.047,.030),(.030,.021,.023),.012,None,'-'); V.cap(m(.100,s*.050,.040),m(.060,s*.102,.052),.013,.005,.012,'-')
        for a,b in zip([(.112,0,-.052),(.100,.045,-.056),(.062,.090,-.058),(.0,.112,-.050)],[(.100,.045,-.056),(.062,.090,-.058),(.0,.112,-.050),(-.06,.108,-.030)]): V.cap(m(a[0],s*a[1],a[2]),m(b[0],s*b[1],b[2]),.0085,.0085,.010,'-')
    V.cap(m(.118,0,.02),m(.116,0,-.05),.004,.005,.010,'-'); V.lo=P0+(V.lo-P0)*HS; V.vox*=HS; V.d*=HS; V.x,V.y,V.z=[(V.lo[i]+np.arange(V.n[i])*V.vox).astype(F) for i in range(3)]; return V
FL=dict(sh=(.44,.24,1.0),el=(.33,.27,.70),kn=(.40,.275,.42),fe=(.385,.275,.16),ho=(.43,.275,.06)); HL=dict(sh=(-.80,.23,.95),el=(-.66,.28,.70),kn=(-.90,.275,.43),fe=(-.86,.275,.16),ho=(-.80,.275,.06))
def leg(L,vox=.007,hind=False):
    p=np.array(list(L.values())); V=Vol(p.min(0)-.24,p.max(0)+.22,vox); V.lo[2]=.0; V=Vol((V.lo[0],V.lo[1],.05),p.max(0)+.22,vox); a=[tuple(x) for x in p]
    V.chain([(a[0],.17),(a[1],.135 if not hind else .15),(a[2],.074),(a[3],.058)],.05); V.ell(a[2],(.082,.078,.09),.04); V.ell(np.array(a[3])+(.012,0,-.01),(.078,.080,.062),.04)
    if hind: V.cap(a[2],np.array(a[1])+(-.14,0,.02),.05,.10,.05)
    return V
def hoof(L):
    """two toes and two dew claws, flat on z = 0"""
    c=np.array(L['fe'])[:2]; out=[]
    for s in (1,-1):
        V=Vol((c[0]-.13,c[1]-.16,-.02),(c[0]+.24,c[1]+.16,.17),.004); x,y,z=V.grid(); cy=c[1]+s*.056; t=np.clip((z)/.13,0,1); cx=c[0]+.052-.045*t; rx=.108-.040*t; ry=.056-.008*t; yy=(y-cy)*(1+.0*x); q=(np.abs((x-cx)/rx)**2.4+np.abs(yy/ry)**2.4)**(1/2.4); d=(q-1)*.055; d=np.maximum(np.broadcast_to(d,V.n),np.broadcast_to(-z+.0,V.n)); d=np.maximum(d,z-.145-.10*(cx-x)); d=np.maximum(d,s*(c[1]+s*.006-y)); d=d-.0006*np.sin(z*190+x*25); V.d=d.astype(F); out.append(V.mesh())
        V=Vol((c[0]-.16,c[1]-.12,.05),(c[0]-.02,c[1]+.12,.17),.004); V.ell((c[0]-.075,c[1]+s*.045,.105),(.026,.024,.036),.01); out.append(V.mesh())
    return out
HORN=[(1.045,.095,1.435),(1.062,.225,1.418),(1.085,.355,1.29),(1.125,.440,1.10),(1.215,.515,.985),(1.325,.580,1.005),(1.395,.620,1.125),(1.415,.625,1.275)]
def horn(n=260,seg=48):
    C=curve(HORN,n); t=np.linspace(0,1,n); r=PchipInterpolator([0,.12,.3,.55,.8,.95,1],[.108,.110,.094,.071,.044,.016,.002])(t); ph=t*74+2.2*np.sin(t*17)+.9*np.sin(t*41); g=-.135*np.exp(-((np.sin(ph/2))/.17)**2)*(1-st(.50,.85,t))+.05*np.abs(np.cos(ph/2))*(1-st(.35,.7,t))+.012*np.sin(t*37+1)+.012*np.sin(t*210)*(1-st(.4,.7,t)); r=r*(1+g*.55); v,f=tube(C,np.c_[r,r*(1.18-.18*st(.1,.4,t))],seg); k=np.r_[np.repeat(t,seg),0,1]; n_=noise(v*[1,1,1],38,3); v=v+normals(v,f)*(n_*.0016+noise(v,9,4)*.003)[:,None]*(1-k)[:,None]; return v,f,k
