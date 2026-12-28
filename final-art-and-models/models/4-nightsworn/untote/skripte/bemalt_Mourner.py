"""python skripte/bemalt_Mourner.py <Blattordner> : gemalte Blaetter auf Selka. Ablauf: blattfarbe_Mourner.py fuer alles, was die Blaetter nicht zeigen, darauf die Malerei.
Die Blaetter zeigen noch alten Kopf, hohe Krone und offene Hand: diese Teile (alt/vor-malen/Mourner_1.8.pkl) verdecken beim Zurueckrechnen, was hinter ihnen liegt, werden aber nicht uebernommen. Danach NURNETZ=1 selka_web.sh."""
import sys,os,shutil,subprocess
D=os.path.dirname(os.path.abspath(__file__));B=os.path.expanduser('~/un');SPI=B+'/spiel';R=SPI+'/roh/T_Mourner_C.png';DIR_=sys.argv[1]
os.environ.setdefault('OHNE','kamm,handL,flammen,docht');os.environ.setdefault('SCHARF','.35');os.environ.setdefault('SATT','1.1');e=dict(os.environ,SCHARF='0');e.pop('OHNE')
if not os.environ.get('NURMALEN'): subprocess.run([sys.executable,D+'/blattfarbe_Mourner.py'],check=True,env=e);shutil.copy2(SPI+'/T_Mourner_C.png',B+'/cache/Mourner_vorfarbe.png')
t=open(D+'/bemalen.py').read()
def er(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
KO="'schaedel kiefer rachen haut kieferhaut wachstraenen haarkappe locken haarfein'.split()"
er('.values())\nsys','.items());SK=[q for k_,q in SK if k_ not in '+KO+']\nsys')
er("np.array(list(pickle.load(open(f'{B}/cache/{name}_{os.environ.get(\"DETAIL\",\"1.8\")}.pkl','rb')).keys()))","np.array([q[0] for q in SK])")
er("Image.open(f'{SP}/roh/T_{name}_C.png')","Image.open(f'{B}/cache/{name}_vorfarbe.png')")
er("hit=zb>-1e8;","zb=np.maximum(zb,raster(*[a[of] for a in px(ov)[:2]],H,WI,px(ov)[2][of],.03)[2]) if G==0 else zb;hit=zb>-1e8;")
er("acc=np.zeros((len(J),3)","_o=[pickle.load(open(f'{B}/alt/vor-malen/Mourner_1.8.pkl','rb'))[k] for k in "+KO+"+['kamm','kammreif','handL']];ov=np.concatenate([q[3][0] for q in _o]).astype(np.float32);of=np.concatenate([q[3][1]+n for q,n in zip(_o,np.cumsum([0]+[len(q[3][0]) for q in _o]))]);acc=np.zeros((len(J),3)")
er('sT=istT&(ge>.01)','w=w*(1-np.clip(vio*1.6,0,1)*np.isin(np.array([q[1] for q in SK]),["kleid","rand","eisen","deckel","deckelrand","altknochen"])[tt])[:,None];sT=istT&(ge>.01)')      # violett auf schwarzem Tuch, Ketten oder Knochen ist verrutschte Malerei
er('SATT=float(',"""
_mt=np.array([q[1] for q in SK])[tt];_tn=np.array([q[0] for q in SK])[tt];_h=np.maximum(hell(neu),1e-5)
def _deckel(m,o):                                          # helle Pinselkanten auf dunklem Tuch werden im Spiel zu weissen Punkten
    k=np.median(_h[m])*o;neu[m]*=(np.where(_h[m]>k,k*(_h[m]/k)**.35,_h[m])/_h[m])[:,None]
_deckel(_mt=='kleid',1.8);_deckel(_mt=='purpur',2.0)
for _k,_f in dict(wax=.72,altknochen=.92,parch=.85).items(): neu[_mt==_k]*=_f
neu[_tn=='handL']*=.50                                     # dunkle Kralle, hell stand sie allein vor dem Boden
SATT=float(""")
sys.argv=['bemalen.py','Mourner',DIR_]
exec(compile(t,D+'/bemalen.py','exec'))
