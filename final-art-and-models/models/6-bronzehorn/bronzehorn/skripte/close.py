"""python close.py out.png dx,dy,dz cx,cy,cz(px) width parts.."""
import sys; from flat import *
f=lambda t:[float(x) for x in t.split(',')]
P=orc.load(sys.argv[5:] or [k for k in orc.GROUPS if k not in('axe','shield')]); s,c=scene(P); d=sys.argv[2].split('/'); w=float(sys.argv[4]); L=[shot(s,c,f(q),f(sys.argv[3]),w,w,900/w) for q in d]
im=Image.new('RGB',(900*len(L),900),(118,)*3); [im.paste(a,(900*i,0),a) for i,a in enumerate(L)]; im.save(sys.argv[1])
