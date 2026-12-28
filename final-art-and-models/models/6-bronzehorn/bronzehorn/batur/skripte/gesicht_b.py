import numpy as np
q=dict(np.load('/root/w/batur_fit0.npz')); d=np.load('/root/w/ict.npz'); ex=list(d['ex']); v=q['v']
for n,a in dict(browDown=.8,browInnerUp=.1,eyeSquint=.35,cheekSquint=.2,mouthFrown=.3).items():
    for s in '_L','_R': v=v+a*d['EX'][ex.index(n+s)]
c=np.load('/root/w/corr.npz'); L=(v[c['idx']]*c['w'][...,None]).sum(1)
for k in(234,454): print(k,L[k])
sk=np.unique(d['F'][np.isin(d['M'],[0,1])]); sk=sk[sk>=0]; S=v[sk]; y0=L[454][1]
for y in np.arange(-6,7): k=abs(S[:,1]-y0-y)<.4; i=np.argmax(S[k][:,0]); print(y,S[k][i].round(2),end=' ')
for s in(1,-1):      # bigger old ears that stand out a little, as painted
    x=v[:,0]*s; r=v-np.array([0,1.7,1.2]); e=(v[:,2]/1.8)**2+((v[:,1]-1.9)/2.9)**2; k=np.clip((x-7.25)/.7,0,1)*np.clip((1.45-e)/.3,0,1); k=(k*k*(3-2*k))[:,None]
    v=v+k*(r*[0,.30,.34]+np.stack([s*(.30*np.clip((x-7.2),0,2)+.25*np.clip(-v[:,2]+1,0,3)),0*x,0*x],-1))
q['v']=v; np.savez('/root/w/batur_fit.npz',**q)
