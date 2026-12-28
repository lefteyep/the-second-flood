import mediapipe as mp,numpy as np,cv2,sys
from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='/home/claude/y/k5/fl.task'),min_face_detection_confidence=.2,num_faces=1))
c=cv2.imread(sys.argv[1]); c=c[:,:650] if len(sys.argv)<3 else c; r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB)))); np.save(sys.argv[1]+'.npy',np.array([(l.x*130,l.y*150,l.z*130) for l in r.face_landmarks[0]]))
