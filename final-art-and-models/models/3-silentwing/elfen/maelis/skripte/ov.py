import numpy as np, sys
from PIL import Image,ImageDraw
dz,ang,sc,dx=map(float,sys.argv[1:5])
z=np.load('kopf.npz'); to=lambda v:np.stack([-v[:,1],v[:,0],v[:,2]],1)
P=to(z['haut']); E=to(z['augen']); K=.002735
im=Image.open('silentwing-a-2-koenigin.png').convert('RGB').crop((150,0,700,260)).resize((2200,1040)); d=ImageDraw.Draw(im)
c=np.array([0.,0,1.64]); a=np.radians(ang)
def rot(P): q=(P-c)*sc; return np.stack([q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)],1)+c
for X,co in ((rot(P[P[:,2]>1.6])[::9],(255,60,60)),(rot(E)[::20],(80,80,255))):
    for q in X:
        y=768-(q[2]+dz)/K
        for x in (252+q[1]/K, 590-(q[0]+dx)/K): d.point(((x-150)*4,y*4),co)
im.save('/tmp/ov.png')
