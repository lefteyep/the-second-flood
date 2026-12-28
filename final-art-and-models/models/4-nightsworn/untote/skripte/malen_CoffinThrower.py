"""python malen_CoffinThrower.py : bemalt die Sargschleuder nach dem Umbau (Bahre tiefer, Traeger geduckt, neues Tuch) mit den alten Blaettern.
Die Blaetter zeigen die alte Haltung. Darum wird das Spielmodell Punkt fuer Punkt in die alte Haltung zurueckgebogen, dort bemalt (bemalen.py unter dem Namen CTalt), und was damals hinter Tuch lag oder heute anders aussieht, kommt aus der Skulptur, im Ton an die alte Malerei angeglichen.
Danach die Handarbeit: Geisterfeuer (Netz GEIST: Rauheit 0 = durchscheinend, Metall = Dichte), warme Glut in den Rissen, warme Kerzen, dunklere Siegel. Braucht cache/ct_alt/ (alte Teile: teile.npz, spiel.pkl, gemalte T_*_C.png) und cache/CoffinThrower_1.8_vorliste.pkl"""
import sys,os,pickle,subprocess,shutil,re,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');sys.path.insert(0,B+'/skripte');A=f'{B}/cache/ct_alt';N_='CTalt';K=.82
import fig_CoffinThrower as F
from sdfkit import fbm
V=lambda *a:np.array(a,float);DX=F.DX;ZL,BZ=F.ZL,F.BZ
rot=F.rot
# ---------- alte und neue Haltung ----------
AL={'VO':dict(dx=0.,HJ={1:V(1.00,.30,1.34),-1:V(.92,-.30,1.34)},KN={1:V(1.50,.38,.93),-1:V(.86,-.38,.80)},AN={1:V(1.42,.40,.24),-1:V(.41,-.41,.24)},SH={1:V(1.32,.47,2.13),-1:V(1.32,-.47,2.13)},EL={1:V(1.84,.80,1.80),-1:V(1.82,-.80,1.80)},WR={1:V(2.255,.57,2.37),-1:V(2.255,-.57,2.37)},HO=V(1.945,0,2.300),HR=rot(0,10,0)),
 'HI':dict(dx=DX,HJ={1:V(1.00,.30,1.34),-1:V(.92,-.30,1.34)},KN={1:V(1.46,.40,.95),-1:V(.80,-.37,.79)},AN={1:V(1.43,.40,.24),-1:V(.36,-.42,.24)},SH={1:V(1.29,.47,2.13),-1:V(1.29,-.47,2.13)},EL={1:V(1.68,.88,1.79),-1:V(1.64,-.88,1.80)},WR={1:V(1.89,.825,2.37),-1:V(1.83,-.825,2.37)},HO=V(1.97,.03,2.27),HR=rot(3,14,-3))}
nz=lambda a:a/(np.linalg.norm(a)+1e-12)
def rahmen(a,b,c): z=nz(b-a);x=nz(np.cross(c,z));return np.stack([x,np.cross(z,x),z],1)
def knochen(BN,alt):
    """Liste (Strecke neu a, b, Drehung neu->alt, Ort neu, Ort alt, Dicke)"""
    s=V(alt['dx'],0,0);o=lambda k,i=None:(alt[k] if i is None else alt[k][i])+s;n=lambda k,i:np.asarray(getattr(BN,k)[i],float);L=[]
    a=V(alt['dx']+.96,0,1.42+BZ);b=V(alt['dx']+1.18,0,2.18+BZ);L.append((a,b,np.eye(3),a,a-V(0,0,BZ),.40))
    for i in(1,-1):
        for p,q,r_,w in(('HJ','KN','AN',.2),('KN','AN','HJ',.13),('SH','EL','WR',.14),('EL','WR','SH',.12)):
            P0,P1,P2=n(p,i),n(q,i),n(r_,i);Q0,Q1,Q2=o(p,i),o(q,i),o(r_,i);R=rahmen(Q0,Q1,Q2-Q0)@rahmen(P0,P1,P2-P0).T;L.append((P0,P1,R,P0,Q0,w))
        P0=n('AN',i);L.append((P0*V(1,1,0)+V(0,0,.05),P0*V(1,1,0)+V(.35,0,.03),np.eye(3),P0,o('AN',i),.12));P0=n('WR',i);L.append((P0+V(0,0,.08),P0+V(0,0,.30),np.eye(3),P0,o('WR',i),.14))
    P0=np.asarray(BN.HO,float);L.append((P0-V(.05,0,.05),P0+V(.05,0,.05),o('HR')*0+alt['HR']@np.asarray(BN.HR,float).T,P0,o('HO'),.20));return L
