"""python rockflaeche.py : aeusserste Tuchflaeche des Grabwaechters messen, damit Ketten und Siegel aufliegen. Nach jeder Aenderung am Rock aufrufen, danach ketten, siegel, knoechel neu bauen."""
import pickle,os,numpy as np
from scipy.ndimage import maximum_filter
C=pickle.load(open(os.path.expanduser('~/un/cache/GraveGuard_1.8.pkl'),'rb'));o={}
V=np.concatenate([C[k][3][0] for k in('rockR','rockL','rockH','schurzV','schurzH','guertel')])
for n,s in(('v',1),('h',-1)):
    T=np.full((151,151),.10);w=V[(V[:,0]*s>.05)];a=np.rint((w[:,1]+.3)/.004).astype(int);b=np.rint((w[:,2]-.6)/.004).astype(int);m=(a>=0)&(a<151)&(b>=0)&(b<151);np.maximum.at(T,(a[m],b[m]),w[m,0]*s);o[n]=maximum_filter(T,3)
np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rockflaeche.npz'),**o);print({k:(v[75,60:125:10]).round(3) for k,v in o.items()})
