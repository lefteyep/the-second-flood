"""python dicht.py BANK.json ... : soldiers at the closest distance the rules allow (0.90 m). How much of a sword or shield is inside a neighbour's trunk, how much of a body inside a body"""
import sys,json,numpy as np
import clips as c; from motion import I
V,J,W,dom=c._V,c._J,c._W,c._dom; A=np.pi/180
V=V.copy(); _k=dom==I('itemL'); _o=V[dom==I('handL')].mean(0); V[_k]=_o+(V[_k]-_o)*1.22; print('shield around',_o)
def load(f):
    j=json.load(open(f)); D=np.fromfile(f.replace('.json','.bin'),'<f4').reshape(-1,24,3,4); return {k['name']:D[k['start']:k['start']+k['frames']] for k in j['clips']}
def pts(M): return sum(W[:,k,None]*(np.einsum('vab,vb->va',M[J[:,k],:,:3],V)+M[J[:,k],:,3]) for k in range(4))
tr=np.isin(dom,[I(x) for x in('hips','spine','chest','head')]); it={s:dom==I('item'+s) for s in 'LR'}; bod=~(it['L']|it['R'])
for f in sys.argv[1:]:
    B=load(f); print(f)
    for group in (('ready','ready2','ready3'),('walk','walk2'),('run','run2'),('idle','idle2','idle3'),('attack','attack2','attack3','attack4','attack5','attack6')):
        P=[pts(B[n][i]) for n in group for i in np.linspace(0,len(B[n])-1,6).astype(int)]; r=np.random.default_rng(1); s=dict(sword=[],shield=[],body=[]); wid=[]
        for t in range(240):
            a,b=P[r.integers(len(P))],P[r.integers(len(P))]; w=r.uniform(0,2*np.pi); o=np.array([np.sin(w),0,np.cos(w)])*.9; y=r.normal()*.35; R=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); a=a@R.T+o   # both look roughly the same way
            z=b[tr]; 
            def inside(q):
                n=0
                for h0 in np.arange(.8,1.8,.1):
                    k=z[(z[:,1]>h0-.05)&(z[:,1]<h0+.15)]; m=q[(q[:,1]>=h0)&(q[:,1]<h0+.1)]
                    if len(k)<4 or not len(m): continue
                    mi,ma=np.percentile(k[:,[0,2]],[8,92],axis=0); ce=(mi+ma)/2; ra=np.maximum((ma-mi)/2,.08); n+=((((m[:,[0,2]]-ce)/ra)**2).sum(1)<1).sum()
                return n/len(q)
            s['sword'].append(inside(a[it['R']])); s['shield'].append(inside(a[it['L']])); s['body'].append(inside(a[bod]))
        print(f'  {group[0]:7s}',' '.join(f'{k}: {np.mean(np.array(v)>.02)*100:4.0f}% of pairs, mean depth {np.mean(v)*100:4.1f}%' for k,v in s.items()),' reach side %.2f front %.2f'%(np.mean([np.abs(p[:,0]).max() for p in P]),np.mean([p[:,2].max() for p in P])))
