"""python3 zeig.py file.glb out.png px H "row1" "row2" ... : rows side by side processes, stacked"""
import sys,subprocess,os,numpy as np,cv2
f,o,px,H=sys.argv[1:5]; rows=sys.argv[5:]; e=dict(os.environ,H=H,SPP=os.environ.get('SPP','8'),OMP_NUM_THREADS='2')
for i in range(len(rows)):
    if os.path.exists(f'/tmp/z{os.getpid()}_{i}.png'): os.remove(f'/tmp/z{os.getpid()}_{i}.png')
P=[subprocess.Popen(['python3','glbsicht.py',f,f'/tmp/z{os.getpid()}_{i}.png',r,px],env=e,stdout=subprocess.DEVNULL,stderr=open(f'/tmp/z{os.getpid()}_{i}.err','w')) for i,r in enumerate(rows)]
for p in P: p.wait()
I=[cv2.imread(f'/tmp/z{os.getpid()}_{i}.png') for i in range(len(rows))]
for i,a in enumerate(I):
    if a is None: print(open(f'/tmp/z{os.getpid()}_{i}.err').read()[-600:]); sys.exit(1)
w=max(a.shape[1] for a in I); cv2.imwrite(o,np.vstack([cv2.copyMakeBorder(a,0,0,0,w-a.shape[1],cv2.BORDER_CONSTANT) for a in I]))
