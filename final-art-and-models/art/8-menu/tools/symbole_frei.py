# Freisteller für einen Gegenstand auf ebenem grauem Grund
import numpy as np
from scipy import ndimage as nd
def frei(c):
    bg=np.median(np.concatenate([c[:20].reshape(-1,3),c[-20:].reshape(-1,3)]),0);d=np.abs(c-bg).max(2);m=d<16
    yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(np.float32);B=np.stack([np.ones_like(xx),xx/1000,yy/1000,(xx/1000)**2,(yy/1000)**2,xx*yy/1e6],-1);i=np.flatnonzero(m)[::17];k,*_=np.linalg.lstsq(B.reshape(-1,6)[i],c.reshape(-1,3)[i],rcond=None);bg=B@k
    d=np.abs(c-bg).max(2);fl=(nd.uniform_filter(d,5)<8)&(d<12);lab,n=nd.label(fl);s=np.bincount(lab.ravel());r=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1])
    g=np.array([k>0 and ((k in r and s[k]>50) or s[k]>700) for k in range(n+1)]);hart=g[lab];st=nd.binary_dilation(hart,iterations=4)&~hart
    al=np.ones(c.shape[:2],np.float32);al[hart]=0;al[st]=np.clip((d[st]-7)/28,0,1);v,k=nd.label(al>.4);s=np.bincount(v.ravel());s[0]=0;al*=nd.binary_dilation(s[v]>s.max()*.05,iterations=3)
    return np.clip((c-(1-al[...,None])*bg)/np.maximum(al[...,None],.2),0,255),al
