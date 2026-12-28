"""Felt roofs painted straight into the texture: for every texel the place on the roof (angle, way down) is worked out and the pattern evaluated there.
Bands are separate pieces of unequal length, never a closed ring."""
from base import *
RED=np.array([.215,.012,.014]); CREAM=np.array([.86,.57,.35])
def art(th,s,q,seed):
    """th angle, s 0 top..1 eave (flat arrays) -> colour (linear), team, height in metres"""
    r1,r0,z1,z0=q['r1'],q['r0'],q['z1'],q['z0']; t=np.linspace(0,1,200); a=r1[0]+(r0[0]-r1[0])*t; b=r1[1]+(r0[1]-r1[1])*t; z=z1+(z0-z1)*(.46*t+.54*t**2.1); rm=np.sqrt(a*b); sl=np.r_[0,np.cumsum(np.hypot(np.diff(a),np.diff(z)))]; L=2*np.pi*rm[124]; k=q.get('k',1.)
    th=np.mod(th,2*np.pi); P=th/(2*np.pi)*L; S=np.interp(s,t,sl); mid=sl[int(200*np.mean(q['band']))]; per=L/q['teeth'] if 'teeth' in q else q['per']; step=q.get('step',per/12); rise=q.get('rise',per/10.5); w=q['w']
    zz=lambda p:np.floor(np.abs(((p/per+.5)%1)-.5)*2*(per/2)/step+.5)*rise-rise*np.floor(per/2/step)/2
    h1,h2=zz(P-w*.6),zz(P+w*.6); hi,lo=np.maximum(h1,h2),np.minimum(h1,h2); on=np.zeros(P.shape,bool); 
    for u,v in q['cuts']: on|=(P>u*L)&(P<v*L)
    e=np.minimum(S-(mid-hi-w),(mid-lo+w)-S); band=on&(e>0); hem=(S>sl[-1]-.030*k)|(S<.016*k); g=band|hem
    U=np.stack([P,S,0*P],-1)/k; X=np.stack([np.cos(th)*np.interp(s,t,a),np.sin(th)*np.interp(s,t,b),0*th],-1)/k
    weave=np.sin(P/k*2*np.pi/.0125)*np.sin(S/k*2*np.pi/.0125+np.floor(P/k/.00625)*np.pi); fz=noise(U,42,seed); fine=noise(U,130,seed+4); big=noise(X,2.6,seed+2); mid_=noise(X,9,seed+3)
    np_=q.get('panels',14); c=(th/(2*np.pi)*np_)%1; seam=np.exp(-(np.minimum(c,1-c)/np_*L/(.006*k))**2)*(~g); stitch=(np.abs(np.minimum(c,1-c)/np_*L-.014*k)<.0035*k)&(((S/k/.030)%1)<.55)&~g
    C=np.where(g[:,None],CREAM*.92,RED); C=C*(1+.18*fz+.12*fine+.20*big+.14*mid_)[:,None]; C=C*(1-.50*seam)[:,None]; C=np.where(stitch[:,None],CREAM*.45,C); edge=np.exp(-(np.abs(e)/(.006*k))**2)*on; C=C*(1-.45*edge*(e<0))[:,None]
    worn=st(.35,.9,mid_+.5*big)*(~g)*.22; C=C*(1-worn[:,None])+np.array([.24,.10,.075])*worn[:,None]; dirt=st(.72,1.,s)*(.35+.3*mid_); C=C*(1-dirt[:,None]*.55)+np.array([.10,.065,.040])*dirt[:,None]*.35
    sh=1-.45*st(q.get('cover',.18),0,s); C=C*sh[:,None]; h=(.0065*band+.004*hem+.0011*weave+.0030*fz+.0012*fine-.006*seam+.012*mid_)*k; return np.clip(C,0,1),np.where(g|stitch,0,1.)*(1-worn*.8),h
def solve(x,y,q):
    r1,r0=q['r1'],q['r0']; lo,hi=np.zeros(len(x)),np.ones(len(x))*1.05
    for _ in range(26): m=(lo+hi)/2; a=r1[0]+(r0[0]-r1[0])*m; b=r1[1]+(r0[1]-r1[1])*m; out=(x/a)**2+(y/b)**2>1; lo=np.where(out,m,lo); hi=np.where(out,hi,m)
    s=np.clip(lo,0,1); return np.arctan2(y/(r1[1]+(r0[1]-r1[1])*s),x/(r1[0]+(r0[0]-r1[0])*s)),s
