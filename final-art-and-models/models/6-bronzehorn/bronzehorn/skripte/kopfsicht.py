import sys; from sicht import *; import kopf as H
L=[]
for n in sys.argv[3:]:
    out,m=H.kopf(n,(0,0,0),3.0); out.append(H.brauen(m)); s,c=scene(out); L.append(shot(s,c,(1,.0,0),(0,0,-10),85,85,8)); L.append(shot(s,c,(.75,.66,.05),(-10,0,-10),85,85,8))
im=Image.new('RGB',(680*len(L),1360),(110,)*3)
for i,a in enumerate(L): im.paste(a,(680*i,0),a); 
for i,n in enumerate(sys.argv[3:]): im.paste(Image.open(n+'_ref.png').resize((680,680)),(1360*i,680))
im.save(sys.argv[2])
