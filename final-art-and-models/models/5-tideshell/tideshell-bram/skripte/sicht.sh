# sicht.sh <npz-Name> <Fig> <blatt> cf cs cb boden m [weglassen-Regex]
cd ~/w/s; python - "$@" <<'P'
import sys,numpy as np,json,re
n,fig=sys.argv[1:3]; Z=dict(np.load(f'aus/{fig}_{n}.npz')); w=sys.argv[9] if len(sys.argv)>9 else ''
if w:
    k=np.zeros(len(Z['P']),bool)
    for t,L in json.loads(str(Z['teile'])).items():
        if re.match(w,t):
            for a,b in L: k[a:b]=1
    Z['F']=Z['F'][~k[Z['F']].any(1)]
np.savez('/tmp/z.npz',**Z)
P
FREI=1 python schau.py /tmp/v.png /tmp/z.npz ~/w/s/aus/T_$2 'a@0,a@-90,a@180' 0 1.0 1.5 2.12 ${PX:-420} 2>&1 | grep -i error
python - "$@" <<'P'
import sys,cv2,numpy as np
bl=sys.argv[3]; cf,cs,cb,bo,m=map(float,sys.argv[4:9]); a=cv2.imread('/tmp/v.png',-1).astype('f4'); H,W=a.shape[:2]; px=H/2.12; al=a[...,3:]/255; md=a[...,:3]*al+110*(1-al); s=m*px; b=cv2.resize(cv2.imread(bl)[...,:3],None,fx=s,fy=s,interpolation=3); y0=int(bo*s-(px+H/2)); M=np.full_like(md,110); z=W//3
for i,c in enumerate((cf,cs,cb)):
    l=int(c*s-z/2); lo=max(l,0); q=b[max(0,y0):y0+H,lo:l+z]; M[max(0,-y0):max(0,-y0)+len(q),z*i+lo-l:z*i+lo-l+q.shape[1]]=q
cv2.imwrite('/tmp/v.jpg',np.vstack([M,md]))
P
