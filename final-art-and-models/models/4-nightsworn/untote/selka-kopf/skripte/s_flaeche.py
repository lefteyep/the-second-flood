"""fine relief, colour and wax on the sculpted parts; writes aus/kopf_voll.npz (figure frame in metres: X forward, Y her left, Z up)"""
from s_form import *; from scipy.spatial import cKDTree
d=np.load('form.npz'); O={}
def norm(v,f): fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.stack([sum(np.bincount(f[:,i],fn[:,j],len(v)) for i in range(3)) for j in range(3)],1); return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def fig(w): w=np.asarray(w); return np.c_[-w[:,1],w[:,0],w[:,2]]/100+[0,0,2.33]
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); NZ=rauschen
def enge(v,n,sig,h=.3):
    """how closed in a spot is: share of filled space around it, 0 open to 1 deep"""
    lo=v.min(0)-3*sig-1; m=np.ceil((v.max(0)-lo+3*sig+1)/h).astype(int); q=np.floor((v-lo)/h).astype(int); return lo,m,q
def dunkel(D,lo,H,v,n):
    """occlusion from the blurred filled volume, measured just above the surface"""
    o=0
    for sig,w in((.45,.48),(1.4,.40),(3.2,.25)): c=max(1,int(sig/H/2.5)); g=gaussian_filter((D[::c,::c,::c]<0).astype(f32),sig/H/c); o=o+w*np.clip((map_coordinates(g,((v+n*sig*.35-lo)/H/c).T,order=1,mode='nearest')-.47)/.40,0,1)
    return o
from scipy.ndimage import binary_fill_holes
def feld(v,f,h=.2):
    """filled volume of a mesh with the inside marked, for the occlusion"""
    lo=v.min(0)-6; m=np.ceil((v.max(0)+6-lo)/h).astype(int); c=v[f].mean(1); P=np.concatenate([v,c]); q=((P-lo)/h).astype(int); g=np.zeros(m,bool); g[tuple(q.T)]=1; g=binary_fill_holes(g); return np.where(g,-1.,1.),lo,h
