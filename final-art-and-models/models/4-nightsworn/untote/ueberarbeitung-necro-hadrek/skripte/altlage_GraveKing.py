"""Wo lagen verschobene Teile in der alten Fassung (fig_GraveKingAlt3.py), ueber die die Blaetter gemalt wurden?"""
import numpy as np
b=np.radians(4);c,s=np.cos(b),np.sin(b);KR=np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32);HO=np.array((.375,0,2.365),np.float32);KF=np.array((1,.92,1.055),np.float32)
def lage(teil,P,N):
    if teil in('schaedel','knochenwulst','krone','kronnaegel','schlund'):
        n=(N@KR)*KF;return ((P-HO)@KR/KF)@KR.T+HO,(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9))@KR.T
    return P,N
