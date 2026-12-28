import cv2,os,numpy as np,mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='/root/dl/fl.task'),min_face_detection_confidence=.1,num_faces=1))
b=(170,222,280,332); im=cv2.imread('/root/ref/blatt.png')[b[1]:b[3],b[0]:b[2]]; im=cv2.resize(im,(1000,1000),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite('batur_ref.png',im)
r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); print(len(r.face_landmarks))
L=np.array([(l.x*1000,l.y*1000,l.z*1000) for l in r.face_landmarks[0]]); np.save('batur_lm.npy',L); np.save('batur_box.npy',b)
for q in L: cv2.circle(im,(int(q[0]),int(q[1])),3,(0,255,0),-1)
cv2.imwrite('batur_lmv.png',im); os._exit(0)
