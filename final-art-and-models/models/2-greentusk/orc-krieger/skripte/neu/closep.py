import sys,pickle; from flat import *
P=pickle.load(open('/root/w/painted.pkl','rb')); 
for p in P:
    if p.team is not None and np.ndim(p.team): p.col=p.col*(1-p.team[:,None]*(1-np.array([.75,.12,.10])*1.0))
f=lambda t:[float(x) for x in t.split(',')]
if sys.argv[5:]==['kopf']: P=[p for p in P if str(p.bone)in('head','jaw','neck','chest')]
s,c=scene(P); d=sys.argv[2].split('/'); w=float(sys.argv[4]); L=[shot(s,c,f(q),f(sys.argv[3]),w,w,900/w) for q in d]
im=Image.new('RGB',(900*len(L),900),(118,)*3); [im.paste(a,(900*i,0),a) for i,a in enumerate(L)]; im.save(sys.argv[1])
