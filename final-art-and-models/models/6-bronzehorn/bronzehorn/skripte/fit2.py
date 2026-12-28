import sys; from fit import *; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
def refine(name,sym=.5,smooth=2.0,reach=2.6,extra_pts=None):
    """moves the skin so that the landmarks meet the picture exactly (smooth field in the picture plane)"""
    q=np.load(name+'_fit.npz'); d=np.load('ict.npz'); c=np.load('corr.npz'); ok=q['ok']; v=q['v'].copy(); p=q['pose']; r=R.from_euler('yxz',p[:3]); f=float(q['f'])
    P=(v[c['idx'][ok]]*c['w'][ok][...,None]).sum(1); z=p[5]*10-r.apply(P)[:,2]; e=-q['err']; dv=r.inv().apply(np.stack([e[:,0]*z/f,-e[:,1]*z/f,0*z],1))
    m=np.hypot(*q['err'].T); good=m<np.percentile(m,97); P,dv=P[good],dv[good]
    # mirrored field for symmetry
    Pm=P*[-1,1,1]; dm=dv*[-1,1,1]
    A=RBFInterpolator(P,dv,smoothing=smooth,kernel='linear',neighbors=None); B=RBFInterpolator(Pm,dm,smoothing=smooth,kernel='linear')
    dist=np.minimum(cKDTree(P).query(v)[0],cKDTree(Pm).query(v)[0]); k=np.exp(-(np.maximum(dist-.8,0)/reach)**2)
    D=(1-sym/2)*A(v)+sym/2*B(v); 
    M=d['M'];F=d['F']
    # eyeballs move rigidly
    out=v+D*k[:,None]
    for n in ([4,5],[6,7]):
        i=np.unique(F[np.isin(M,n)]); i=i[i>=0]; out[i]=v[i]+(D*k[:,None])[i].mean(0)
    P2=(out[c['idx'][ok]]*c['w'][ok][...,None]).sum(1); qv=r.apply(P2)+[p[3],p[4],0]; z=p[5]*10-qv[:,2]; T=np.load(name+'_lm.npy')[:478][ok,:2]; pr=np.stack([q['size'][0]/2+f*qv[:,0]/z,q['size'][1]/2-f*qv[:,1]/z],1)
    print('after refine',np.hypot(*(pr-T).T).mean()); o=dict(q); o['v']=out; np.savez(name+'_fit.npz',**o)
def push(name,items,shapes={}):
    """sculpting by hand: (landmark ids, radius cm, movement cm in x(outwards) y(up) z(forward))"""
    q=dict(np.load(name+'_fit.npz')); d=np.load('ict.npz'); c=np.load('corr.npz'); v=q['v']; skin=~np.isin(np.arange(len(v)),np.arange(21451,24591)); ex=list(d['ex']); 
    for k,a in shapes.items(): v=v+a*d['EX'][ex.index(k)]
    lm=(v[c['idx']]*c['w'][...,None]).sum(1); out=v.copy()
    for (r_,l_),rad,mv in items:
        for i,m in ((r_,-1),(l_,1)): g=np.exp(-((v-lm[i])**2).sum(1)/rad**2)*skin; out+=g[:,None]*np.array([m*mv[0],mv[1],mv[2]])*(1 if r_!=l_ else .5)
    q['v']=out; np.savez(name+'_fit.npz',**q)
if __name__=='__main__':
    fit('yrsa',(1500,1500),18,lam_id=.08,lam_ex=.6,nid=100,wov=.3); refine('yrsa')
    push('yrsa',[((117,346),1.5,(.16,.05,.16)),((207,427),1.7,(-.32,0,-.30)),((214,434),1.4,(-.10,0,-.08)),((172,397),1.3,(.12,0,.05)),((198,420),.75,(-.10,0,0)),((196,419),.7,(-.09,0,.03)),((129,358),.65,(-.13,.02,-.03)),((4,4),.8,(0,.10,-.10)),((105,334),1.1,(0,-.06,.14)),((199,199),1.0,(0,0,.10)),((230,450),.7,(0,0,-.07)),((223,443),.9,(0,-.05,-.16)),((225,445),.7,(0,-.08,-.06)),((33,263),.6,(.02,.10,0)),((161,388),.5,(0,.09,0)),((246,466),.55,(.02,.11,0)),((226,446),.7,(0,.13,-.02)),((130,359),.6,(.01,.05,0)),((61,291),.75,(.03,.17,0)),((57,287),.7,(0,.05,.03)),((107,336),1.0,(-.03,-.10,.06))],dict(eyeWide_L=.32,eyeWide_R=.34,eyeSquint_L=.2,eyeSquint_R=.2,browDown_L=.3,browDown_R=.3,mouthPress_L=.25,mouthPress_R=.25))
