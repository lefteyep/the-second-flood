# Ab Zeitpunkt 38 ändert sich nichts Sichtbares mehr: nur 39 Bilder, die Grafikkarte bleibt danach beim letzten.
# Kruste packen: je Zeitpunkt ein graues WebP, oben Glut, unten Relief. python3 packen.py <ziel.bin>
import numpy as np,cv2,sys,json,struct
P=np.load('platten.npz'); F=min(len(P['zeit']),39); M=P['ID'].shape[1]; g=lambda a,s:cv2.GaussianBlur(a,(0,0),s); T=[]
for k in range(F):
    ID,a,ho,T_,na,st=P['ID'][k],P['AG'][k],P['HO'][k],P['T'][k],P['NA'][k],P['ST'][k]; fest=ID>=0; t=P['zeit'][k]
    # einzelne Pixelrisse weg
    offen=((~fest)&na).astype(np.uint8); n,lb,s,_=cv2.connectedComponentsWithStats(offen,connectivity=8); klein=(s[:,4]<14)[lb]&(offen>0)
    a=np.where(klein,cv2.medianBlur(a,5)+1.5,a); offen=offen&~klein
    q=np.exp(-a/np.where(fest,.70,1.05))*(.60+.40*np.exp(-a/.22))*(.45+.55*T_); q=np.where(fest,q,np.maximum(q,.30*T_)); sl=np.clip((g(st,1.0)-g(st,40.))*4.5,-1,1); q=np.where(fest,q,q*(1+.55*sl)); q=np.clip(q,0,1)*na
    nahe=np.exp(-cv2.distanceTransform(1-offen,cv2.DIST_L2,5)*14.4/M/.035); q=np.maximum(q,.42*nahe*T_*na)                # Rissränder glühen nach
    D=cv2.distanceTransform(1-offen,cv2.DIST_L2,5)*14.4/M; kante=1-np.exp(-D/.045); dick=np.clip(a/4,.35,1)
    h=np.where(fest,.30+.34*kante*dick+.75*(ho-.12),.22+.13*sl); h=np.where(na,h,.3)
    q=g(q.astype(np.float32),.7); h=g(h.astype(np.float32),.8)
    im=np.vstack([np.sqrt(np.clip(q,0,1)),np.clip(h,0,1)]); T.append(cv2.imencode('.webp',(im*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])[1].tobytes())
    if k in (15,24,31): cv2.imwrite(f'p{k}.png',np.hstack([(im[:M]**2*255).astype(np.uint8),(im[M:]*255).astype(np.uint8)]))
kopf=json.dumps(dict(m=M,f=F,l=float(P['LP']),n=[len(x) for x in T])).encode(); open(sys.argv[1],'wb').write(struct.pack('<I',len(kopf))+kopf+b''.join(T)); print('MB',sum(map(len,T))/1e6)
