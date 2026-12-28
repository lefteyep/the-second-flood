"""joins f,s,b renders of cmp.py into one comparison sheet"""
import cv2,numpy as np,sys
f,s,b=[cv2.imread(f'/tmp/o/{k}.jpg') for k in 'fsb']; h=900
r=lambda i,h: cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA)
halves=lambda i:(i[:-4,:i.shape[1]//2],i[:-4,i.shape[1]//2:]); f1,f2=halves(f); b1,b2=halves(b); n=(s.shape[0]-4)//2; s1,s2=s[:n],s[n:2*n]; row=lambda L:np.hstack([r(x,h) for x in L]); c=int(s1.shape[1]*.93)
A=row([f1,s1[:,:c],b1]); B=row([f2,s2[:,:c],b2]); w=max(A.shape[1],B.shape[1]); A,B=[cv2.copyMakeBorder(x,0,8,0,w-x.shape[1],cv2.BORDER_CONSTANT,value=(60,60,60)) for x in(A,B)]
for t,x in(('Painting',A),('3D model',B)): cv2.putText(x,t,(24,48),cv2.FONT_HERSHEY_DUPLEX,1.3,(240,240,240),2,cv2.LINE_AA)
cv2.imwrite(sys.argv[1],np.vstack([A,B]),[1,90])