LN={k:knochen(b,AL[k]) for k,b in(('VO',F.VO),('HI',F.HI))}
def biegen(P,wer,nur=None):
    L=LN[wer];W=[];X=[]
    for j,(a,b,R,p0,q0,w) in enumerate(L):
        if nur is not None and j not in nur: continue
        ab=b-a;t=np.clip((P-a)@ab/(ab@ab),0,1);d=np.maximum(np.linalg.norm(P-a-t[:,None]*ab,axis=1)/w,.05);W.append(d**-6.);X.append((P-p0)@R.T+q0)
    W=np.array(W);W/=W.sum(0);return (W[...,None]*np.array(X)).sum(0)
def alt(name,P):
    """Punkte des Teils in die alte Haltung"""
    P=np.asarray(P,float)
    if name in F.ARMTEILE: return F.zurueck(P)
    if name in F.BAHRE: return P-V(0,0,ZL)
    if name.startswith('bahrtuch') or name=='mitteltuch': return P-V(0,0,ZL)
    wer='VO' if '_v' in name else 'HI'
    if re.match('schaedel|kiefer|rachen',name): return biegen(P,wer,[len(LN[wer])-1])
    if re.match('guertel|umhang|latz|rock|schaerpe|knoten|huefttuch',name): return biegen(P,wer,[0])
    return biegen(P,wer)
def main():
    st=f'{B}/cache/CoffinThrower_spiel.pkl';v,f,W,uv,rest=pickle.load(open(st,'rb'));SK=pickle.load(open(f'{B}/cache/CoffinThrower_1.8.pkl','rb'))
    ko=[p[3][0][::9] for p in SK.values()];kp=np.concatenate(ko)*K;ki=np.repeat(np.arange(len(ko)),[len(k) for k in ko]);na=list(SK);f_=np.asarray(f)
    ft=ki[cKDTree(kp).query(v[f_].mean(1),workers=4)[1]];vt=np.zeros(len(v),int);vt[f_.ravel()]=np.repeat(ft,3)
    v2=np.asarray(v,float).copy()
    for i,n in enumerate(na):
        m=vt==i
        if m.any(): v2[m]=alt(n,v2[m]/K)*K
    pickle.dump((v2.astype(np.float32),f,W,uv,rest),open(f'{B}/cache/{N_}_spiel.pkl','wb'),protocol=4)
    pickle.dump({n:(p[0],p[1],p[2],(alt(n,p[3][0]).astype(np.float32),p[3][1])) for n,p in SK.items()},open(f'{B}/cache/{N_}_1.8.pkl','wb'),protocol=4);open(f'{B}/skripte/fig_{N_}.py','w').write('MASS=.82\n')
    q=pickle.load(open(f'{B}/cache/CoffinThrower_1.8_vorliste.pkl','rb'));X=[]      # was auf den Blaettern davor lag
    for n in 'bahrtuch_oben bahrtuch_unten mitteltuch umhang_v umhang_h latz_v latz_h sargfeuer0 sargfeuer1 sargfeuer2 kerzen armketten_v armketten_h'.split():
        p=q[n][3][0];X.append(p[np.unique(np.floor(p/.011).astype(int),axis=0,return_index=True)[1]])
    np.save(f'{B}/cache/{N_}_altwachs.npy',np.concatenate(X).astype(np.float32));del q
    for k in 'CON':
        for d in('spiel','spiel/roh'):
            if k=='N' and d!='spiel': continue
            shutil.copy2(f'{B}/spiel/{"roh/" if os.path.exists(f"{B}/spiel/roh/T_CoffinThrower_{k}.png") and os.path.getmtime(f"{B}/spiel/roh/T_CoffinThrower_{k}.png")>os.path.getmtime(st)-90 else ""}T_CoffinThrower_{k}.png',f'{B}/{d}/T_{N_}_{k}.png')
    env=dict(os.environ,OHNE='purpur,bahrtuch,umhang,latz,mitteltuch,schaerpe,knoten,huefttuch,sarg$,sargbeschlag,sargglut,sargfeuer,armknochen,armringe,armseile,spannseil,kerzen,docht,flammen,kaefigschaedel,rachen',METALL='block$=.35,sarg$=.35,bahrsarg$=.35')
    env['OHNE']=env['OHNE'].replace('sarg$','sarg').replace(',bahrsarg','')
    subprocess.run([sys.executable,f'{B}/skripte/bemalen.py',N_,f'{B}/malen/CoffinThrower','leer'],check=True,env=env,cwd=B)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055)
