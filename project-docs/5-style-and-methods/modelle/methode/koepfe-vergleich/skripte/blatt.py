import cv2,json,subprocess,numpy as np,os,sys
os.chdir('/root/helden'); D='mal/'
# name: painting, cx, cy, size | model file, y, size, yaw, pitch, x, z
T=dict(Yrsa=('Yrsa.png',305,330,640,'HE_Captain',1.715,.30,0,0),Tamrin=('S_.png',1279,196,210,'HE_WarPriest',1.80,.33,-.22,.28),Orvell=('S_.png',771,188,210,'HE_StormMage',1.80,.33,-.12,.0),Maelis=('Maelis.png',290,300,560,'HE_MothSeer',1.80,.50,0,0),Thessar=('Elf2.png',301,290,500,'HE_Warden',1.87,.40,0,0),Sunnive=('Elf2.png',1360,270,500,'HE_Huntress',1.74,.40,0,0),Iva=('Iva.png',423,370,680,'TS_Harpooner',1.74,.45,-.5,0),Chief=('Chief.png',283,420,600,'BH_Chief',2.32,.50,0,0),Gorrak=('Gorrak.png',297,480,700,'HE_Warlord',1.80,.85,0,-.25),Shezra=('Sh_.png',215,185,250,'HE_BladeDancer',1.90,.62,-.6,0),Urmok=('Ur_.png',252,200,230,'HE_Shaman',1.72,.72,0,0),Selka=('Selka.png',230,110,230,'HE_Mourner',2.36,.62,0,0),Hadrek=('Hadrek.png',262,243,230,'HE_GraveKing',2.30,.62,0,0))
if os.path.exists('fein.json'):
    for k,v in json.load(open('fein.json')).items(): t=list(T[k]); [t.__setitem__(int(a),b) for a,b in v.items() if a!='i']; T[k]=tuple(t)
only=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='alle' else list(T)
json.dump([dict(n=n,f=T[n][4]+'.glb',H=700,o=dict(head=4,y=T[n][5],s=T[n][6],views=[[T[n][7],T[n][8]],[T[n][7]+(.7 if n!='Shezra' else .6),T[n][8]+.05]],**(dict(x=T[n][9]) if len(T[n])>9 else {}))) for n in only],open('jobs.json','w'))
r=subprocess.run('cd /root/three && node helden.mjs /root/helden/jobs.json',shell=True,capture_output=True,text=True).stdout; [print(l) for l in r.splitlines() if 'ERR' in l or 'FAIL' in l]
def paint(n):
    f,cx,cy,s=T[n][:4]; i=cv2.imread(D+f); p=int(s); i=cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_REPLICATE); x,y=int(cx-s/2+p),int(cy-s/2+p); return cv2.resize(i[y:y+int(s),x:x+int(s)],(700,700),interpolation=cv2.INTER_CUBIC if s<700 else cv2.INTER_AREA)
R=[]
for n in only: a=np.hstack([paint(n),cv2.imread(n+'.png')]); cv2.imwrite(f'paar_{n}.png',a); a=cv2.resize(a,(960,320),interpolation=cv2.INTER_AREA); cv2.putText(a,n,(6,22),0,.7,(255,255,255),2); R.append(a)
if len(R)%2: R.append(R[0]*0)
cv2.imwrite('ue.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
