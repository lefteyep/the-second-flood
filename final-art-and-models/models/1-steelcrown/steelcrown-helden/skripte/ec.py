import sys,importlib,tv
k=sys.argv[1]; F=importlib.import_module(k); P=F.make(.5,['head']); tv.setup(P); tv.V['e']=(0,0,0,183,18,9); tv.V['e2']=(35,0,0,183,18,9); tv.shot('e',55.); tv.shot('e2',55.); tv.sheet(['e','e2'],f'/root/w/e_{k}.png',H=495)
