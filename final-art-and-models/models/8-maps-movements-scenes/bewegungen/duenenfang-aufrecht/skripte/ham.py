import json,numpy as np
B=json.load(open('out/rauk.json')); F=json.load(open('fig_rauk.json')); n=sum(c['frames'] for c in B['clips']); d=np.fromfile('out/rauk.bin','<f4').reshape(n,-1,3,4); k=B['names'].index('itemL'); g=lambda v:np.array(v)[[1,2,0]]; c0=np.array(F['heads'][k])+1.107*np.array(F['face']); u=np.array(F['up'])
for c in B['clips']:
    if 'hit' in c:
        M=d[c['start']:c['start']+c['frames'],k]; e=[M[:,:,:3]@g(c0+s*.31*u)+M[:,:,3] for s in(1,-1)]; z=np.minimum(e[0][:,1],e[1][:,1]); x=M[:,:,:3]@g(c0)+M[:,:,3]; v=np.linalg.norm(np.diff(x,axis=0),axis=1)*30; h=round(c['hit']*(c['frames']-1)); print(c['name'],'hit',h,'fastest',v.argmax(),v.max().round(1),'end lowest',z.argmin(),z.min().round(2),'z around hit',z[h-2:h+5].round(2))
