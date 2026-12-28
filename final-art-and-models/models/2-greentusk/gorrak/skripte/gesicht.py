"""gesicht.py : roh3 -> roh4: helmet tilted back, eyes opened, nose narrower (paint stays on its points)"""
import pickle,numpy as np,gorrak as w; from sd import K
S=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def verschieben(v,name,bone):
    v=v.copy()
    if name=='schaedel':
        a=np.radians(6.5); c=np.array([.52,0,1.86]); q=v-c; x,z=q[:,0].copy(),q[:,2].copy(); q[:,0]=x*np.cos(a)-z*np.sin(a); q[:,2]=x*np.sin(a)+z*np.cos(a); return q+c+[.004,0,.022]
    if name in('head','eye'):
        x,y,z=v.T; f=S(.60,.68,x)
        # nose: narrow bridge, nostrils a little narrower
        m=S(.70,.745,x)*(1-S(.09,.15,np.abs(y))); k=np.interp(z,[1.50,1.56,1.60,1.64,1.67,1.71],[1,.88,.80,.66,.70,1.]); v[:,1]=y*(1-m*(1-k)) if name=='head' else y
        # lids apart
        for s in(1,-1):
            d=((np.abs(y-s*.092))/.062)**2; up=S(1.652,1.672,z)*np.exp(-d-(np.maximum(z-1.685,0)/.055)**2); dn=S(1.648,1.632,z)*np.exp(-d-(np.maximum(1.625-z,0)/.03)**2)
            if name=='head': v[:,2]+=f*(.0165*up-.0085*dn)
    return v
if __name__=='__main__':
    P=pickle.load(open('/root/w/painted_g_roh3.pkl','rb'))
    for p in P:
        if p.name in('schaedel','head'): p.v=verschieben(p.v,p.name,p.bone).astype(p.v.dtype)
        if p.name=='eye': c=p.v.mean(0); p.v=((p.v-c)*1.08+c+[.007,0,.003]).astype(p.v.dtype)
    pickle.dump(P,open('/root/w/painted_g_roh4.pkl','wb'),4)
