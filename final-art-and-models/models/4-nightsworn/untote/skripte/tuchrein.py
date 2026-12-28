"""python skripte/tuchrein.py <Figur> : nach dem Bemalen, vor web.sh. Tuchdreiecke, die ueber einem Loch der Skulptur liegen, bekamen Farbe und Maske des Teils dahinter und standen im Spiel als helle Scherben im Tuch.
Je zusammenhaengendem Netzstueck: ist es ueberwiegend Tuch, wird jeder fremde Bildpunkt darin Tuch (Farbe, Maske, Oberflaeche vom naechsten Tuchpunkt desselben Stuecks). BLASS=230: auch halb maskierte Tuchpunkte (nur fuer Figuren, deren Tuch ganz in Teamfarbe ist, z.B. CryptColossus)."""
import os,sys,pickle,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
B=os.path.expanduser('~/un');n=sys.argv[1];t=open(f'{B}/skripte/bemalen.py').read();exec(t[t.index('def raster('):t.index("C=np.asarray(Image.open(f'{SP}/roh")])
v,f,W,uv,_=pickle.load(open(f'{B}/cache/{n}_spiel.pkl','rb'));uv=uv.reshape(-1,3,2);z=np.load(f'{B}/cache/{n}_teile.npz');J,tt,S,P=z['J'],z['tt'],int(z['S']),z['P'].astype(np.float32);na=[str(x) for x in z['namen']]
SK=pickle.load(open(f'{B}/cache/{n}_{os.environ.get("DETAIL","1.8")}.pkl','rb'));MT=np.array([SK[k][1] in('purpur','cloth') for k in na]);C=np.asarray(Image.open(f'{B}/spiel/T_{n}_C.png')).copy();O=np.asarray(Image.open(f'{B}/spiel/T_{n}_O.png')).copy()
ID=raster(uv[...,0]*S-.5,(1-uv[...,1])*S-.5,S,S,rand=.02)[0].ravel();assert (np.nonzero(ID>=0)[0]==J).all(),'teile.npz passt nicht';T=ID[J]
w=np.unique(np.round(v*2e3).astype(np.int64),axis=0,return_inverse=True)[1].ravel()[f];k=len(f);_,la=connected_components(coo_matrix((np.ones(2*k),(np.repeat(w[:,0],2),w[:,1:].ravel())),(w.max()+1,)*2),directed=False);kl=la[w[:,0]][T]
ist=MT[tt];an=np.bincount(kl,ist)/np.maximum(np.bincount(kl),1);fremd=~ist&(an[kl]>.6);Cf,Of=C.reshape(-1,4),O.reshape(-1,4);mk=Cf[J,3]>(150 if 'BLASS' not in os.environ else 250)
# auch Tuchpunkte ohne Maske an den Raendern der Loecher, wenn sie heller sind als das Tuch daneben
hell=Cf[J,:3].max(1).astype(int);blass=ist&(an[kl]>.6)&(Cf[J,3]<int(os.environ.get('BLASS',110)))&(hell>(70 if 'BLASS' not in os.environ else 0));weg=fremd|blass;print(n,'fremde Punkte',int(fremd.sum()),'blasse',int(blass.sum()),'von',int((an[kl]>.6).sum()))
for c in np.unique(kl[weg]):
    m=np.nonzero(weg&(kl==c))[0];q=np.nonzero((kl==c)&ist&mk&~weg)[0]
    if len(q)<200: continue
    i=q[cKDTree(P[q]).query(P[m]+np.random.default_rng(1).normal(0,.004,(len(m),3)),workers=4)[1]];Cf[J[m]]=Cf[J[i]];Of[J[m]]=Of[J[i]]
leer=np.ones(S*S,bool);leer[J]=False;ii=edt(leer.reshape(S,S),return_distances=False,return_indices=True);Image.fromarray(C[ii[0],ii[1]]).save(f'{B}/spiel/T_{n}_C.png');Image.fromarray(O[ii[0],ii[1]]).save(f'{B}/spiel/T_{n}_O.png')
