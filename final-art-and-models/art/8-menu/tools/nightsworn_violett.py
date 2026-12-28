# Rote Tücher der Nightsworn-Kaserne violett färben: Ladebild (doppelte Größe, /tmp/s2) und Ladensymbol (Bogen 14, unten rechts). nightsworn_violett.py <Zielordner art>
import cv2,numpy as np,sys,os
H=os.path.dirname(os.path.abspath(__file__))+'/../ergebnis/'
def violett(b,box,s=1):
    x0,y0,x1,y1=box;t=b[y0:y1,x0:x1];l=cv2.cvtColor(t.astype(np.float32)/255,cv2.COLOR_BGR2LAB);L,A,B=cv2.split(l)
    c=np.hypot(A,B);w=np.degrees(np.arctan2(B,A)) # Rot 5 bis 42 Grad, Kerzenlicht liegt darüber
    m=np.clip((c-4)/6,0,1)*np.clip((w+12)/10,0,1)*np.clip((46-w)/10,0,1)*np.clip((58-L)/12,0,1)
    k=np.ones((3,3),np.uint8);h=(m>.35).astype(np.uint8);h=cv2.morphologyEx(h,cv2.MORPH_OPEN,k,iterations=s);h=cv2.morphologyEx(h,cv2.MORPH_CLOSE,k,iterations=3*s)
    n,lab,st,_=cv2.connectedComponentsWithStats(h);g=np.isin(lab,[i for i in range(1,n) if st[i,4]>60*s*s]).astype(np.uint8)
    m=np.maximum(m*cv2.dilate(g,k,iterations=5*s),0);m=cv2.GaussianBlur(m,(0,0),.8*s)
    r=np.radians(-42);c2=c*1.0;l2=np.dstack([L*1.04+1,A*(1-m)+c2*np.cos(r)*m,B*(1-m)+c2*np.sin(r)*m]);l2[...,0]=L*(1-m)+l2[...,0]*m
    b[y0:y1,x0:x1]=np.clip(cv2.cvtColor(l2.astype(np.float32),cv2.COLOR_LAB2BGR)*255,0,255);return m
if __name__=='__main__':
    b=cv2.imread('/tmp/s2/laden-Undead.png');h,w=b.shape[:2];violett(b,(int(w*.47),int(h*.14),int(w*.87),int(h*.53)),2)
    z=w*9//16;y=int((h-z)*.35);cv2.imwrite(sys.argv[1]+'/laden_Undead.webp',cv2.resize(b[y:y+z],(2560,1440),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
    a=cv2.imread(H+'14-abilities-nightsworn-tideshell-halls.png');violett(a,(1024,512,1536,1024),1);cv2.imwrite(H+'14-abilities-nightsworn-tideshell-halls-violett.png',a)
    cv2.imwrite(H+'20-loading-nightsworn-violett.png',cv2.resize(b,(w//2,h//2),interpolation=cv2.INTER_AREA))
    # Symbol danach mit gemalt.py schneiden