def linien(p,fr,seed,w): return np.exp(-(NZ(p,fr,seed,2)/w)**2)
J=np.concatenate([d['schaedel_v'],oeffnen(d['kiefer_v'])]); JF=np.concatenate([d['schaedel_f'],d['kiefer_f']+len(d['schaedel_v'])]); DF=feld(J,JF)
for k in('schaedel','kiefer'):
    v,f,h_=d[k+'_v'].copy(),d[k+'_f'],d[k+'_h']; n=norm(v,f); n*=np.sign((n*d[k+'_n']).sum(1).mean()) or 1; p=v; ki=k=='kiefer'
    hs=sst(.02,.14,h_); x,a,b=p.T; ax=np.abs(x)
    # bone: pores, hair cracks, a seam over the forehead, worn edges
    riss=linien(p,.33,21,.045)*sst(.0,.5,NZ(p,.18,22)); por=np.clip(NZ(p,2.6,8,2)-.55,0,1); hb=.05*NZ(p,.5,3)+.030*NZ(p,1.7,4)-.16*riss-.13*por
    # skin: drawn folds; on the forehead across, around the eye in rings, on the cheek lengthwise
    st=sst(1.6,3.2,b)*(a>-6); ba=sst(-3,-6,b); fo=(np.sin((b*4.6+1.5*NZ(p,.45,5)-.10*ax*ax*.6))*.5+.5)**2; r_=np.hypot((ax-4.0)/1.25,b+.05); ri=(np.sin(r_*6.2+1.3*NZ(p,.6,6))*.5+.5)**2*sst(4.6,2.8,r_)*(a>0)*sst(1.9,2.5,r_); q=p*[1.6,1.6,.35]; fa=np.abs(NZ(q,.9,7,3)); hh=-.13*fo*st-.12*ri-.26*ba*np.clip(.55-fa*1.6,0,1)-.07*np.clip(.4-np.abs(NZ(p,1.1,9,3)),0,1)+.03*NZ(p,3.,10,2)
    v=v+n*((1-hs)*hb+hs*hh)[:,None]
    if ki: v=oeffnen(v); 
    n=norm(v,f); D,lo,hD=DF; oc=dunkel(D,lo,hD,v,n if not ki else n)
    flk=NZ(p,.35,11); fl2=NZ(p,1.1,12); kn=np.array([.54,.435,.305])*(1+.14*flk+.08*fl2)[:,None]*np.array([1,1,1])+0; kn*=(1-.55*riss-.40*por)[:,None]; kn=kn*(1-.30*sst(.1,.9,NZ(p,.22,13)))[:,None]**np.array([.8,1.,1.35])
    hc=np.array([.245,.165,.108])*(1+.22*flk+.12*fl2)[:,None]; hc*=(1-.50*(fo*st*.8+ri)*.9)[:,None]; hc*=(.72+.5*np.clip(fa*1.6,0,1)*ba+.28*(1-ba))[:,None]; hc=hc*(1-.35*sst(.0,.9,NZ(p,.3,14)))[:,None]**np.array([1.,1.15,1.2])
    ka=np.exp(-((h_-.05)/.05)**2)*.35; c=kn*(1-hs)[:,None]+hc*hs[:,None]; c*=(1-ka)[:,None]; w_=np.clip(1-oc*1.25,.0,1)**1.35; c*=(w_*.97+.03)[:,None]**np.array([.88,1.,1.10])
    aug=np.exp(-(((ax-3.8)/2.1)**2+((b)/1.75)**2)**2)*sst(3.6,1.6,a)*(not ki); c*=(1-.93*aug)[:,None]; na=np.exp(-((x/1.7)**2+((b+3.9)/2.)**2)**2)*sst(4.1,2.9,a)*(a>0)*(not ki); c*=(1-.9*na)[:,None]
    mu=(ax<4.2)*((b<-9.6)&(a<2.6) if not ki else (b>-16.8)&(a<2.7)&(ax<3.1)); c*=np.where(mu,.12,1.)[:,None]
    O.update({k+'_v':fig(welt(v)),k+'_f':f,k+'_n':norm(fig(welt(v)),f),k+'_c':c.clip(0,1),k+'_h':hs,k+'_o':1-.8*oc,k+'_r':.60+.12*hs+.1*oc})
for k in('zahn_o','zahn_u'):
    v,f=d[k+'_v'],d[k+'_f']; b=v[:,2]; t=(sst(-9.6,-10.6,b) if k=='zahn_o' else sst(-13.8,-12.9,b)); c=np.array([.30,.205,.115])*(1-t)[:,None]+np.array([.60,.50,.35])*t[:,None]; c*=(1+.12*NZ(v,1.0,15)-.25*np.clip(NZ(v*[3,3,.4],1.2,16),0,1))[:,None]; c*=(.35+.65*sst(-1.,3.0,v[:,1]))[:,None]
    O[k+'_o']=.45+.55*sst(-1.,3.,v[:,1]); O[k+'_r']=np.full(len(v),.36)
    if k=='zahn_u': v=oeffnen(v)
    O.update({k+'_v':fig(welt(v)),k+'_f':f,k+'_n':norm(fig(welt(v)),f),k+'_c':c.clip(0,1)})
