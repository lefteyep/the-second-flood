import cv2,os,numpy as np,mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='/root/dl/fl.task'),min_face_detection_confidence=.1,num_faces=1))
B=dict(chief=('haeuptling-2',(177,70,277,170)),axt=('axttraeger',(180,75,280,175)),bogen=('bogenschuetze',(145,105,255,215)),alte=('bernsteinruferin',(185,55,285,155)),heldin=('heldin',(182,60,282,160)))
for n,(f,b) in B.items():
    im=cv2.imread(f+'.png')[b[1]:b[3],b[0]:b[2]]; im=cv2.resize(im,(1000,1000),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(n+'_ref.png',im); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); print(n,len(r.face_landmarks))
    if r.face_landmarks:
        L=np.array([(l.x*1000,l.y*1000,l.z*1000) for l in r.face_landmarks[0]]); np.save(n+'_lm.npy',L); np.save(n+'_box.npy',b)
os._exit(0)