def raster(L,part,S):
    """texels of a part -> index, position, facing"""
    t=np.flatnonzero(L['part']==part); I=[];P=[];Z=[]
    for k in t:
        u=L['uv'][k]*[S,-S]+[0,S]; p=L['v'][L['f'][k]]; n=np.cross(p[1]-p[0],p[2]-p[0]); a=np.floor(u.min(0)-1.5).astype(int); b=np.ceil(u.max(0)+1.5).astype(int); gx,gy=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1])); q=np.stack([gx+.5,gy+.5],-1).reshape(-1,2); M=np.c_[u[1]-u[0],u[2]-u[0]]; d=np.linalg.det(M)
        if abs(d)<1e-9: continue
        w=(q-u[0])@np.linalg.inv(M).T; w=np.c_[1-w.sum(1),w]; e=1.2/np.sqrt(abs(d)); ok=(w>-e).all(1)&(q>0).all(1)&(q<S).all(1); I.append(gy.ravel()[ok]*S+gx.ravel()[ok]); P.append(w[ok]@p); Z.append(np.full(ok.sum(),n[2]/(np.linalg.norm(n)+1e-12)))
    return np.concatenate(I),np.concatenate(P),np.concatenate(Z)
srgb=lambda C:np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-8)**(1/2.4)-.055)
ROOFS=[dict(r1=(.40,.31),r0=(.88,.655),z1=2.52,z0=2.115,cuts=[(-1,2)],teeth=16,band=(.50,.74),w=.034,cover=.22,panels=17),dict(r1=(.125,.115),r0=(.50,.405),z1=2.86,z0=2.545,cuts=[(-1,2)],teeth=11,band=(.50,.74),w=.028,cover=.20,panels=11)]
def tentroofs(T,L,CX=-.36):
    T={k:v.copy() for k,v in T.items()}; S=T['C'].shape[0]; j=0
    for k,m in enumerate(L['meta']):
        if m[0]!='roof': continue
        q=ROOFS[j]; j+=1; i,p,nz=raster(L,k,S); th,s=solve(p[:,0]-CX,p[:,1],q); b_=np.clip((s*40).astype(int),0,41); up_=p[:,2]>(np.bincount(b_,p[:,2],42)/np.maximum(np.bincount(b_,minlength=42),1))[b_]; nz=nz*np.sign(nz[up_].mean()-nz[~up_].mean()); C,t,h=art(th,s,q,j); dn=nz<-.05; C[dn]=np.array([.060,.022,.016]); t=np.where(dn,0,t); H=np.zeros(S*S); H[i]=h; M=np.zeros(S*S,bool); M[i]=~dn
        mw=np.linalg.norm(np.diff(L['v'][L['f'][L['part']==k]][:,:2],axis=1),axis=-1).sum()/np.linalg.norm(np.diff(L['uv'][L['part']==k][:,:2],axis=1),axis=-1).sum()/S; H=H.reshape(S,S); gy,gx=np.gradient(H); f=gaussian_filter(M.reshape(S,S).astype(float),.8)>.98; n=nrm(np.stack([-gx/mw*f*1.1,gy/mw*f*1.1,np.ones((S,S))],-1))*.5+.5
        T['C'].reshape(-1,3)[i]=srgb(C); T['T'].reshape(-1)[i]=t; T['N'].reshape(-1,3)[i]=n.reshape(-1,3)[i]; T['O'].reshape(-1,3)[i]=np.c_[np.clip(1-.5*st(.22,0,s),.4,1)*(1-.45*dn),np.full(len(i),.93),0*s]; print('roof painted',len(i),'metres per texel',round(float(mw),5))
    for k,m in enumerate(L['meta']):     # torn streamers: plain team cloth, no baked shadow
        if m[0]=='pennant': i,p,nz=raster(L,k,S); c=RED*(1.15+.3*noise(p,14,3))[:,None]; T['C'].reshape(-1,3)[i]=srgb(c); T['T'].reshape(-1)[i]=1.; T['O'].reshape(-1,3)[i]=(1,.92,0); T['N'].reshape(-1,3)[i]=(.5,.5,1)
    T['T'][S-int(S*.75):,:S//4]=0; return T
