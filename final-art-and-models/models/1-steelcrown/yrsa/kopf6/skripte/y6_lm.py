import mediapipe as mp, numpy as np, cv2, os, sys
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
f=sys.argv[1]; det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=os.path.expanduser('~/dl/fl.task')),min_face_detection_confidence=.2,num_faces=1))
a=cv2.imread(f); O=[]
for n,(x0,y0,s) in dict(y6=(87,185,440),y6_s=(545,185,440)).items():
    im=cv2.resize(a[y0:y0+s,x0:x0+s],(1500,1500),interpolation=cv2.INTER_CUBIC); cv2.imwrite(n+'_ref.png',im); d=im.copy()
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); print(n,len(r.face_landmarks))
    if n=='y6': L=np.array([(l.x*1500,l.y*1500,l.z*1500) for l in r.face_landmarks[0]]); np.save(n+'_lm.npy',L); [cv2.circle(d,(int(p[0]),int(p[1])),4,(0,255,0),-1) for p in L]
    else:
        for i in range(0,1500,100): cv2.putText(d,str(i),(i,20),0,.7,(0,255,255),2); cv2.line(d,(i,24),(i,40),(0,255,255),2); cv2.putText(d,str(i),(0,i),0,.7,(0,255,255),2)
        from fit3v import contour; C=contour('y6_s_ref.png',110,1390,(440,570),25); [cv2.circle(d,(int(x),int(y)),5,(0,255,0),-1) for x,y in C]
        PT={263:(464,586),291:(365,1139),4:(74,893),0:(194,1074),17:(215,1183),152:(375,1432),358:(280,920)}; [cv2.circle(d,p,8,(0,0,255),-1) for p in PT.values()]
    O.append(d)
cv2.imwrite('o.jpg',np.hstack(O)[::2,::2]); os._exit(0)
