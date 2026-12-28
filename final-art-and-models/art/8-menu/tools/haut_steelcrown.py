import cv2,numpy as np
b=cv2.imread('/tmp/s2/volk-steelcrown.png');x0,y0=1120,340;c=b[y0:y0+520,x0:x0+520]
c=c.copy();g=cv2.GaussianBlur(c.astype(np.float32),(0,0),4.5);f=g+(c-g)*.25
m=np.zeros((520,520),np.uint8);k=1.0
cv2.fillPoly(m,[np.array([(75,78),(150,60),(215,80),(232,140),(190,142),(150,150),(115,142),(62,150)])],255)      # Stirn
cv2.fillPoly(m,[np.array([(150,195),(215,190),(240,215),(225,280),(170,270),(150,235)])],255)              # Wange rechts
cv2.fillPoly(m,[np.array([(38,200),(85,200),(90,250),(70,285),(45,250)])],255)                             # Wange links
s=np.zeros((520,520),np.uint8);cv2.polylines(s,[np.array([(140,65),(152,95),(172,138)])],False,255,9)       # Narbe bleibt
w=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)/255*(1-cv2.GaussianBlur(s,(0,0),3)/255.);w=w[...,None]*.85
r=np.random.default_rng(1).normal(0,1.6,(520,520,1));o=np.clip(c*(1-w)+(f+r)*w,0,255).astype(np.uint8)
b[y0:y0+520,x0:x0+520]=o;cv2.imwrite('/tmp/s2/volk-steelcrown-h.png',b)
cv2.imwrite('/tmp/h/haut.jpg',cv2.resize(np.hstack([c[:340,:340],o[:340,:340]]),None,fx=2,fy=2))
