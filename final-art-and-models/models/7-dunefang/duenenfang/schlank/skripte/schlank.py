"""schlank.py : hyena and wolf, not bear. Narrower shoulders, chest and hips, leaner arms and legs, on the finished figure (no new export, colours travel along).
form(P,N,J,W,g,name) is called by glb.py when SCHLANK=1 (metres, facing +X, left +Y); bank(src,dst,g,name) moves the arms inward by the same amount in all movements and straightens the stance.
python3 schlank.py bank SRC.json DST.json game_module Name"""
import sys,json,importlib,numpy as np
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
#          chest width, waist, upper arm, forearm, thigh, shin, upper body lifted by and arms drawn in by (degrees), ears, width of the sabre
ART=dict(DunefangWarrior=dict(brust=.80,taille=.90,arm=.76,fore=.70,ober=.84,unter=.92,auf=5,an=6,anR=-3),TuskThrower=dict(brust=.74,taille=.88,arm=.72,fore=.66,ober=.82,unter=.90,auf=5,an=6),
 SaltCaller=dict(brust=.70,taille=.84,arm=.72,fore=.70,ober=.80,unter=.88,auf=7,an=5,anR=0),BladeWolf=dict(brust=.76,taille=.84,arm=.72,fore=.66,ober=.80,unter=.90,auf=11,an=7,ohr=.80,klinge=1.6))
KETTE=('arm','fore','hand','item','claw','ball')
def kopf(g):
    H={n:np.array(g.R.head[n],float) for n in g.R.names}
    return {k:v/100 for k,v in H.items()} if max(np.abs(v).max() for v in H.values())>20 else H
def teil(n): return n[:-1] if n[-1] in 'LR' else n
def weg(n,o,H): return (o['brust']-1)*H['arm'+n[-1]][1]      # how far this arm moves (to the middle)
def form(P,N,J,W,g,name):
    o=ART[name]; H=kopf(g); names=list(g.R.names); z=P[:,2]; s=np.interp(z,[.55,.95,1.14,1.40,1.62,1.76,1.90],[1,.93,o['taille'],o['brust'],o['brust'],.90,1.]); w=W/np.maximum(W.sum(1,keepdims=True),1e-9)
    Q=np.zeros_like(P); M=np.zeros_like(P); rum=P.copy(); rum[:,1]*=s; nr=N.copy(); nr[:,1]/=s
    for j,n in enumerate(names):
        a=np.where(J==j,w,0).sum(1); i=np.flatnonzero(a>0)
        if not len(i): continue
        t=teil(n); v=P[i]; k=N[i]
        if t in KETTE and n!='ball' or n=='ball':
            sd=n if n!='ball' else 'xR'; u=v.copy()
            if t in('arm','fore'):
                A,B=H[n],H[('fore' if t=='arm' else 'hand')+n[-1]]; d=B-A; q=np.clip(((v-A)@d)/(d@d),0,1); ax=A+q[:,None]*d; r=o[t]+(0 if t=='arm' else (1-o[t])*.7)*st(.55,1.,q); u=ax+(v-ax)*np.asarray(r)[...,None] if np.ndim(r) else ax+(v-ax)*r
            if n=='itemR' and 'klinge' in o:      # broader blade: grows across its length, away from the grip
                c=v.mean(0); E=np.linalg.svd(v[::9]-c,full_matrices=False)[2]; l=(v-c)@E.T; fern=np.linalg.norm(v-H['handR'],axis=1); lg=l[:,0]*np.sign(np.corrcoef(l[:,0],fern)[0,1]); mitte=np.array([np.median(l[np.abs(lg-x)<.03,1]) if (np.abs(lg-x)<.03).any() else 0 for x in np.linspace(lg.min(),lg.max(),40)]); m_=np.interp(lg,np.linspace(lg.min(),lg.max(),40),mitte); f_=1+(o['klinge']-1)*st(np.percentile(lg,45),np.percentile(lg,60),lg); u=v+((l[:,1]-m_)*(f_-1))[:,None]*E[1]
            u[:,1]+=weg(sd,o,H)
        elif t in('thigh','shin'):
            A,B=H[n],H[('shin' if t=='thigh' else 'foot')+n[-1]]; d=B-A; q=np.clip(((v-A)@d)/(d@d),0,1); ax=A+q[:,None]*d; r=o['ober' if t=='thigh' else 'unter']; u=ax+(v-ax)*r
        elif t=='ear' and 'ohr' in o: u=H[n]+(v-H[n])*o['ohr']
        elif n in('head','jaw','earL','earR') or t in('foot','toes'): u=v
        else: u=rum[i]; k=nr[i]
        Q[i]+=a[i,None]*u; M[i]+=a[i,None]*k
    return Q,M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9)
def dreh(ax,w):
    K=np.zeros((len(ax),3,3)); K[:,0,1]=-ax[:,2]; K[:,0,2]=ax[:,1]; K[:,1,0]=ax[:,2]; K[:,1,2]=-ax[:,0]; K[:,2,0]=-ax[:,1]; K[:,2,1]=ax[:,0]; w=np.asarray(w)[:,None,None]; return np.eye(3)+np.sin(w)*K+(1-np.cos(w))*K@K
