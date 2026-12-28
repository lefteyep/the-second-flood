import mediapipe as mp, numpy as np, cv2, os, sys
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=os.path.expanduser('~/dl/fl.task')),min_face_detection_confidence=.1,output_face_blendshapes=True))
def find(im):
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); return np.array([(l.x*im.shape[1],l.y*im.shape[0],l.z*im.shape[1]) for l in r.face_landmarks[0]]) if r.face_landmarks else None
if __name__=='__main__':
    p=cv2.imread('/root/w/heldin-portraet-final-b.png')
    a=cv2.resize(p[180:680,176:676],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); cv2.imwrite('iva_ref.png',a); L=find(a); print('front',L is not None); np.save('iva_lm.npy',L); d=a.copy(); [cv2.circle(d,(int(q[0]),int(q[1])),3,(0,255,0),-1) for q in L]
    s=cv2.resize(p[180:680,920:1420],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); cv2.imwrite('iva_side.png',s); S=find(s); print('side',S is not None); e=s.copy()
    if S is not None: [cv2.circle(e,(int(q[0]),int(q[1])),3,(0,255,0),-1) for q in S]
    cv2.imwrite('v.png',np.hstack([d,e])[::2,::2]); os._exit(0)
