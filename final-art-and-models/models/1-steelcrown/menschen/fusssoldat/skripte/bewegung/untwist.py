"""python untwist.py BANK.json FIG.json [OUT.json]
Takes the wringing out of the arms: how far the upper arm turns about its own axis against the chest, and the forearm against the upper arm and the hand. Shoulder, elbow, wrist and hand stay exactly in place.
For every clip the calmest course is searched picture by picture (dynamic programming over 3 degree steps), so nothing flips when an arm goes straight up. Without OUT it only measures. Idea: drall.py of the crossbow thread."""
import sys,json,numpy as np
a=sys.argv[1:]; src,fig=a[:2]; dst=a[2] if len(a)>2 else None
F=json.load(open(fig)); H=F['heads']; H={k:np.array([v[1],v[2],v[0]],float) for k,v in (H.items() if isinstance(H,dict) else zip(F['names'],H))}
J=json.load(open(src)); n=J['names']; D=np.fromfile(src.replace('.json','.bin'),'<f4').reshape(-1,len(n),3,4).astype(float); T=lambda R:R.transpose(0,2,1)
def swing(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b,axis=1,keepdims=True); v=np.cross(a,b); c=b@a; K=np.zeros((len(b),3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]; return np.eye(3)+K+K@K/(1+np.maximum(c,-.985))[:,None,None],c
def ax(d,w): d=d/np.linalg.norm(d); K=np.array([[0,-d[2],d[1]],[d[2],0,-d[0]],[-d[1],d[0],0]]); return np.eye(3)+np.sin(w)[:,None,None]*K+(1-np.cos(w))[:,None,None]*(K@K)
def twist(R,d): S,c=swing(d,np.einsum('nij,j->ni',R,d)); Q=T(S)@R; e=d/np.linalg.norm(d); return np.arctan2((np.stack([Q[:,2,1]-Q[:,1,2],Q[:,0,2]-Q[:,2,0],Q[:,1,0]-Q[:,0,1]],1)@e)/2,(np.trace(Q,axis1=1,axis2=2)-1)/2),(1+c)/2
def put(j,R,p): D[:,j,:,3]=np.einsum('nij,j->ni',D[:,j,:,:3],p)+D[:,j,:,3]-np.einsum('nij,j->ni',R,p); D[:,j,:,:3]=R
B=np.arange(120)*np.pi/60; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
def course(pulls,own,R,P,d,lam=4.):
    """angle to add at every picture. pulls: [(twist, weight)], own: pull to the calculated angle, R bone, P parent (for the speed)"""
    out=np.zeros(len(R)); L=T(P)@R
    for c in J['clips']:
        i=np.arange(c['start'],c['start']+c['frames']); lp=np.abs(D0[i[0]]-D0[i[-1]]).max()<.02; m=len(i)
        if lp: i=np.concatenate([i[:-1]]*3)
        C=own*(1-np.cos(B))[None]+sum(k[i][:,None]*(1-np.cos(w[i][:,None]+B[None])) for w,k in pulls); v,_=twist(T(L[i[:-1]])@L[i[1:]],d); N=len(i); E=C[0].copy(); back=np.zeros((N,120),int)
        for t in range(1,N): Z=E[:,None]+lam*wrap(B[None]-B[:,None]+v[t-1])**2; back[t]=Z.argmin(0); E=Z.min(0)+C[t]
        q=np.zeros(N,int); q[-1]=E.argmin()
        for t in range(N-1,0,-1): q[t-1]=back[t,q[t]]
        q=np.unwrap(B[q]+np.concatenate([[0],np.cumsum(v)])); g=np.exp(-np.arange(-3,4)**2/2.); g/=g.sum(); q=np.convolve(np.pad(q,3,'reflect',reflect_type='odd'),g,'valid')-np.concatenate([[0],np.cumsum(v)])
        if lp: q=q[m-1:2*m-2]; q=np.append(q,q[0])
        out[c['start']:c['start']+m]=q
    return out
D0=D.copy(); o=[]
for s in 'LR':
    c,u,f,h=[n.index(x) for x in('chest','arm'+s,'fore'+s,'hand'+s)]; d=H['fore'+s]-H['arm'+s]; e=H['hand'+s]-H['fore'+s]; Rc,Ru,Rf,Rh=[D[:,x,:,:3].copy() for x in(c,u,f,h)]
    w,k=twist(T(Rc)@Ru,d)
    if dst: Ru=Ru@ax(d,course([(w,k)],.15,Ru,Rc,d)); put(u,Ru,H['arm'+s]); w,k=twist(T(Rc)@Ru,d)
    q=np.degrees(abs(w[k>.15])); o.append('arm%s %3.0f/%3.0f'%(s,np.median(q),q.max())); w,k=twist(T(Ru)@Rf,e); z,l=twist(T(Rh)@Rf,e)
    if dst: Rf=Rf@ax(e,course([(w,k),(z,l)],.05,Rf,Ru,e)); put(f,Rf,H['fore'+s]); w,k=twist(T(Ru)@Rf,e); z,l=twist(T(Rh)@Rf,e)
    for t,w in(('fore',w),('hand',z)): q=np.degrees(abs(w)); o.append('%s%s %3.0f/%3.0f'%(t,s,np.median(q),q.max()))
print(src.split('/')[-1],'median/most:',' '.join(o))
if dst: D.astype('<f4').tofile(dst.replace('.json','.bin')); json.dump(J,open(dst,'w'))
