"""FIG=<Name> python kette_neu.py <alte Bank ohne Endung> <neue Bank ohne Endung> : rechnet nur die haengenden Ketten einer fertigen Bank neu (neue Gelenke und Spitze aus fig_<Name>.json), alles andere bleibt Bild fuer Bild gleich."""
import sys,json,shutil,numpy as np,umotion as U
from multiprocessing import get_context
alt,neu=sys.argv[1:3];d=json.load(open(alt+'.json'));nj=d['joints'];B=np.fromfile(alt+'.bin','<f4').reshape(-1,nj,3,4).astype(float);G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
def eins(c):
    s=slice(c['start'],c['start']+c['frames']);R=G.T@B[s,:,:,:3]@G;H=U.HEAD[:nj];T=B[s,:,:,3]@G+np.einsum('nbij,bj->nbi',R,H);ks=[U.I(n) for n in U.HANG]
    if c['frames']>2:
        for k in U.FIG['chains']: U.hanging(k,R,T,c['loop'])
    if c['loop']: R[-1]=R[0];T[-1]=T[0]
    X=B[s].copy();X[:,ks]=np.concatenate([G@R@G.T,((T-np.einsum('nbij,bj->nbi',R,H))@G.T)[...,None]],-1)[:,ks];return X
if __name__=='__main__':
    with get_context('fork').Pool(4) as p: X=np.concatenate(p.map(eins,d['clips'],1))
    assert np.isfinite(X).all();k=[i for i,n in enumerate(d['names']) if n not in U.HANG];print('uebrige Gelenke max. Unterschied',np.abs(X-B)[:,k].max());X.astype('<f4').tofile(neu+'.bin');shutil.copyfile(alt+'.json',neu+'.json')
