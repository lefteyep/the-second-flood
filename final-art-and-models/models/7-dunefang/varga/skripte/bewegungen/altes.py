"""altes.py FIG old_bank : clips that do not stand (deaths, flood, brace, awe) stay exactly as they were"""
import json,sys,numpy as np
k,b=sys.argv[1:3]; F='/mnt/project-files/footmen/modelle/bewegungen/duenenfang-aufrecht/fertig/'
o=json.load(open(F+b+'.json'));n=json.load(open(f'out/{k}_u.json')); D=np.fromfile(F+b+'.bin','<f4').reshape(-1,o['joints'],3,4);E=np.fromfile(f'out/{k}_u.bin','<f4').reshape(-1,n['joints'],3,4); O={c['name']:c for c in o['clips']}; h=o['names'].index('hips'); l=[]
assert o['names']==n['names']
for c in n['clips']:
    q=O[c['name']]; a,e=slice(q['start'],q['start']+q['frames']),slice(c['start'],c['start']+c['frames'])
    if c['name'].startswith(('death','swept','brace','awe')): E[e]=D[a]; continue
    H=np.array(json.load(open(f'fig_{k}.json'))['heads'][h],float)[[1,2,0]]; w=lambda M:np.einsum('nij,j->ni',M[:,h,:,:3],H)+M[:,h,:,3]; d=np.abs(w(E[e])-w(D[a])).max(); d>.10 and l.append((c['name'],round(float(d),2)))
E.astype('<f4').tofile(f'out/{k}_u.bin'); print(k,'pelvis elsewhere by more than 10 cm:',l)
