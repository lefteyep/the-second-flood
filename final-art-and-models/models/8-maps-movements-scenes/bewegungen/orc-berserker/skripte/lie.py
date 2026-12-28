"""how a dead one lies: least and mean height of each part at the end of the clip"""
import sys, json, numpy as np
f=sys.argv[1]; m=json.load(open(f'mesh_{f}.json')); v=np.array(m['v']); b=json.load(open(f'out/{f}.json')); nb=b['joints']; A=np.fromfile(f'out/{f}.bin','<f4').reshape(-1,nb,3,4); P=v[:,:3]; j=v[:,3:7].astype(int); w=v[:,7:11]; dom=j[np.arange(len(P)),w.argmax(1)]
for c in b['clips']:
    if c['name'] in sys.argv[2:]:
        a=A[c['start']+c['frames']-1]; y=sum(w[:,k]*(np.einsum('ni,ni->n',a[j[:,k]][:,1,:3],P)+a[j[:,k]][:,1,3]) for k in range(4)); print(c['name'],' '.join(f"{b['names'][d]}:{np.sort(y[dom==d])[:4].mean():.2f}/{y[dom==d].mean():.2f}" for d in range(nb) if (dom==d).any()))
