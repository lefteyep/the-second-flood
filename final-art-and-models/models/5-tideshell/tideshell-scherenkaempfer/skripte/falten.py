"""python falten.py NAME OUTD painted.pkl [neu] : deep wound folds in scarf (and shoulder cloth of the claw fighter), moved straight in the finished level 0, no new export (seconds).
Starts from NAME_glatt.fig (kept copy of the export; 'neu' takes the .fig as it is now). feinschliff.py paints the same folds dark in the valleys, light on the ridges."""
import sys,os,shutil,struct,pickle,numpy as np
K=.0026
try:
    from tide import K,FLOOR
except Exception: FLOOR=None
ST=np.array([(52,-54,55,231,193,191,9.5),(60,-63,67,239,197,193,10.5),(69,-73,80,246,203,200,10.),(75,-83,93,253,210,210,10.5),(77,-92,103,260,217,220,9.5),(72,-97,109,254,226,232,9.),(60,-96,106,246,233,243,8.)],float)   # strands of tide.scarf
def rings(phi,NAME):
    """reach and height of the seven strands in direction phi, in sheet pixels"""
    R=[];Z=[]
    for xf,xb,w,rf,rs,rb,r in ST:
        ca,sa=np.cos(phi),np.sin(phi); xr=np.where(ca>0,xf,-xb); a=np.arctan2(sa/w,ca/xr); c=np.cos(a); x=xr*c; y=w*np.sin(a); row=rs+np.where(c>0,(rf-rs)*np.abs(c)**2.3,(rb-rs)*np.abs(c)**1.6); z=FLOOR-row
        if 'Harp' in NAME: fw=np.clip((x+8)/70,0,1); sd=np.clip((x+62)/50,0,1)*np.clip((250-row)/45,0,1); z=z-fw**1.3*(24-6*np.clip(np.abs(y)/90,0,1))-22*sd*np.clip(np.abs(y)/50,0,1); x=x+9*fw**1.3
        R.append(np.hypot(x,y)); Z.append(z)
    return np.stack(R,1),np.stack(Z,1)
def fold(X,NAME):
    """X in metres -> height of the folds in metres, valley 0..1, ridge 0..1"""
    q=X/K; phi=np.arctan2(q[:,1],q[:,0]); rho=np.hypot(q[:,0],q[:,1]); R,Z=rings(phi,NAME); best=np.full(len(q),1e9); ix=np.zeros(len(q))
    for i in range(6):
        dx,dz=R[:,i+1]-R[:,i],Z[:,i+1]-Z[:,i]; t=((rho-R[:,i])*dx+(q[:,2]-Z[:,i])*dz)/(dx*dx+dz*dz+1e-6); t=np.clip(t,-1.2 if i==0 else 0,2.2 if i==5 else 1); d=np.hypot(rho-R[:,i]-t*dx,q[:,2]-Z[:,i]-t*dz); b=d<best; best[b]=d[b]; ix[b]=(i+t)[b]
    m=np.clip((40-best)/12,0,1)*np.clip((q[:,2]-FLOOR+300)/14,0,1); m=m*m*(3-2*m)
    ph=ix/(1.8 if 'Harp' in NAME else 1.62)+.42*np.sin(phi+.9)+.24*np.sin(2*phi+.3)+.10*np.sin(5*phi+1.7); s=np.abs(np.sin(np.pi*ph)); va=np.exp(-(s/.34)**2)*m; ri=np.clip((s-.55)/.45,0,1)*m
    big=1+.22*np.sin(3*phi+2*np.floor(ph)); h=(s**.62-.72)*(23 if 'Harp' in NAME else 20)*big*m      # mm
    if 'Claw' in NAME:      # the big cloth over his left shoulder: wide arcs round the neck, running out towards the hem
        d=np.hypot(rho-R[:,6],(q[:,2]-Z[:,6])*.9)*np.sign(Z[:,6]-q[:,2]+.6*(rho-R[:,6])); pc=d/17.5+.45*np.sin(phi*1.5+.5)+.2*np.sin(phi*4); sc=np.abs(np.sin(np.pi*pc)); mc=np.clip((d-6)/14,0,1)*np.clip((92-d)/50,0,1)*np.clip((q[:,1]+30)/40,0,1)*(1-m); h=h+(sc**.6*14+2)*mc; va=np.maximum(va,np.exp(-(sc/.34)**2)*mc); ri=np.maximum(ri,np.clip((sc-.55)/.45,0,1)*mc)
    return h/1000,va,ri
