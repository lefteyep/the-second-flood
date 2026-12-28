import sys,time,numpy as np; import bpy, rend, yrsa
o=sys.argv[1]; P=yrsa.make(.4,['cuirass','shoulder','arm','legs','fauld'] if 'full' in sys.argv else ['x'],hands='sheet'); yrsa.cloak(); P=list(yrsa.parts); bpy.ops.wm.read_factory_settings(use_empty=True)
for p in P:
    if p.name in('cloak','cloakroll'): p.col=p.col*0+np.array([.030,.040,.070]); p.team=p.team*0
rend.build(P); rend.studio()
for v in sys.argv[2].split(','): rend.shot(f'/home/claude/y/{o}_{v}.jpg',float(v),.94,1.9,3 if not v.endswith('.5') else 50,(760,900))
