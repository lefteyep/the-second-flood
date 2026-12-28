# sicht2.sh Fig stufe cf cs cb boden m Ziel [z-Mitte Hoehe Breite px] : Blatt oben, Modell unten, gleiche Groesse
cd ~/w/s; FIG=$1; ST=$2; ZM=${9:-1.30}; HH=${10:-2.66}; BR=${11:-1.25}; PX=${12:-300}
FREI=1 python3 schau.py /tmp/$8.png aus/${FIG}_$ST.npz ~/w/s/aus/T_$FIG 'a@0,a@-90,a@180' 0 $ZM $BR $HH $PX 2>&1 | grep -i error
python3 - "$1" "$3" "$4" "$5" "$6" "$7" "$8" $ZM $HH <<'P'
import sys,cv2,numpy as np
fig=sys.argv[1]; cf,cs,cb,bo,m=map(float,sys.argv[2:7]); z=sys.argv[7]; zm,hh=map(float,sys.argv[8:10]); a=cv2.imread(f'/tmp/{z}.png',-1).astype('f4'); H,Wd=a.shape[:2]; px=H/hh; al=a[...,3:]/255; md=(a[...,:3]*al+110*(1-al)).astype('u1'); s=m*px; b=cv2.resize(cv2.imread(f'/root/w/b/tideshell-{fig.lower()}-modellblatt-b.png')[...,:3],None,fx=s,fy=s,interpolation=3); M=np.full_like(md,110); w=Wd//3; y0=int(bo*s-(zm*px+H/2))
for i,c in enumerate((cf,cs,cb)):
    l=int(c*s-w/2); q=b[max(0,y0):y0+H,max(l,0):l+w]; M[max(0,-y0):max(0,-y0)+len(q),w*i+max(-l,0):w*i+max(-l,0)+q.shape[1]]=q
cv2.imwrite(f'/root/w/t/{z}.jpg',np.vstack([M,md]) if Wd>1.3*H else np.hstack([M,md]))
P
