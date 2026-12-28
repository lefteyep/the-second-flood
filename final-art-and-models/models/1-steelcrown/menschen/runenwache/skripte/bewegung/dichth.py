"""dichth.py <mesh.json> <bank.json> ... : how often weapon or body of one soldier is inside the trunk of a neighbour at .90 m"""
import sys,json,numpy as np
m=np.array(json.load(open(sys.argv[1]))['v']); V,J,W=m[:,:3],m[:,3:7].astype(int),m[:,7:]; dom=J[np.arange(len(J)),W.argmax(1)]; tr=np.isin(dom,[1,2,3,4]); it=dom==20; bod=~it&(dom!=13)
def load(f): j=json.load(open(f)); D=np.fromfile(f.replace('.json','.bin'),'<f4').reshape(-1,24,3,4); return {k['name']:D[k['start']:k['start']+k['frames']] for k in j['clips']}
pts=lambda M:sum(W[:,k,None]*(np.einsum('vab,vb->va',M[J[:,k],:,:3],V)+M[J[:,k],:,3]) for k in range(4))
for f in sys.argv[2:]:
    B=load(f); print(f)
    for g in (('ready','ready2','ready3'),('walk','walk2'),('run','run2'),('idle','idle2','idle3'),('attack','attack2','attack3','attack4','attack5','attack6')):
        P=[pts(B[n][i]) for n in g for i in np.linspace(0,len(B[n])-1,6).astype(int)]; r=np.random.default_rng(1); s=dict(weapon=[],body=[])
        for t in range(300):
            a,b=P[r.integers(len(P))],P[r.integers(len(P))]; w=r.uniform(0,2*np.pi); o=np.array([np.sin(w),0,np.cos(w)])*.9; y=r.normal()*.35; R=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); a=a@R.T+o; z=b[tr]
            for k,q in (('weapon',a[it]),('body',a[bod])):
                n=0
                for h in np.arange(.8,1.8,.1):
                    c=z[(z[:,1]>h-.05)&(z[:,1]<h+.15)]; u=q[(q[:,1]>=h)&(q[:,1]<h+.1)]
                    if len(c)<4 or not len(u): continue
                    mi,ma=np.percentile(c[:,[0,2]],[8,92],axis=0); ce=(mi+ma)/2; ra=np.maximum((ma-mi)/2,.08); n+=((((u[:,[0,2]]-ce)/ra)**2).sum(1)<1).sum()
                s[k].append(n/len(q))
        out=[]
        for p in P: hx=p[it][:,[0,2]]; c=p[tr][:,[0,2]].mean(0); out.append((-(hx[:,0]-c[0]).min(),(hx[:,1]-c[1]).max()))
        print(f'  {g[0]:7s}',' '.join(f'{k}: {np.mean(np.array(v)>.02)*100:3.0f}% ({np.mean(v)*100:.1f}%)' for k,v in s.items()),' weapon reaches right %.2f, ahead %.2f'%tuple(np.mean(out,0)))
