"""kapbank.py <knight.json> <out.json> : swings the rider's cape (joints capeA, capeB) in every movement: hangs over the rump, streams back with speed, flutters, comes late; on a fallen rider it lies along the back"""
import sys,json,numpy as np; from scipy.spatial.transform import Rotation as R
a,b=sys.argv[1:3]; j=json.load(open(a)); D=np.fromfile(a.replace('.json','.bin'),'<f4').reshape(-1,len(j['names']),3,4).astype(float); G=np.array([[0,1,0],[0,0,1],[1,0,0.]]); nm=j['names'].index; hd=json.load(open('/mnt/project-files/footmen/modelle/menschen/ritter/gelenke.json'))['heads']; H=lambda k:np.array(hd[k])
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); d0=nz(np.array([-.775,0,1.53])-H('capeB')); up0=nz(H('capeB')-H('capeA')); SP=lambda x,f,z,loop:spring(x,f,z,loop)
def spring(x,f,z,loop,sub=4):
    q=np.concatenate([x[:-1]]*4+[x[-1:]]) if loop else x; y=q[0].copy(); v=0*y; w=2*np.pi*f; o=[y.copy()]; dt=1/30/sub
    for i in range(1,len(q)):
        for s in range(sub): t=q[i-1]+(q[i]-q[i-1])*(s+1)/sub; v+=(w*w*(t-y)-2*z*w*v)*dt; y=y+v*dt
        o.append(y.copy())
    o=np.array(o)[-len(x):]; 
    if loop: o[0]=o[-1]
    return o
def swing(p,q):
    v=np.cross(p,q); c=(p*q).sum(-1); s=np.linalg.norm(v,axis=-1); return R.from_rotvec(nz(v)*np.arctan2(s,c)[:,None])
for c in j['clips']:
    s,n=c['start'],c['frames']; M=np.einsum('ab,fjbc->fjac',G.T,D[s:s+n]); RR=M[...,:3]@G; T=M[...,3]; C=R.from_matrix(RR[:,nm('chest')]); t3=T[:,nm('chest')]; pa=C.apply(H('capeA'))+t3; loop=c.get('loop',False); sp=c.get('speed',0) or 0; u=np.arange(n)/max(n-1,1)*2*np.pi; k=max(1,round((n-1)/14)) if sp>2 else max(1,round((n-1)/40))
    nb=C.apply([-1,0,0]); dn=C.apply([0,0,-1]); g=np.array([0,0,-1.]); g=g-nb*(nb@g)[:,None]; upr=np.clip(-dn[:,2],0,1); fl=(.05+.05*min(sp/4,1.6))
    d=nz(g*(1.-.0*sp)+dn*.12+nb*((1.70 if sp<2 else 1.75+.16*sp)*upr**2+.04)[:,None]) # rest slope is about 1.7 back to 1 down
    ac=np.gradient(np.gradient(np.concatenate([pa[:-1]]*3) if loop else pa,axis=0),axis=0)*900; ac=(ac[n-1:2*n-1] if loop else ac); ac=np.clip(ac,-20,20); d=nz(d-.022*ac*upr[:,None]); d=nz(spring(d,1.9,.42,loop)); side=C.apply([0,1,0]); d=nz(d+nb*(fl*np.sin(k*u+.4)*upr)[:,None]+side*(.8*fl*np.sin(k*u*1+1.9)*upr)[:,None])
    # never into the back, never into the ground
    x=(d*nb).sum(1); d=nz(d+nb*np.maximum(.03-x,0)[:,None])
    Qb=swing(C.apply(d0),d); rv=Qb.as_rotvec(); Ra=R.from_rotvec(rv*.12+side*(.5*fl*np.sin(k*u-.6)*upr)[:,None]*.6)*C; Rb=Qb*R.from_rotvec(dn*(fl*1.1*np.sin(k*u+2.6)*upr)[:,None])*C; pb=pa+Ra.apply(H('capeB')-H('capeA'))
    tip=pb+Rb.apply(np.array([-.775,0,1.53])-H('capeB')); lo=tip[:,2]
    if lo.min()<.06:
        for i in np.flatnonzero(lo<.06):
            v=tip[i]-pb[i]; h=np.hypot(v[0],v[1]); z=max(.06-pb[i,2],-np.linalg.norm(v)*.98); w=np.array([v[0],v[1],0])/max(h,1e-6)*np.sqrt(max((v@v)-z*z,1e-6))+[0,0,z]; q=swing(nz(v)[None],nz(w)[None]); Rb=R.from_matrix(np.concatenate([Rb.as_matrix()[:i],(q*Rb[[i]]).as_matrix(),Rb.as_matrix()[i+1:]]))
    for nme,Q,p in (('capeA',Ra,pa),('capeB',Rb,pb)):
        m=Q.as_matrix(); t=p-Q.apply(H(nme)); 
        if loop: m[-1]=m[0]; t[-1]=t[0]
        D[s:s+n,nm(nme),:,:3]=G@m@G.T; D[s:s+n,nm(nme),:,3]=t@G.T
    print(c['name'],n,'tip height %.2f..%.2f'%(lo.min(),lo.max()),'turn max',round(np.degrees(np.linalg.norm(rv,axis=1)).max()))
D.astype('<f4').tofile(b.replace('.json','.bin')); json.dump(j,open(b,'w'),indent=1)