def riss(P,F,g):
    """tusk thrower's shawl: real folds, a deeply torn hem with two long slits. P is changed in place (rest shape), returns the triangles that stay"""
    from scipy.spatial import cKDTree
    v=[p.v for p in g.teile()[1] if p.name=='umhang'][0]; d,_=cKDTree(v[::2]).query(P,workers=-1); an=[p.v[::4] for p in g.teile()[1] if p.name in('koerper','koecher','riemen','guertel','rock')]; d2,_=cKDTree(np.concatenate(an)).query(P,workers=-1); m=(d<.006)&(d<d2); x,y,z=P.T; t=st(1.62,1.05,z)*m if False else (1-st(1.05,1.62,z))*m
    u=(y+.34)/.51; P[:,0]-=t*(.030*np.sin(y*46+z*3)+.022*np.sin(y*83-z*5)+.020+.10*t); P[:,1]+=t*(.34*(u-.42))
    rg=np.random.default_rng(8); kn=np.linspace(-.1,1.1,49); zack=np.where(np.arange(49)%2,rg.uniform(.05,.15,49),rg.uniform(0,.035,49)); saum=.955+np.interp(u,kn,zack)+.20*np.exp(-((u-.90)/.14)**2)+.15*np.exp(-((u-.0)/.16)**2)
    c=(z<saum)
    for u0,top,br,sch in((.36,1.46,.085,.10),(.70,1.36,.10,-.08),(.14,1.20,.07,.03)): mitte=u0+sch*(top-z)+.012*np.sin(z*60+u0*9); c|=(np.abs(u-mitte)<br*np.clip((top-z)/(top-.95),0,1)**.8*(1+.35*np.sin(z*95+u0*20)))
    c&=m; print('shawl points',int(m.sum()),'torn away',int(c.sum())); return ~c[F].any(1)
def bank(src,dst,mod,name):
    import fig2glb as f2
    g=importlib.import_module(mod); o=ART[name]; H=kopf(g); names=list(g.R.names); G=f2.C@np.diag([1,-1,1.]); B=json.load(open(src)); D=np.fromfile(src[:-4]+'bin','<f4').reshape(-1,len(names),3,4).astype(float); ch=names.index('chest'); sp=names.index('spine'); oben=[i for i,n in enumerate(names) if teil(n) in KETTE or n in('chest','neck','head','jaw','earL','earR','capeA','capeB')]
    for i,n in enumerate(names):
        if teil(n) in KETTE: d=G@np.array([0,weg('xR' if n=='ball' else n,o,H),0]); D[:,i,:,3]+=np.einsum('fij,j->fi',D[:,ch,:,:3]-D[:,i,:,:3],d)
    for c in B['clips']:      # lift the upper body: full in standing and walking, half in blows, not while falling
        n=c['name'].lower(); m=c['frames']; f=np.interp(np.arange(m)/m,[0,.4],[1,0]) if n.startswith(('death','swept')) else np.full(m,.7 if n.startswith(('attack','strike')) else 1.)
        a=slice(c['start'],c['start']+c['frames']); E=D[a]
        for ge,wer in((.35,[sp]+oben),(.65,oben)):
            pv=G@H['spine' if len(wer)>len(oben) else 'chest']; j0=sp if len(wer)>len(oben) else ch; piv=np.einsum('fij,j->fi',E[:,j0,:,:3],pv)+E[:,j0,:,3]; hip=E[:,names.index('hips'),:,:3]; ax=np.einsum('fij,j->fi',hip,G@np.array([0,1.,0])); ax/=np.linalg.norm(ax,axis=1,keepdims=True); R=dreh(ax,-np.radians(o['auf']*f*ge)*np.sign(np.linalg.det(G)))
            alt=E[:,names.index('head'),:,:3].copy()
            for i in wer: E[:,i,:,3]=np.einsum('fij,fj->fi',R,E[:,i,:,3]-piv)+piv; E[:,i,:,:3]=R@E[:,i,:,:3]
            hk=G@H['head']; hj=names.index('head'); hp=np.einsum('fij,j->fi',E[:,hj,:,:3],hk)+E[:,hj,:,3]      # the head keeps looking where it looked
            for i in [k for k,n_ in enumerate(names) if n_ in('head','jaw','earL','earR')]: E[:,i,:,3]=np.einsum('fji,fj->fi',R,E[:,i,:,3]-hp)+hp; E[:,i,:,:3]=np.swapaxes(R,1,2)@E[:,i,:,:3]
        t_=np.arange(c['frames'])/max(c['frames']-1,1); an=np.ones(c['frames']) if n.startswith(('idle','ready','walk','run')) else np.clip(np.maximum(1-t_/.2,(t_-.8)/.2),0,1)
        if n.startswith(('death','swept')): an=np.clip(1-t_/.2,0,1)
        for sd,sg in(('L',1),('R',-1)):      # arms closer to the body; free while striking
            j0=names.index('arm'+sd); pv=G@H['arm'+sd]; pv=pv+G@np.array([0,weg('arm'+sd,o,H),0]); piv=np.einsum('fij,j->fi',E[:,j0,:,:3],pv)+E[:,j0,:,3]; ax=np.einsum('fij,j->fi',E[:,ch,:,:3],G@np.array([1.,0,0])); ax/=np.linalg.norm(ax,axis=1,keepdims=True); R=dreh(ax,np.radians(o.get('anR',o['an']) if sd=='R' else o['an'])*an*-sg*np.sign(np.linalg.det(G)))
            for i,n_ in enumerate(names):
                if teil(n_) in KETTE and (n_[-1]==sd or n_=='ball' and sd=='R'): E[:,i,:,3]=np.einsum('fij,fj->fi',R,E[:,i,:,3]-piv)+piv; E[:,i,:,:3]=R@E[:,i,:,:3]
        D[a]=E
    D.astype('<f4').tofile(dst[:-4]+'bin'); json.dump(B,open(dst,'w')); print('movements',dst,D.shape)
if __name__=='__main__' and sys.argv[1]=='bank': bank(*sys.argv[2:6])
