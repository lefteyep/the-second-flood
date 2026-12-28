import cv2,numpy as np
from bilder import schrift
s=cv2.imread('/root/g/b/orc-kaserne.png')
f=cv2.imread('out/f3.png'); w=f.shape[1]//4; v=[cv2.imread('out/f1.png'),cv2.imread('out/f2.png')]+[f[:,i*w:(i+1)*w] for i in range(4)]
W=1950; s=cv2.resize(s,(W,round(s.shape[0]*W/s.shape[1])),interpolation=3); k=[cv2.resize(x,(650,722),interpolation=3) for x in v]; bar=np.full((56,W,3),60,np.uint8)
g=np.vstack([bar,s,bar,np.hstack(k[:3]),np.hstack(k[3:])]); h=56+s.shape[0]
cv2.imwrite('out/vergleich.jpg',schrift(g,[(20,12,'SHEET (painting)'),(20,h+12,'3D MODEL (tower taller and leaning, more iron at the back, holes spread out on purpose)'),(20,h+70,'Stage 1'),(670,h+70,'Stage 2'),(1320,h+70,'Stage 3'),(20,h+792,'Stage 3, front'),(670,h+792,'Side'),(1320,h+792,'Back')]),[1,91]); cv2.imwrite('/tmp/v.jpg',g[h+56:])
