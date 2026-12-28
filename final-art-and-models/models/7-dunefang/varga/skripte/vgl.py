import cv2,numpy as np,sys
n=sys.argv[1]; R=lambda k,t:cv2.imread(f'/root/v/v5/{k}-{t}.jpg')
a,b=R('r','3.2'),R(n,'3.2'); cv2.imwrite('/tmp/v.jpg',np.hstack([x[370:900,480:1240] for x in(a,b)]),[1,93])
z=lambda x,s:cv2.resize(x[s],(760,570),interpolation=cv2.INTER_CUBIC); s1=np.s_[540:750,660:940]; s2=np.s_[540:750,960:1240]
cv2.imwrite('/tmp/w.jpg',np.vstack([np.hstack([z(b,s1),z(b,s2)]),np.hstack([z(a,s1),z(a,s2)])]),[1,93])
