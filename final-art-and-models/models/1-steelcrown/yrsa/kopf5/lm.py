"""landmarks in sheet pixels on both rows of a kopfvergleich picture: lm.py kv.jpg out.npz"""
import mediapipe as mp, numpy as np, cv2, sys
from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='/home/claude/y/k5/fl.task'),output_face_blendshapes=True,min_face_detection_confidence=.2,num_faces=1))
im=cv2.imread(sys.argv[1]); out={}
for n,(y,x) in dict(sheet=(0,0),ours=(760,0)).items():
    c=np.ascontiguousarray(im[y:y+750,x:x+650]); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(c,cv2.COLOR_BGR2RGB)))
    print(n,len(r.face_landmarks)); L=np.array([(l.x*650/5,l.y*750/5,l.z*650/5) for l in r.face_landmarks[0]]); out[n]=L
    print({c.category_name:round(c.score,2) for c in r.face_blendshapes[0] if c.score>.15})
    for p in L: cv2.circle(im,(int(x+p[0]*5),int(y+p[1]*5)),2,(0,255,0),-1)
np.savez(sys.argv[2],**out); cv2.imwrite(sys.argv[2][:-4]+'.jpg',im[:,:650]); a,b=out['sheet'],out['ours']
N=dict(chin=152,brow_mid=9,noseTip=4,noseBase=2,lipTop=0,lipIn=13,lipBot=17,mouthL=61,mouthR=291,eLo=33,eLi=133,eRi=362,eRo=263,lidUpL=159,lidLoL=145,lidUpR=386,lidLoR=374,top=10,jaw172=172,jaw397=397,jaw136=136,jaw365=365,jaw150=150,jaw379=379,cheek234=234,cheek454=454,browL=105,browR=334,alaL=129,alaR=358)
for k,i in N.items(): print(k,a[i,:2].round(1),b[i,:2].round(1),(a-b)[i,:2].round(1))