hx=lambda h:lin(np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.);ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));hell=lambda a:a@np.array([.2126,.7152,.0722])
def nach():
    from scipy.ndimage import distance_transform_edt
    z=np.load(f'{B}/cache/{N_}_teile.npz');J,tt,S,P,N,ge=z['J'],z['tt'],int(z['S']),z['P'].astype(float),z['N'].astype(float),z['ge'].astype(float);na=[str(x) for x in z['namen']]
    C=np.asarray(Image.open(f'{B}/spiel/T_{N_}_C.png')).astype(float)/255;O=np.asarray(Image.open(f'{B}/spiel/T_{N_}_O.png')).astype(float).copy();R0=np.asarray(Image.open(f'{B}/spiel/roh/T_{N_}_C.png')).astype(float)/255
    c=lin(C.reshape(-1,4)[J,:3]);team=C.reshape(-1,4)[J,3].copy();roh=R0.reshape(-1,4)[J];o=O.reshape(-1,4)[J]
    y=np.load(A+'/CoffinThrower_teile.npz');Ja,ta,Pa,Nn=y['J'],y['tt'],y['P'].astype(float),y['N'].astype(float);naa=[str(x) for x in y['namen']];Ca=np.asarray(Image.open(A+'/T_CoffinThrower_C.png')).astype(float).reshape(-1,4)[Ja]/255;ca=lin(Ca[:,:3])
    # 1. was die Blaetter nicht zeigen: Farbe vom naechsten Punkt der alten Malerei desselben Teils
    w=np.clip(ge/.04,0,1);tuch='purpur bahrtuch umhang latz mitteltuch schaerpe knoten huefttuch'.split()
    for i,n in enumerate(na):
        m=np.nonzero(tt==i)[0]
        if not len(m) or n not in naa or n.startswith(tuple(tuch+['sargfeuer','sargglut','kerzen','docht','flammen'])): continue
        k=np.nonzero(ta==naa.index(n))[0]
        if len(k)<50: continue
        d,q=cKDTree(np.c_[Pa[k],Nn[k]*.025]).query(np.c_[P[m],N[m]*.025],k=3,workers=4);g=1/(d+.0008)**3;g/=g.sum(1,keepdims=True);nn=(ca[k][q]*g[...,None]).sum(1);t_=(Ca[k,3][q]*g).sum(1);a=(w[m]*ss(.008,.022,d[:,0]))[:,None];c[m]=c[m]*a+nn*(1-a);team[m]=team[m]*a[:,0]+t_*(1-a[:,0]);print(f'{n:18s} Blatt {w[m].mean():.2f} Abstand {np.median(d)*100:.1f} cm')
    # 2. neues Tuch: Skulpturfarbe, Helligkeit wie das alte gemalte Tuch
    alt_t=np.isin(ta,[j for j,n in enumerate(naa) if n.startswith(('umhang','bahrtuch','latz'))])&(Ca[:,3]>.6);ziel=np.percentile(hell(ca[alt_t]),[20,50,85])
    m=np.isin(tt,[j for j,n in enumerate(na) if n.startswith(tuple(tuch))]);r=lin(roh[m,:3]);h=hell(r);hh=np.interp(h,np.percentile(h,[2,20,50,85,99.5]),[ziel[0]*.55,*ziel,ziel[2]*1.5]);c[m]=1.18*r*(hh/np.maximum(h,1e-4))[:,None];team[m]=np.maximum(roh[m,3],.72);print('Tuch',ziel.round(4))
    f_=(fbm((P[m]*np.array([1,1,.16])).astype(np.float32),95,3)+.7*fbm(P[m].astype(np.float32),26,3)).astype(float);f_/=f_.std();c[m]*=np.exp(.20*np.clip(f_,-2.2,2.2))[:,None]                    # Fasern und Flecken wie gemalt
    # Haut: warmes Grau wie auf dem Blatt, Mulden dunkler, Wunden roter
    m=np.isin(tt,[j for j,n in enumerate(na) if n.startswith('haut')]);q=c[m];h=hell(q);md=np.median(h);rot_=ss(1.35,2.4,q[:,0]/np.maximum(q[:,1],1e-4));q2=q*(np.clip(h/md,.05,4)**.18)[:,None]*np.array([1.24,1.13,1.05]);c[m]=q2*(1-rot_[:,None])+q*np.array([1.55,.80,.75])*rot_[:,None];print('Haut',md,rot_.mean())
    X=P/K;teil=lambda *k:np.isin(tt,[j for j,n in enumerate(na) if n in k])
    # 3. Geisterfeuer: Deckkraft unten .62, nach oben auf 0
    m=teil('sargfeuer');t=F.fire(X[m].astype(np.float32))[1];t=np.clip(t,0,1);op=.64*(1-ss(.10,1.0,t))**.9*(.80+.20*ss(-.02,.12,t));f=ss(0,.75,t)[:,None];c[m]=hx('#F6D9A0')*(1-f)+hx('#D9D3C4')*f;o[m]=np.stack([0*op+255,0*op,255*np.minimum(op*2.03,1),np.maximum(118*(1-.55*t),16)],1);team[m]=0
    # 4. Risse: warme Glut, Schein auf den Platten daneben
    m=teil('sargglut');c[m]=hx('#FF9A3E');o[m,3]=200;o[m,2]=0;team[m]=0
    m=np.nonzero(teil('sarg','sargbeschlag'))[0];d=F.riss_d(X[m].astype(np.float32));g=np.exp(-np.maximum(d,0)/.020)*ss(.09,.0,d);c[m]=c[m]*(1-.62*g[:,None])+hx('#D9742A')*.62*g[:,None];o[m,3]=np.maximum(o[m,3],120*g**1.3);o[m,2]*=1-g
    # 5. Kerzen: Flamme und Wachs waermer, das Licht scheint durchs Wachs
    KZ=np.array([(x_,y_,z_+h_) for x_,y_,z_,r_,h_ in F.KF]);m=np.nonzero(teil('kerzen'))[0];d=cKDTree(KZ).query(X[m])[0];q=c[m];l=hell(q)[:,None];q=l*np.array([1.16,.98,.72])*1.0;g=np.exp(-d/.085);s_=np.exp(-d/.030);c[m]=q*(1-.55*g[:,None])+hx('#FFC27A')*.55*g[:,None];o[m,3]=np.maximum(0,52*g+46*s_-6);o[m,2]=0
    m=teil('flammen');zz=X[m];d,j=cKDTree(KZ).query(zz);u=np.clip((zz[:,2]-KZ[j,2])/.09,0,1)[:,None];c[m]=hx('#FFB45A')*(1-u)+hx('#FFE9BE')*u;o[m,3]=np.minimum(o[m,3],200)
    m=teil('sarg','sargbeschlag','bahrsarg','bahrsargrand','block','blockrand','kaefig','staender','bahrenbalken','bahreneisen');c[m]*=np.array([1.26,1.18,1.10])          # Eisen und Holz etwas heller und waermer, wie gemalt
    m=np.isin(tt,[j for j,n in enumerate(na) if n.startswith('wunde')]);h=hell(c[m]);h/=np.median(h);u=np.clip(h,.3,1.8)[:,None];c[m]=hx('#54201B')*u*(.75+.25*u);o[m,1]=np.minimum(o[m,1],120);print('Wunden',m.sum())
    # 6. Siegel dunkler, Schaedel im Kaefig lesbar, Wunden am Ruecken
    m=teil('siegel');c[m]*=np.array([.66,.52,.52]);m=np.isin(tt,[j for j,n in enumerate(na) if n.startswith(('kaefigschaedel','schaedel','kiefer'))]);c[m]*=np.array([1.50,1.34,1.12]);m=teil('armknochen');c[m]*=np.array([1.16,1.06,.93])
    R=C.reshape(-1,4).copy();R[J,:3]=srgb(np.clip(c,0,1));R[J,3]=team;O=O.reshape(-1,4);O[J]=o;voll=np.zeros(S*S,bool);voll[J]=True;ii=distance_transform_edt(~voll.reshape(S,S),return_distances=False,return_indices=True)
    R=np.clip(R.reshape(S,S,4),0,1)[ii[0],ii[1]];O=np.clip(O.reshape(S,S,4),0,255)[ii[0],ii[1]];Image.fromarray((R*255+.5).astype(np.uint8)).save(f'{B}/spiel/T_CoffinThrower_C.png');Image.fromarray((O+.5).astype(np.uint8)).save(f'{B}/spiel/T_CoffinThrower_O.png');shutil.copy2(f'{B}/cache/{N_}_teile.npz',f'{B}/cache/CoffinThrower_teile.npz')
if __name__=='__main__':
    if 'nurnach' not in sys.argv: main()
    nach()
