"""python sp.py tam q pose views : posed check"""
import sys,os,importlib,srig,tv
k,q,po,vs=sys.argv[1:5]; F=importlib.import_module(k); P=srig.posed(F.make(float(q)),k,po); tv.V['p']=(0,2,-3,134.5,120,120); tv.setup(P,'clay' in sys.argv); vs=vs.split(',')
for v in vs: tv.shot(v,float(os.environ.get('S','5')))
tv.sheet(vs,f'/root/w/o_{po}.png')
