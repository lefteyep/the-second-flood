"""where the ball is and when it is fastest: python ball.py fig joint"""
import json,sys,numpy as np
fig,jn=sys.argv[1:3]; B=json.load(open(f'out/{fig}.json')); F=json.load(open(f'fig_{fig}.json')); n=sum(c['frames'] for c in B['clips']); d=np.fromfile(f'out/{fig}.bin','<f4').reshape(n,-1,3,4); t=np.array(F['chains'][0]['tip'])[[1,2,0]]; k=B['names'].index(jn)
for c in B['clips']:
    if c['name'].startswith(('attack','cast','ult')):
        M=d[c['start']:c['start']+c['frames'],k]; x=M[:,:,:3]@t+M[:,:,3]; v=np.linalg.norm(np.diff(x,axis=0),axis=1)*30; i=x[:,2].argmax(); print(c['name'],'hit',round(c['hit']*(c['frames']-1)),'fastest',v.argmax(),round(v.max(),1),'m/s; farthest front',i,x[i].round(2),'; lowest',x[:,1].argmin(),x[:,1].min().round(2))
