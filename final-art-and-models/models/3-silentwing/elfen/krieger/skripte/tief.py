import sys,numpy as np,json
a,r=sys.argv[1],__import__('importlib').import_module(sys.argv[2]) if 0 else None
Z=np.load(a+'/netz.npz'); nm=sys.argv[2].split(',')
for f in map(int,sys.argv[3].split(',')):
    T=np.einsum('nk,nkij->nij',Z['w'],Z['M'][f][Z['J']]); z=(T[:,2,:3]*Z['P']).sum(1)+T[:,2,3]; b=Z['J'][:,0]
    print(f,{nm[k]:round(float(z[b==k].min()),3) for k in np.unique(b) if z[b==k].min()<-.012})