def split(L,reg,lim):
    """all edges longer than lim in the region are halved, neighbours follow"""
    P,J,W=L['P'],L['J'],L['W']; F=L['F'].reshape(-1,3); U=L['U'].reshape(-1,3,2); N=L['N'].reshape(-1,3,3); n=len(P); E=np.sort(np.stack([F,np.roll(F,-1,1)],-1),-1); ln=np.linalg.norm(P[E[...,0]]-P[E[...,1]],axis=-1); mk=(ln>lim*100)&reg[E].all(-1); key=E[...,0].astype(np.int64)*n+E[...,1]; uk=np.unique(key[mk]); e0,e1=uk//n,uk%n
    mJ,mW=J[e0].copy(),W[e0].copy()
    for i,(a,b) in enumerate(zip(e0,e1)):
        d={}
        for v in(a,b):
            for j,w in zip(J[v],W[v]): d[j]=d.get(j,0)+w/2
        s=sorted(d.items(),key=lambda x:-x[1])[:3]; t=sum(w for _,w in s) or 1; mJ[i]=0; mW[i]=0
        for k,(j,w) in enumerate(s): mJ[i,k]=j; mW[i,k]=w/t
    pos=np.searchsorted(uk,key); pos=np.minimum(pos,max(len(uk)-1,0)); hit=uk[pos]==key; mid=np.where(hit,n+pos,-1); cnt=hit.sum(1); oF,oU,oN=[F[cnt==0]],[U[cnt==0]],[N[cnt==0]]
    def out(sel,rot,tri):      # corner ids 0..2, 3=mid01 4=mid12 5=mid20 after rotation
        if not len(sel): return
        o=(np.arange(3)[None]+rot[:,None])%3; r=np.arange(len(sel))[:,None]; f=F[sel][r,o]; u=U[sel][r,o]; w=N[sel][r,o]; mm=mid[sel][r,o]; f6=np.c_[f,mm]; u6=np.concatenate([u,(u+np.roll(u,-1,1))/2],1); w6=np.concatenate([w,(w+np.roll(w,-1,1))/2],1)
        for t in tri: oF.append(f6[:,t]); oU.append(u6[:,t]); oN.append(w6[:,t])
    s=np.flatnonzero(cnt==1); out(s,hit[s].argmax(1),[[0,3,2],[3,1,2]]); s=np.flatnonzero(cnt==2); out(s,(np.argmin(hit[s],1)+1)%3,[[3,1,4],[0,3,4],[0,4,2]]); s=np.flatnonzero(cnt==3); out(s,0*s,[[0,3,5],[3,1,4],[5,4,2],[3,4,5]])
    return dict(P=np.r_[P,(P[e0]+P[e1])/2],J=np.r_[J,mJ],W=np.r_[W,mW],F=np.concatenate(oF).ravel(),U=np.concatenate(oU).reshape(-1,2),N=np.concatenate(oN).reshape(-1,3))
