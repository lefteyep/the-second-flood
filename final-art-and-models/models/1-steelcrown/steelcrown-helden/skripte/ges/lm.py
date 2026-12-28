import mediapipe as mp, numpy as np, cv2, sys, os
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
h=os.path.expanduser('~')
b='/mnt/project-files/footmen/bilder/v2/'
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=h+'/dl/fl.task'),output_face_blendshapes=True,min_face_detection_confidence=.2,num_faces=1))
for n,f,box,s in [('yrsa','menschen-portraet.jpg',(1360,30,1860,530),3),('orc','vorschau/orcs-portraet.jpg',(300,5,430,155),10)]:
    im=cv2.imread(b+f)[box[1]:box[3],box[0]:box[2]]; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.imwrite(n+'_ref.png',im)
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
    print(n,im.shape,len(r.face_landmarks))
    if r.face_landmarks:
        L=np.array([(l.x*im.shape[1],l.y*im.shape[0],l.z*im.shape[1]) for l in r.face_landmarks[0]]); np.save(n+'_lm.npy',L)
        print({c.category_name:round(c.score,2) for c in r.face_blendshapes[0] if c.score>.12})
        d=im.copy()
        for p in L: cv2.circle(d,(int(p[0]),int(p[1])),3,(0,255,0),-1)
        cv2.imwrite(n+'_lmv.png',d)
