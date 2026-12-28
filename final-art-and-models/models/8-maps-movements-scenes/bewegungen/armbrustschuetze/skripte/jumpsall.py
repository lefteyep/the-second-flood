"""arms or legs that flip within one picture: largest turn of a joint RELATIVE TO ITS PARENT, flood clips"""
import json,sys,numpy as np
for f in sys.argv[1:] or ['out/footman','orc/out/orc','yrsa/out/yrsa','tier/out/hyena','tier/out/wolf','tier/out/bear']:
    B=json.load(open(f+'.json')); n=sum(c['frames'] for c in B['clips']); d=np.fromfile(f+'.bin','<f4'); J=d.size//(n*12); d=d.reshape(-1,J,3,4)
    if f.startswith('out'): print(list(B.keys()), {k:v for k,v in B['clips'][0].items()})
    for c in B['clips']:
        if len(sys.argv)<2 and c['name'] not in ('awe','panic','brace','swept','swept2'): continue
        x=d[c['start']:c['start']+c['frames'],...,:3]; r=np.swapaxes(x[:-1],2,3)@x[1:]; a=np.degrees(np.arccos(np.clip((np.trace(r,axis1=2,axis2=3)-1)/2,-1,1)))
        e=np.abs(d[c['start']]-d[c['start']+c['frames']-1]).max()
        print(f.split('/')[-1],c['name'],c['frames'],'loop gap %.3f'%e,[(int(j),int(a[:,j].argmax()),int(a[:,j].max())) for j in np.argsort(-a.max(0))[:4] if a[:,j].max()>38])