if __name__=='__main__':
    import fig2glb as f2; from scipy.spatial import cKDTree; NAME,OUT,PK=sys.argv[1:4]; f=f'{OUT}/{NAME}.fig'; g=f'{OUT}/{NAME}_glatt.fig'
    if 'neu' in sys.argv or not os.path.exists(g): shutil.copy(f,g)
    b=open(g,'rb').read(); nl=struct.unpack_from('<I',b,4)[0]; o=16; n0,k0=struct.unpack_from('<II',b,o); end=o+8+4*(n0*9+k0*3+k0*6+k0*9); L,_=f2.read(g,0)
    Q=pickle.load(open(PK,'rb')); v=np.concatenate([p.v[::2] for p in Q]); cl=np.repeat([p.name=='scarf' or (p.name=='cape' and 'Claw' in NAME) for p in Q],[len(p.v[::2]) for p in Q]); s=v[:,2]>1.05; T=cKDTree(v[s]); cs=cl[s]; m3=lambda P:P*[1,-1,1]/100
    def lab(P): r=np.zeros(len(P),bool); z=P[:,2]>1.1; r[z]=cs[T.query(P[z],workers=-1)[1]]; return r
    r=lab(m3(L['P'])); f0=len(L['F'])//3
    for _ in range(3): L=split(L,r,.0095); r=lab(m3(L['P']))
    P=m3(L['P']); F=L['F'].reshape(-1,3); x=r[F].any(1)&~r[F].all(1); bd=np.unique(F[x]); bd=bd[r[bd]]; I=np.flatnonzero(r); fade=np.clip(cKDTree(P[bd]).query(P[I])[0]/.012,0,1) if len(bd) else 1.
    if 'Harp' in NAME or 'Claw' in NAME:
        import pocken; q0,n0_,a_,b_=pocken.close(P,L['N'].reshape(-1,3)*[1,-1,1],F,Q); print('barnacles closed',a_,'of',b_); P=q0; L['N']=n0_*[1,-1,1]
    h,_,_=fold(P[I],NAME); h=h*fade
    N=np.zeros((len(P),3)); np.add.at(N,F.ravel(),L['N'].reshape(-1,3)*[1,-1,1]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); rad=P[I]-np.c_[0*I,0*I,0*I+1.30]; rad/=np.linalg.norm(rad,axis=1,keepdims=True); D=N[I]*np.where((N[I]*rad).sum(1)<-.2,-1,1)[:,None]; D=D+.5*rad; D/=np.linalg.norm(D,axis=1,keepdims=True)
    P2=P.copy(); P2[I]+=D*h[:,None]
    if 'Claw' in NAME:      # the cloth over his left shoulder goes along with the upper arm (joint 10), otherwise a lifted arm comes through it
        st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); w=.85*st(.17,.29,P[I,1])*st(1.53,1.40,P[I,2])*st(-.27,-.13,P[I,0]); Jn,Wn=L['J'].copy(),L['W'].copy()
        for i,a_ in zip(I[w>.01],w[w>.01]):
            d={10.:a_}
            for j,q in zip(Jn[i],Wn[i]):
                if q>0: d[float(j)]=d.get(float(j),0)+q*(1-a_)
            t=sorted(d.items(),key=lambda x:-x[1])[:3]; g_=sum(x for _,x in t); Jn[i]=0; Wn[i]=0
            for k,(j,q) in enumerate(t): Jn[i,k]=j; Wn[i,k]=q/g_
        L['J'],L['W']=Jn,Wn; print('with the arm',int((w>.01).sum()))
    # shading normals: the old ones turned by the slope of the folds
    e=.002; gr=np.stack([(fold(P[I]+np.eye(3)[k]*e,NAME)[0]-fold(P[I]-np.eye(3)[k]*e,NAME)[0])/(2*e) for k in range(3)],1)*(fade[:,None] if len(bd) else 1.); full=np.zeros((len(P),3)); full[I]=gr; Df=np.zeros((len(P),3)); Df[I]=D; c=F.ravel(); n=L['N'].reshape(-1,3)*[1,-1,1]; n2=n-full[c]*((Df[c]*n).sum(1)/np.clip(1+(full[c]*Df[c]).sum(1),.35,9))[:,None]; n2/=np.maximum(np.linalg.norm(n2,axis=1,keepdims=True),1e-9)
    L['P']=P2*[1,-1,1]*100; L['N']=n2*[1,-1,1]; a=lambda x,t:np.ascontiguousarray(x,t).tobytes()
    out=b[:16]+struct.pack('<II',len(P2),len(L['F'])//3)+a(L['P'],'<f4')+a(L['J'],'<f4')+a(L['W'],'<f4')+a(L['F'],'<i4')+a(L['U'],'<f4')+a(L['N'],'<f4')+b[end:]; open(f,'wb').write(out); f2.read(f,0)
    print(NAME,'triangles',f0,'->',len(F),'moved',len(I),'mm',np.percentile(h*1000,[1,50,99]).round(1))
