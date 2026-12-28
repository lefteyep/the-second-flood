"""dirt on Tamrin's coat: weight 0..0.8 at points V (m). Used by flecken.py (texture) and blatt.py (picture of the full model)"""
import numpy as np,ek
def dirt(V):
    sst=ek.sst; nz=lambda k,s,o_:ek.fbm(V*[1,1,.72],k,o_,s); a=nz(13,5,4); b_=nz(34,8,4); e=nz(120,11,3); g=nz(6,3,2); a,b_,e,g=[x/x.std() for x in(a,b_,e,g)]
    low=sst(1.12,.30,V[:,2]); hem=sst(.74,.26,V[:,2]); th=lerp=1.35-.75*low; big=sst(th,th+.75,a+.45*b_+.22*e+.25*g); small=sst(1.7-.5*low,2.1-.5*low,b_+.35*e); mud=hem*sst(-.7,1.1,b_*.6+a*.5+.3*e); w=np.clip(.62*big*(.25+.75*low)+.45*small*(.3+.7*low)+.85*mud+.16*low*sst(.95,.45,V[:,2]),0,.88)
    return w*np.where(V[:,2]>1.17,.35,1.)
TINT=np.array([.43,.29,.17])