v,f=d['rachen_v'],d['rachen_f']; n=norm(fig(welt(v)),f); m=len(v)//2; wv=welt(v); wv[:,1]=np.where(wv[:,2]<-4,np.minimum(wv[:,1],np.interp(wv[:,2],[-9,-4],[.7,5.5])+.1*(np.arange(len(v))>=m)),wv[:,1]); O.update(rachen_v=fig(wv),rachen_f=f,rachen_n=n,rachen_c=np.tile([.006,.0045,.004],(len(v),1)),rachen_o=np.full(len(v),.2),rachen_r=np.full(len(v),.95))
# ---- wax: runs straight down out of the sockets, over cheek and jaw, and hangs in drops ----
W=np.concatenate([(O[k+'_v']-[0,0,2.33])*100 for k in('schaedel','kiefer')]); W=np.c_[W[:,1],-W[:,0],W[:,2]]; X0=C0[0]
def strom(x,z1,sx,r0,sd):
    s=np.sign(x); st=welt([(s*sx,2.3,-1.9),(s*(sx+.1),3.5,-2.15),(s*(sx+.15),4.1,-2.5)]); z=np.arange(st[-1][2]-.3,z1,-.35); wob=.16*np.sin(z*.9+sd)+.08*np.sin(z*2.3+sd*2); xs=X0+x+(st[-1][0]-X0-x)*np.exp(-(z[0]-z)/1.6)+wob; y=np.array([W[(np.abs(W[:,0]-a)<.35)&(np.abs(W[:,2]-c)<.3),1].min(initial=30.) for a,c in zip(xs,z)])
    y=np.r_[st[-1][1],y]; zz=np.r_[st[-1][2],z]; yy=np.minimum.accumulate(np.where(y<29,y,99)); yy=np.r_[yy[:2],gaussian_filter(yy,1.6)[2:]]; yy=np.minimum(yy,np.where(y<29,y,99)); P=np.c_[np.r_[st[-1][0],xs],yy-.12,zz]; P=np.r_[st[:-1],P]; q=np.linspace(0,1,len(P)); rr=np.random.default_rng(int(sd*10)); return P,r0*np.interp(q,[0,.12,.5,.90,.965,1],[1.5,1.25,.85,.62,1.0,.85])*(1+.10*np.sin(np.arange(len(P))*.8+sd))
Q=[strom(*a) for a in((-4.4,-12.6,4.2,.25,1.),(-5.2,-3.2,4.7,.17,2.),(4.7,-12.9,4.4,.26,5.),(3.7,-4.6,3.6,.18,4.))]
hw=.14; g=Gitter((-7+X0,-13,-13),(8.5+X0,9,10),hw); D=None
for P,rw in Q:
    e=None
    for i in range(0,len(P)-1): 
        lo=np.minimum(P[i],P[i+1])-1.6; hi=np.maximum(P[i],P[i+1])+1.6; I=[slice(max(int((lo[j]-g.lo[j])/hw),0),int((hi[j]-g.lo[j])/hw)+1) for j in range(3)]; sub=object.__new__(Gitter); sub.P=np.meshgrid(*[g.ax[j][I[j]] for j in range(3)],indexing='ij',sparse=True)
        if D is None: D=np.full(g.n,9.,f32)
        D[tuple(I)]=smin(D[tuple(I)],sub.tube([P[i],P[i+1]],[rw[i],rw[i+1]]),.35)
for s in(1,-1):
    for c,r in(((s*4.2,3.05,-2.0),(1.05,.8,.24)),((s*3.9,2.1,-1.95),(1.2,1.4,.34))): D=smin(D,g.ell(welt([c])[0],r,BA.T),.5)
v,f,_=netz(D,g.lo,hw); v=v+norm(v,f)*(.05*NZ(v,.8,17,2))[:,None]; n=norm(v,f); n*=np.sign((n[:,1]*0+1).mean()); c=np.array([.70,.60,.43])*(1+.07*NZ(v,.5,18))[:,None]*(.80+.20*sst(-12,2,v[:,2]))[:,None]; vf=fig(v); nf=norm(vf,f); O.update(wachs_v=vf,wachs_f=f,wachs_n=nf,wachs_c=c.clip(0,1),wachs_o=np.ones(len(v)),wachs_r=np.full(len(v),.34))
if __name__=='__main__':
    for k in('schaedel','kiefer','zahn_o','zahn_u','wachs'):           # normals to the outside
        v,f,n=O[k+'_v'],O[k+'_f'],O[k+'_n']; vol=(v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum()
        if vol<0: O[k+'_f']=f[:,::-1]; O[k+'_n']=-n
    np.savez('aus/kopf_detail.npz',**O); print({k:len(O[k]) for k in O if k.endswith('_f')})
