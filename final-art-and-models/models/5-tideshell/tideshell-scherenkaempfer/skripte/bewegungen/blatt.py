"""pose of the painted sheet (front view) for comparisons -> out/blatt.json + .bin"""
from clips import *; from clips import _dom
p=st(.24,((.03,.42,32),(-.03,-.42,-32)),10,0,dict(h=(.14,-.40,-.30),d=(.42,-.90,-.10),e=(0,.0,1),op=6),dict(h=(.12,.34,-.42),d=(.40,.50,-.76),e=(.3,.75,.6),op=4))
p2=st(.24,((.03,.42,32),(-.03,-.42,-32)),10,0,dict(h=(.32,-.26,-.28),d=(.98,-.18,-.06),e=(0,.0,1),op=6),dict(h=(.16,.32,-.42),d=(.70,.30,-.60),e=(.3,.3,.9),op=4))
G2K=np.array([[0,1,0],[0,0,1],[1,0,0.]]); D=[];c=[]
for i,(n,q) in enumerate((('vorn',p),('seite',p2))): M=solve(hold(q,9),False,0,0.)[4:7]; R=G2K@M[...,:3]@G2K.T; T=M[...,3]@G2K.T; T=ground(n,R,T,False); D.append(np.concatenate([R,T[...,None]],-1).astype('<f4')); c.append(dict(name=n,start=i*3,frames=3,loop=False))
np.concatenate(D).tofile('out/blatt.bin'); json.dump(dict(fps=30,joints=len(NAMES),names=NAMES,clips=c),open('out/blatt.json','w'))
