import sys,pickle; from flat import *; import werfer as W
P=W.load([k for k in W.GROUPS if k!='axe']); f=lambda t:[float(x) for x in t.split(',')]; s,c=scene(P); L=[]
for q in sys.argv[2:]: d,cen,w=q.split('/'); w=float(w); L.append(shot(s,c,f(d),f(cen),w,w,800/w))
im=Image.new('RGB',(800*len(L),800),(118,)*3); [im.paste(a,(800*i,0),a) for i,a in enumerate(L)]; im.save(sys.argv[1])
