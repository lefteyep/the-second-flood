import sys,bers; from flat import *
# close views: python bnah.py out.png name ; needs bers cache
P=bers.load() if len(sys.argv)<3 else __import__('pickle').load(open(sys.argv[2],'rb')); s,c=scene(P); L=[]
for y,el,cen,w in((0,0,(280,0,470),270),(75,5,(270,0,470),270),(180,20,(-80,0,440),330),(35,40,(0,0,380),620)): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),cen,w,w,740/w))
im=Image.new('RGB',(1480,1480),(118,)*3); [im.paste(q,(740*(i%2),740*(i//2)),q) for i,q in enumerate(L)]; im.save(sys.argv[1])
