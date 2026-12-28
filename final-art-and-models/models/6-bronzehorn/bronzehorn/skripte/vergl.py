"""python3 vergl.py sheet.png x1 file.glb out.jpg H cz front_clip : sheet above, figure below, same views"""
import sys,os,subprocess,cv2,numpy as np
S,x1,f,o,H,cz=sys.argv[1:7]; clip=sys.argv[7] if len(sys.argv)>7 else 'idle:0'; h=1240
e=dict(os.environ,SPP='12',WI=os.environ.get('WI','.72'),TEAM=os.environ.get('TEAM','.17,.009,.009'))
A,B=('90','0') if os.environ.get('REIT') else ('0','90'); TMP=f'/tmp/vg{os.getpid()}.png'
subprocess.run(['python3','zeig.py',f,TMP,str(h),H,f'{clip}:{A}:4:0:{cz}/{clip}:{B}:4:0:{cz}',f'{clip}:180:4:0:{cz}/{clip}:12:42:0:{cz}'],env=e,check=True)
a=cv2.imread(TMP); t_=a.shape[1]//2; T=[a[:h,:t_],a[:h,t_:],a[h:,:t_],a[h:,t_:]]; bb=[np.nonzero((np.abs(q.astype(int)-118).max(2)>1).any(0))[0] for q in T]; r=np.hstack([q[:,max(b[0]-34,0):b[-1]+34] for q,b in zip(T,bb)]); yy=np.nonzero((np.abs(r.astype(int)-118).max(2)>1).any(1))[0]; r=r[max(yy[0]-60,0):yy[-1]+40]; m=np.abs(r.astype(int)-118).max(2)>1; r=np.where(m[...,None],np.clip(r*1.28,0,255),(112,112,112)).astype(np.uint8); s=cv2.imread('/mnt/project-files/footmen/bilder/v4/ember/paulo-entwuerfe/'+S)[:,:int(x1)]; s=cv2.resize(s,(r.shape[1],int(s.shape[0]*r.shape[1]/s.shape[1])),interpolation=cv2.INTER_CUBIC)
for im,t in((s,'Painting'),(r,'3D model')): cv2.rectangle(im,(0,0),(210,48),(26,24,24),-1); cv2.putText(im,t,(14,34),cv2.FONT_HERSHEY_SIMPLEX,1.,(215,235,240),2,cv2.LINE_AA)
cv2.imwrite(o,np.vstack([s,r]),[1,90])
