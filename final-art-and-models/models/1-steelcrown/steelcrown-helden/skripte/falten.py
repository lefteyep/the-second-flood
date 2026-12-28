"""python3 falten.py tam|orv : last texture step before bau.sh. Small faces deep in folds (and a few on the crown) got the darkest possible shadow in the bake (31 of 255) and a dark colour with it;
once a knee spreads the folds they show as dark spots. Their shadow and colour are raised to those of a normal fold. Starts from T_*_O.png.fal / T_*_C.png.fal."""
import sys,os,shutil,numpy as np,cv2; from PIL import Image
k=sys.argv[1]; T=f'/root/w/ex_{k}/T_'+('HE_WarPriest' if k=='tam' else 'HE_StormMage'); neu='neu' in sys.argv
for t in'OC':
    f=f'{T}_{t}.png'
    if neu or not os.path.exists(f+'.fal'): shutil.copy(f,f+'.fal')
O=np.array(Image.open(T+'_O.png.fal')); C=np.array(Image.open(T+'_C.png.fal').convert('RGBA')); m=(O[...,0]<=36)&(O[...,2]<90); m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0; print('texels',m.mean().round(4),'mode',O.shape)
O[...,0]=np.where(m,np.maximum(O[...,0],165),O[...,0]); c=C[m][:,:3].astype(float); L=c@[.3,.59,.11]; g=np.clip(1.5-.5*np.clip((L-60)/60,0,1),1,1.5)*(L>38)+(L<=38); C[m,:3]=np.clip(c*g[:,None],0,255); Image.fromarray(O).save(T+'_O.png',compress_level=1); Image.fromarray(C).save(T+'_C.png',compress_level=1)
