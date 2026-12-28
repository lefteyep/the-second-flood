"""Legt die Malspuren des Schlachtbilds auf die Bausatz-Texturen und nimmt die wolkigen Flecken heraus. Quelle: raus/tex_v4"""
import cv2,numpy as np,sys
import platten; Q='/root/w/raus/tex_v4/'; W='/root/w/site/a/'
def lauf(n,pl,meter,ppm,kraft,flach,grau,ton=(1,1,1),q=86,dreh=0):
    c=cv2.imread(Q+n+'.webp')[...,::-1].astype(np.float32)/255; H,B=c.shape[:2]; leer=c.max(-1)<.02
    s=min(ppm,2048/meter); Z=platten.spur(pl,meter,s,.5,.10); y,x=np.mgrid[0:H,0:B].astype(np.float32); z=platten.leg(Z,x/ppm,y/ppm,s,np.pi/2 if dreh else 0.)
    m=(~leer).astype(np.float32); g=c@np.array([.3,.6,.1],np.float32); moos=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2]))*14,0,1); sg=ppm*.10; w=cv2.GaussianBlur(m,(0,0),sg)+1e-4; t1=cv2.GaussianBlur(g*m,(0,0),sg)/w; w2=cv2.GaussianBlur(m,(0,0),sg*5)+1e-4; t2=cv2.GaussianBlur(g*m,(0,0),sg*5)/w2
    f=np.clip(t2/(t1+1e-3),.6,1.7)**(flach*(1-moos*.7)); c=c*f[...,None]; l=(c@np.array([.3,.6,.1],np.float32))[...,None]; c=c+(l-c)*grau*(1-moos[...,None]*.5); c=c*np.array(ton,np.float32)*np.exp(z*kraft*(1-moos*.4)[...,None]); c[leer]=0
    cv2.imwrite(W+n+'.webp',(np.clip(c,0,1)*255).astype(np.uint8)[...,::-1],[64,q])
lauf('stein_c','pflasterstein',2.6,240,.95,.8,.30,(1.02,.99,.96)); lauf('fels_c','fels',9.,130,1.5,.75,.3,(1.,.99,.99)); lauf('metall_c','stahl',2.2,300,1.,.0,.0); lauf('bronze_c','stahl',2.2,300,1.2,.3,0,dreh=1)
lauf('platte_c','schlacke-eisen',3.2,330,.95,.9,.25); lauf('strebe_c','schlacke-eisen',2.4,330,1.4,.8,.25,dreh=1); lauf('loch_c','schlacke-eisen',2.4,330,1.2,.6,.2); lauf('balken_c','holz',2.2,400,1.4,.4,0); lauf('schiefer_c','fels',2.4,420,1.0,.8,0,(.74,.76,.82))
