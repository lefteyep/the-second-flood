"""All of the riding ox: solid parts and wool guides."""
import sys,time; from base import *; import skin as sk,gear as ge,wool as wo
from skin import hp
def union(vox=.016):
    U=Vol((-1.55,-.85,0),(1.60,.85,2.45),vox); X,Y,Z=np.meshgrid(U.x,U.y,U.z,indexing='ij'); P=np.stack([X,Y,Z],-1).reshape(-1,3); return U,P
def field(U,P,vols):
    for V,k,mir in vols:
        for s in ((1,-1) if mir else (1,)):
            Q=P*[1,s,1]; hi=V.lo+(V.n-1)*V.vox; m=((Q>V.lo-.12)&(Q<hi+.12)).all(1); d=np.full(len(P),1.); q=Q[m]; c=np.clip(q,V.lo,hi); d[m]=V.at(c)+np.linalg.norm(q-c,axis=1); U.add(d.reshape(U.n),k)
    return U
def build(density=1.,seed=1,log=print):
    t0=time.time(); rg=np.random.default_rng(seed); T=sk.torso(); H=sk.head(); L={'F':sk.leg(sk.FL),'H':sk.leg(sk.HL,hind=True)}; U,P=union(); B=field(Vol(U.lo,U.lo+(U.n-1)*U.vox,U.vox),P,[(T,.05,0),(L['H'],.10,1)]); B.d=gaussian_filter(B.d,1.5); field(U,P,[(T,.05,0),(H,.05,0),(L['F'],.05,1),(L['H'],.05,1)]); parts=[]; G=[]
    def skinpart(n,V,c,rough,b,mir=False,iso=0.):
        v,f=V.mesh(iso); p=ge.part(n,v,f,c(v) if callable(c) else c,rough,b=b); parts.append(p)
        if mir: parts.append(ge.mirror(p,b.replace('L','R')))
        return p
    dark=np.array([.022,.014,.010]); bt=skinpart('skin',T,dark,.9,'torso')
    def hc(v): q=(v-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; m=v-hp(.590,0,-.030); k=st(-.05,.03,m[:,0]); return dark*1.3*(1-k)[:,None]+np.array([.036,.024,.020])*k[:,None]*(1+.5*noise(v,60,3))[:,None]
    hd=skinpart('headskin',H,hc,.55,'headjaw')
    lg={k:skinpart('legskin',L[k],dark*1.4,.9,'leg'+k+'L',True) for k in 'FH'}
    for k,q in (('F',sk.FL),('H',sk.HL)):
        for v,f in sk.hoof(q): c=np.array([.042,.034,.030])*(1+.45*noise(v*[1,1,.25],70,5)+.5*st(.03,0,v[:,2]))[:,None]; p=ge.part('hoof',v,f,c,.48,b='toes'+k+'L'); parts.append(p); parts.append(ge.mirror(p,'toes'+k+'R'))
    v,f,k=sk.horn(); n=noise(v,24,6); g=np.clip(st(.08,.80,k)+.25*n,0,1); c=np.array([.20,.125,.062])*(1-g)[:,None]+np.array([.50,.385,.225])*g[:,None]; tip=st(.86,.99,k)[:,None]; c=c*(1-tip)+np.array([.085,.060,.040])*tip; C0=curve(sk.HORN,260); rr=np.linalg.norm(v[:-2]-np.repeat(C0,48,0),axis=1); rr=np.r_[rr,rr[-2:]]; m=np.r_[np.repeat(rr[:-2].reshape(-1,48).mean(1),48),0,0]; m2=gaussian_filter(rr[:-2].reshape(-1,48).mean(1),5); crack=np.r_[np.repeat(np.clip((m2-rr[:-2].reshape(-1,48).mean(1))/.0016,0,1),48),0,0]; c=c*(1-.55*crack)[:,None]*(1+.16*noise(v*[1,1,.4],90,2))[:,None]; p=ge.part('horn',v,f,c,.38,b='head'); parts+= [p,ge.mirror(p)]
    parts.append(ge.brow()); parts.extend(ge.eyes()); br,ring=ge.bridle(H); parts.extend(br); parts.extend(ge.collar(U)); bl,cl=ge.blanket(B); parts.append(bl); parts.extend(ge.saddle(B)); log('solid',round(time.time()-t0,1),sum(len(p['f']) for p in parts))
    # ears: thin furry leaves below the horns
    e0=hp(.12,.185,-.09); e1=e0+np.array([-.06,.17,-.05]); v,f=tube(curve([e0,(e0+e1)/2+[0,0,.012],e1],24),np.c_[.012+.045*np.sin(np.linspace(.35,np.pi,24))**.8,.008+.014*np.sin(np.linspace(.5,np.pi,24))],20,up=(1,0,.4)); p=ge.part('ear',v,f,dark*1.6,.9,b='earL'); parts+=[p,ge.mirror(p,'earR')]
    # ------------------------------------------------ wool
    def patch(name,V,mesh,count,fn,b,K=11,mir=False,prongs=3,coll=None):
        v,f=mesh['v'],mesh['f']; Pp=sample(v,f,int(count*density*1.0),rg); Nn=V.grad(Pp); q=fn(Pp,Nn); on=q.pop('on'); Pp,Nn=Pp[on],Nn[on]; q={k:(x[on] if isinstance(x,np.ndarray) and len(x)==len(on) else x) for k,x in q.items()}; wid=q.pop('w'); col=q.pop('col'); D=q.pop('D'); D=nrm(D-Nn*(D*Nn).sum(1,keepdims=True)+1e-6); g=wo.grow(coll or U,Pp,Nn,D,q.pop('L'),K,rg,**q); d=dict(n=name,G=g,N=Nn,w=wid,col=col,b=b,prongs=prongs); G.append(d)
        if mir: G.append(dict(d,G=g*[1,-1,1],N=Nn*[1,-1,1],b=b.replace('L','R')))
    R3=lambda n,a:rg.normal(0,a,(n,3))
    def body(P,N,want):
        x,y,z=P.T; n=len(P); q=noise(P,4,11)*.10; cz=np.interp(x,[-.2,.05,.35,.7,.95],[1.56,1.47,1.36,1.35,1.36]); cream=(z>cz+q*.6)&(x>-.12)&~((x>.86)&(z<1.50)); under=(x<.02)&(z>.95+.0*x)|(x<-.95)&(z>.70); fr=st(.45,.85,x); sg=np.sign(y+rg.normal(0,.03,n)); D=np.c_[-.55+.55*fr,sg*(.55+.55*st(0,.12,np.abs(y)))+rg.normal(0,.10,n),-.55-.5*st(1.6,1.1,z)]+R3(n,.07); D[cream]+=np.c_[noise(P,4,21),noise(P,4,22),noise(P,4,23)][cream]*.26; D=nrm(D-N*(D*N).sum(1,keepdims=True)); D=np.where((D[:,2:]>.02)&(N[:,2:]<.97),-D,D); low=st(1.05,.75,z); L=np.where(cream,.50,.25+.16*low)*rg.uniform(.72,1.2,n); hole=(cream!=bool(want))
        shade=np.clip(3+2.4*noise(P,3,31)+rg.normal(0,.9,n)-.6*(N[:,2]),0,6); return dict(on=~under&~hole,L=L,D=D,w=np.where(cream,.043,.050)*rg.uniform(.7,1.3,n),col=np.where(cream,np.round(shade),7+np.round(np.clip(shade-.6,0,6))).astype(int),lift=np.where(cream,.17-.07*st(.6,.95,N[:,2]),.18),grav=np.where(cream,.15,.34),phase=2*np.pi/.25*((2.-z)-.45*x)+1.7*noise(P,3.,41),off=np.where(cream,.062,.055),curl=np.where(cream,.050,.010)*rg.uniform(.75,1.25,n),wave=np.where(cream,.25,.24))
    cw=lambda P,N:body(P,N,1); dw=lambda P,N:body(P,N,0); patch('mane',T,bt,62000,cw,'torso',K=20); patch('body',T,bt,26000,dw,'torso',K=12)
    def crest(P,N):   # the parting: long locks run from the crest forward to the brow plate and back to the saddle
        r=body(P,N,1); n=len(P); r['on']=r['on']|((P[:,0]>-.12)&(P[:,2]>1.50-.35*(P[:,0]>.8))); r['on']&=np.abs(P[:,1])<.16; r['D']=np.c_[np.where(P[:,0]+rg.normal(0,.09,n)>.56,1.,-1.)+0*P[:,0],np.sign(P[:,1])*.45+rg.normal(0,.12,n),-.3+0*P[:,0]]; x_=np.abs(P[:,0]-.50)<.11; r['D'][x_]=np.c_[rg.normal(0,.22,n)+.3,np.sign(P[:,1]+.02),0*P[:,0]][x_]; r['lift']=np.full(n,.12); r['col']=np.clip(np.round(3+rg.normal(0,1,n)),0,6).astype(int); r['L']=.27*rg.uniform(.7,1.2,n); r['w']=.043*rg.uniform(.7,1.3,n); r['curl']=.030*rg.uniform(.6,1.4,n); r['wave']=np.full(n,.235); r['off']=np.full(n,.062); r['grav']=np.full(n,.08); return r
    patch('crest',T,bt,50000,crest,'torso',K=20)
    def skirt(P,N):   # long dark curtain from belly, chest and flanks down to just above the hooves
        x,y,z=P.T; n=len(P); on=(z>.68)&(z<1.02)&(N[:,2]<.35)&(x<.98)&~((x>.78)&(z>.84)&(np.abs(y)<.30))&(rg.random(n)<np.where(z<.80,1.,.55)); low=.36+.07*noise(P*[1,1,0],5,61)+.05*rg.normal(0,1,n); low=np.where(x>.55,low+.10*st(.55,.95,x),low); L=np.clip(z-low,.14,.62)*rg.uniform(.85,1.08,n); D=np.c_[-.10+.12*rg.normal(0,1,n),N[:,1]*.10+.10*rg.normal(0,1,n),-1.+0*z]; return dict(on=on,L=L,D=D,w=.054*rg.uniform(.7,1.3,n),col=np.clip(np.round(9.2+1.8*noise(P,4,33)+rg.normal(0,1.2,n)),7,13).astype(int),lift=np.where(x<.05,.10,.22),grav=.55,off=.05,curl=.012*rg.uniform(.5,1.5,n),wave=.26)
    patch('skirt',T,bt,30000,skirt,'torso',K=14)
    for g in G:     # neighbouring locks gather into tufts
        if g['n'] not in ('mane','crest'): continue
        Q=g['G']; n,K,_=Q.shape; ld=rg.permutation(n)[:max(40,int(n*(.040 if g['n']=='mane' else .12)))]; d,j=cKDTree(Q[ld,0]).query(Q[:,0]); t_=np.linspace(0,1,K)[None,:,None]; k=.84*st(.15,.06,d)[:,None,None]*t_**1.1; g['G']=Q*(1-k)+(Q[ld][j]+(Q[:,:1]-Q[ld][j][:,:1])*.25)*k
    hz=curve(sk.HORN,60); hz=cKDTree(np.r_[hz,hz*[1,-1,1]])
    for g in G:     # locks that stand off are laid back onto the coat
        if g['n'] not in ('mane','body','crest'): continue
        Q=g['G']; n,K,_=Q.shape; cap=np.linspace(.012,.105,K)[None]
        for _i in range(5):
            pq=Q.reshape(-1,3); sd_=U.at(pq).reshape(n,K); d=np.maximum(sd_-cap,0)-np.maximum(np.linspace(-.004,.034,K)[None]*(1+.6*np.sin(np.arange(n)))[:,None]-sd_,0); Q=Q-(U.grad(pq).reshape(n,K,3))*(d*.9)[...,None]
        if g['n'] in ('mane','crest'):     # never under the skin shell of the game file
            tg=np.interp(np.linspace(0,1,K),[0,.18,1],[0,.050,.070])[None]
            for _i in range(2): pq=Q.reshape(-1,3); s_=T.at(pq).reshape(n,K); Q=Q+T.grad(pq).reshape(n,K,3)*np.maximum(tg*(1+.12*np.sin(np.arange(n)*1.7))[:,None]-s_,0)[...,None]
        g['G']=Q
    for g in G:     # no lock stands off the body or points up
        if g['n']=='skirt': continue
        e=g['G'][:,-1]; ok=(U.at(e)<np.where(g['N'][:,2]>.5,.125,.14))&(e[:,2]<g['G'][:,0,2]+.05); print(g['n'],'kept',round(float(ok.mean()),2))
        for k in ('G','N','w','col'): g[k]=g[k][ok]
    for g in G:     # wool never crosses the horns, the plate or the face
        q=(g['G']-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; y=np.abs(g['G'][...,1]); d=hz.query(g['G'])[0]; bad=((d<.072)|((w>.02)&(y<.24)&(u>-.12))|((w>-.06)&(y<.27)&(u>.12)))
        n,K=bad.shape; first=np.where(bad.any(1),bad.argmax(1),K); cut=(first<K)&(first>=K*.2); tq=np.linspace(0,1,K)[None]*np.where(cut,first-1,K-1)[:,None]; ia=np.minimum(tq.astype(int),K-2); fr=(tq-ia)[...,None]; ar=np.arange(n)[:,None]; g['G']=g['G'][ar,ia]*(1-fr)+g['G'][ar,ia+1]*fr; bad=(first<K)&~cut   # locks that would cross are cut short
        for k in 'GNw': g[k]=g[k][~bad]
        g['col']=g['col'][~bad]
    ct=cKDTree(cl['R'].reshape(-1,3)[::3]); cn=cl['N'].reshape(-1,3)[::3]; cr=cl['R'].reshape(-1,3)[::3]; hh=np.repeat(cl['hem'][:,None,2],cl['R'].shape[1],1).reshape(-1)[::3]
    for g in G:     # dark wool stays under the blanket
        if g['n'] not in ('body','skirt','legH','mane','crest'): continue
        d,j=ct.query(g['G']); wo.cutshort(g,(((g['G']-cr[j])*cn[j]).sum(-1)>-.018)&(d<.22)&(g['G'][...,2]>hh[j]-.02)&(g['G'][...,0]<.02))
    def beardy(P,N):
        q=(P-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; y=P[:,1]/sk.HS; n=len(P); a=np.abs(y); eye=np.linalg.norm(np.c_[u-.235,a-.150,w-.055]/[.030,.05,.026],axis=1)<1; m=P-hp(.590,0,-.030); nose=(m[:,0]>.045-.35*np.clip(m[:,2]-.055,0,1)*0)&(m[:,2]>-.16); nose|=(m[:,0]>.0)&(np.abs(m[:,2])<.085); lip=(m[:,0]>-.03)&(np.abs(m[:,2]+.05)<.035); plate=(u<.17-.5*a)&(w>.07); jaw=(w<-.13); D=sk.AX*.85+np.outer(np.sign(y),sk.LAT)*(.55*np.clip(a/.15,0,1))[:,None]-sk.FR*(.35*(a/.15))[:,None]+R3(n,.13); up=st(.30,.42,u)*(w>.02)[...]*1.; D=D-sk.AX*(0*up)[:,None]
        L=np.where(jaw,.130+.10*st(.62,.2,u),.045+.035*st(.45,.0,u))*rg.uniform(.7,1.25,n); L=np.where(u>.46,L*.55,L); L=np.where(np.hypot(u-.235,w-.05)<.085,L*.5,L); return dict(on=~eye&~nose&~lip&~plate&~((w<-.06)&(u>.40)),L=L,D=D,w=np.clip(L*.20,.010,.030),col=np.where(jaw,8+rg.integers(0,5,n),np.where(rg.random(n)<.45,14,9+rg.integers(0,4,n))),lift=np.where(jaw,.3,.16),grav=np.where(jaw,.4,.05),off=np.where(jaw,.03,.006),curl=np.where(jaw,.004,.0008),wave=.12)
    patch('face',H,hd,17000,beardy,'headjaw',K=7,coll=H,prongs=2); g=G[-1]; q=(g['G']-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; bad=(np.linalg.norm(np.stack([(u-.238)/.027,(np.abs(q[...,1])-.165)/.07,(w-.075)/.050],-1),axis=-1)<1).any(1)
    for k in ('G','N','w','col'): g[k]=g[k][~bad]
    for k in 'FH':
        def shank(P,N):
            z=P[:,2]; n=len(P); D=np.c_[-.25+0*z,0*z,-1+0*z]+N*.12+R3(n,.13); L=np.interp(z,[.10,.2,.45,.75,1.],[.085,.115,.17,.24,.25])*rg.uniform(.75,1.2,n); light=st(.55,.12,z+rg.normal(0,.05,n)); col=np.clip(np.round(11.5-4.3*light+rg.normal(0,1.2,n)),7,13).astype(int); col=np.where((z<.26)&(rg.random(n)<.45),15,col); ok=(z>.115)&(z<1.12) if k=='F' else (z>.115)&((z<.66)|(P[:,1]<.22)&(z<.8)); return dict(on=ok,L=L,D=D,w=np.interp(z,[.1,.5,1],[.024,.034,.044]),col=col,lift=.35,grav=.32,off=np.interp(z,[.1,.3,.8],[.028,.042,.05]),curl=.003,wave=.14)
        patch('leg'+k,L[k],lg[k],6000,shank,'leg'+k+'L',K=9,mir=True,prongs=3,coll=L[k])
    for g in G:
        if g['n']=='legH': d,j=ct.query(g['G']); wo.cutshort(g,(((g['G']-cr[j])*cn[j]).sum(-1)>-.018)&(d<.22)&(g['G'][...,2]>hh[j]-.02))
    ev=dict(v=p['v']*[1,1,1],f=p['f']); Ev=Vol(e1-.25,e0+.2,.01); n=260
    a=rg.random(n); Pp=e0+(e1-e0)*a[:,None]+rg.normal(0,.012,(n,3)); Nn=nrm(rg.normal(0,1,(n,3))+[0,0,.6]); D=nrm(np.tile(e1-e0,(n,1))+[0,0,-.06]+rg.normal(0,.05,(n,3))); g=wo.grow(Vol((5,5,5),(5.1,5.1,5.1),.05),Pp,Nn,D,.09*rg.uniform(.7,1.3,n),7,rg,lift=.25,grav=.18,off=.0); d=dict(n='ear',G=g,N=Nn,w=np.full(n,.020),col=8+rg.integers(0,5,n),b='earL',prongs=2); G+=[d,dict(d,G=g*[1,-1,1],N=Nn*[1,-1,1],b='earR')]
    # cream fringe along the hem and the sheepskin under the saddle
    R,NN,S,Pl=cl['R'],cl['N'],cl['S'],cl['P']; n=int(3400*density); i=rg.integers(1,len(Pl)-1,n); fl=np.clip(.55+.9*noise(np.c_[Pl[i]*5,0*Pl[i],0*Pl[i]],1.,17),.15,1.25); Hm=cl['hem'][i]+cl['hemN'][i]*.004; up=rg.uniform(0,.085,n); Pp=Hm+[0,0,1]*up[:,None]; Nn=cl['hemN'][i]; g=wo.grow(Vol((5,5,5),(5.1,5.1,5.1),.05),Pp,Nn,np.c_[np.zeros((n,2)),-np.ones(n)]+rg.normal(0,.16,(n,3)),(.10+.11*fl)*rg.uniform(.7,1.15,n),10,rg,lift=.5,grav=.22,off=.0,curl=.020*rg.uniform(.6,1.4,n),wave=.105); G.append(dict(n='fringe',G=g,N=Nn,w=rg.uniform(.034,.056,n),col=rg.integers(0,6,n),b='cloth',prongs=3))
    n=int(5200*density); i=rg.integers(1,len(Pl)-1,n); m=int(np.searchsorted(S,.31)); j=(rg.random(n)**.6*m).astype(int); Pp=R[i,j]+NN[i,j]*.004; Nn=NN[i,j]; T_=nrm(R[i,j+3]-R[i,j]); sd=(np.abs(Pp[:,0]-ge.SEAT[0])<.27)&(np.abs(Pp[:,1])<.17); g=wo.grow(field_off(B,.082),Pp,Nn,T_+rg.normal(0,.35,(n,3)),rg.uniform(.15,.24,n),10,rg,lift=.3,grav=.2,off=.026,curl=.022,wave=.12); ok=~sd; G.append(dict(n='pelt',G=g[ok],N=Nn[ok],w=rg.uniform(.036,.054,n)[ok],col=np.clip(np.round(2.6+rg.normal(0,1.6,n)),0,6).astype(int)[ok],b='cloth',prongs=3))
    n=int(700*density); X=rg.uniform(ge.RIDGE[1]-.10,ge.RIDGE[0]+.02,n); Pp=np.c_[X,rg.normal(0,.05,n),np.full(n,1.8)]; Pp=B.snap(Pp,.085,40); Nn=B.grad(Pp); ok=np.abs(X-ge.SEAT[0])>.26; g=wo.grow(field_off(B,.082),Pp,Nn,np.c_[-np.ones(n),rg.normal(0,.8,n),0*X],rg.uniform(.15,.24,n),10,rg,lift=.3,grav=.16,off=.030,curl=.022,wave=.12); G.append(dict(n='pelt',G=g[ok],N=Nn[ok],w=rg.uniform(.03,.045,n)[ok],col=rg.integers(0,5,n)[ok],b='cloth',prongs=3))
    log('guides',sum(len(g['G']) for g in G),round(time.time()-t0,1)); return dict(parts=parts,wool=G,U=U,B=B,T=T,H=H,L=L,cloth=cl,seat=ge.SEAT.copy(),ring=ring)
def field_off(V,o): W=Vol(V.lo,V.lo+(V.n-1)*V.vox,V.vox); W.d=V.d-F(o); return W
SOFT=dict(face=.8,ear=.5)
def ribs(g,rg,**k):
    v,f,uv,N,i=wo.ribbons(g['G'],g['N'],g['w'],rg,np.asarray(g['col']),prongs=k.pop('prongs',g['prongs']),**k); s=SOFT.get(g['n'],.62); return v,f,uv,nrm(N*(1-s)+g['N'][i]*s),i
