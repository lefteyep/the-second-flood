import json,numpy as np
F='/mnt/project-files/footmen/modelle/bewegungen/duenenfang-aufrecht/fertig/'
for a,b in(('hyk','hyaene-krieger'),('rufer','salzrufer'),('kling','klingenwolf'),('stoss','stosszahnwerfer'),('salz','salzhyaene')):
    o=json.load(open(F+b+'.json'));n=json.load(open(f'out/{a}.json')); D=np.fromfile(F+b+'.bin','<f4').reshape(-1,o['joints'],3,4);E=np.fromfile(f'out/{a}.bin','<f4').reshape(-1,n['joints'],3,4); l=[]
    for c in n['clips']:
        q=next((x for x in o['clips'] if x['name']==c['name']),None)
        if q is None or q['frames']!=c['frames']: l.append((c['name'],'other')); continue
        keep=[i for i,x in enumerate(o['names']) if x in('hips','footL','footR','shinL','shinR')]; d=np.abs(D[q['start']:q['start']+q['frames']]-E[c['start']:c['start']+c['frames']])[:,keep].max(); 
        if c['name'] in('death','death2','run','brace','swept') or d>.3: l.append((c['name'],round(float(d),3)))
        for k in('hit','speed','land','release','draw','take'): 
            if abs(q.get(k,0)-c.get(k,0))>1e-3: l.append((c['name'],k,q.get(k),c.get(k)))
    print(a,len(o['clips']),len(n['clips']),l)
