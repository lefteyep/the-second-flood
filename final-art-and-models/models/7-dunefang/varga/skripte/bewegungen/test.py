import json,sys,numpy as np
F='/mnt/project-files/footmen/modelle/bewegungen/duenenfang-aufrecht/fertig/'
for a,b in(('hyk','hyaene-krieger'),('rufer','salzrufer')):
    o=json.load(open(F+b+'.json'));n=json.load(open(f'out/{a}.json')); D=np.fromfile(F+b+'.bin','<f4').reshape(-1,o['joints'],3,4);E=np.fromfile(f'out/{a}.bin','<f4').reshape(-1,n['joints'],3,4)
    for c in n['clips']:
        q=next(x for x in o['clips'] if x['name']==c['name']); d=np.abs(D[q['start']:q['start']+q['frames']]-E[c['start']:c['start']+c['frames']]).max((0,2,3)); print(a,c['name'],q['frames']==c['frames'],[(o['names'][i],round(float(d[i]),3)) for i in np.argsort(-d)[:4]])
