import cv2,sys,numpy as np
def m(f,x,y,w,h,s=1.):
    g=cv2.cvtColor(cv2.imread(f),6)[y:y+h,x:x+w].astype(np.float32); g=cv2.resize(g,None,fx=s,fy=s,interpolation=3) if s!=1 else g; l=cv2.GaussianBlur(g,(0,0),4,borderType=2); return round(float(((g-l)/l)[4:-4,4:-4].std()*100),1),round(float(g.mean()/255),3)
A='/mnt/project-files/footmen/bilder/v3/schlacht-sonnenuhr.png'
print('Artwork',m(A,860,75,55,95),m(A,372,745,80,54),m(A,1172,666,72,40))
for f in('/root/w/raus/vorher_kampf.jpg','/root/w/b_kampf.jpg'): print(f,m(f,1180,640,140,90),m(f,1000,780,140,90),m(f,1320,330,130,90))
