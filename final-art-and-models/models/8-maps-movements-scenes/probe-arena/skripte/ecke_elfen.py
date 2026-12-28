"""Ecke der Elfen (Abend): grosse Birke mit Kupferlaub, Bernsteinlaternen, Staemme, Laubhaufen, dazu die fertigen Kasernen aus modelle/elfen/ in drei Stufen.
python3 ecke_elfen.py [texturen] schreibt site/a/bau_elfen.json (und Texturen)"""
import sys,os,json,struct,base64,io,cv2,numpy as np
sys.argv0=sys.argv; from ecke import Bau,balken,dreh,un,un_,pal3,schreiben; import platten
from nz import *
pi=np.pi; W='/root/w/site/a/'
def rohr(P,R,n=20,wob=None,vs=1/2.4):
    """Schlauch entlang der Punkte P mit Radien R; u rundum (ganze Zahl von Kacheln), v in Metern"""
    P=np.array(P,float); m=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); a=np.arange(n+1)/n*2*pi; e=np.array([1.,0,0]) if abs(T[0][0])<.8 else np.array([0,1.,0]); V=[];U=[]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); ku=max(1,round(2*pi*R[0]*vs))
    for i in range(m):
        e=e-T[i]*(e@T[i]); e/=np.linalg.norm(e); f=np.cross(T[i],e); r=R[i]*(1+(wob(a,i/(m-1)) if wob else 0*a)); V.append(P[i]+np.cos(a)[:,None]*e*r[:,None]+np.sin(a)[:,None]*f*r[:,None]); U.append(np.stack([a/(2*pi)*ku,a*0+s[i]*vs],1))
    i=np.arange(m-1)[:,None]*(n+1)+np.arange(n); F=np.stack([i,i+1,i+n+2,i+n+1],-1).reshape(-1,4); return np.concatenate(V),F,np.concatenate(U)
def kurve(p,q,b,m):
    t=np.linspace(0,1,m)[:,None]; p,q,b=[np.array(k,float) for k in(p,q,b)]; return (1-t)**2*p+2*t*(1-t)*b+t*t*q
def vereint(L):
    V=[];F=[];U=[];o=0
    for v,f,u in L: V.append(v);F.append(f+o);U.append(u);o+=len(v)
    V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U); return V.astype(np.float32),F,U[F.ravel()].astype(np.float32)
SPITZEN=[]
def birke(seed=4,H=15.):
    r=np.random.default_rng(seed); L=[]; ph=r.uniform(0,6,6); m=34; t=np.linspace(0,1,m)
    P=np.stack([.55*np.sin(t*3.1)+.25*np.sin(t*7),.45*np.sin(t*2.3+1)-.45*np.sin(1),t*H*.86-.4],1); R=1.25*(1-t)**.75*.86+.16+1.15*np.exp(-t*13)
    L.append(rohr(P,R,40,lambda a,s:(.13*np.sin(5*a+ph[0]+s*4)+.08*np.sin(8*a+ph[1]-s*6)+.05*np.sin(13*a+ph[2]))*(1-s*.7)*(.55+1.1*np.exp(-s*7))))
    # Wurzeln: laufen aus dem Stamm, schlaengeln sich und tauchen ein
    for k in range(11):
        a=k/11*2*pi+r.normal(0,.13); l=r.uniform(3.2,5.6); n=20; s=np.linspace(0,1,n); aa=a+(np.sin(s*5+r.uniform(0,6))-np.sin(r.uniform(0,6)))*.10*s+r.normal(0,.25)*s; q=.75+s*l; z=1.75*np.exp(-s*5.2)+.16*np.sin(s*9+k)*(1-s)-.42*s**1.6; L.append(rohr(np.stack([np.cos(aa)*q,np.sin(aa)*q,z],1),.50*(1-s)**.8+.07,12,lambda w,i,c=r.uniform(0,6):.16*np.sin(3*w+c)+.08*np.sin(5*w+i*8)))
        if r.random()<.7: i=9; p=np.array([np.cos(aa[i])*q[i],np.sin(aa[i])*q[i],z[i]]); b=aa[i]+r.choice([-1,1])*.75; e=p+np.array([np.cos(b),np.sin(b),0])*l*.42; e[2]=-.4; L.append(rohr(kurve(p,e,(p+e)/2+[0,0,.35],9),np.linspace(.26,.05,9),8))
    # Aeste in drei Stufen
    def ast(p,d,l,w,st):
        d=un(d); q=p+d*l+np.array([0,0,l*(.16 if st==0 else .05)]); b=p+d*l*.5+np.array([0,0,-l*.10])+r.normal(0,.10*l,3); n=[13,8,5][st]; K=kurve(p,q,b,n); K[1:-1]+=r.normal(0,.030*l,(n-2,3)); L.append(rohr(K,np.linspace(w,w*.34,n),[14,8,5][st]))
        if st==2: SPITZEN.append(q); return
        for i in range([5,4][st]):
            s=r.uniform(.42,1.); o=K[min(n-1,int(s*(n-1)))]; v=un(d+r.normal(0,.62,3)+np.array([0,0,.22])); ast(o,v,l*r.uniform(.42,.62),w*(.62-.25*s)+.015,st+1)
        SPITZEN.append(q)
    for k in range(13):
        s=.47+.51*(k/12)**.9; i=int(s*(m-1)); a=k*2.39996+.6; ast(P[i],[np.cos(a),np.sin(a),.34+.75*(s-.47)],(5.6-3.2*(s-.47)/.51)*r.uniform(.85,1.1),R[i]*.46+.05,0)
    return vereint(L)
def karte():
    """Blattbueschel, leicht gewoelbt, steht auf dem Ast (y nach aussen)"""
    n=3; P=np.array([[x-.5,(y-.12),.16*(1-((x-.5)*2)**2)-.10*y] for y in np.linspace(0,1,n) for x in np.linspace(0,1,n)]); i=np.arange(n-1)[:,None]*n+np.arange(n-1); F=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4); U=np.array([[x,y] for y in np.linspace(0,1,n) for x in np.linspace(0,1,n)]); return P.astype(np.float32),F,U[F.ravel()].astype(np.float32)
def stumpf():
    a=dreh(np.array([.62,.50,.46,.45,.44]),np.array([-.1,.08,.4,.8,1.]),18,lambda a,i:(.03*np.sin(3*a)+.02*np.sin(7*a),0*a)); return a
def scheibe():
    p,f,u=dreh(np.array([.44,.22,.001]),np.array([.0,.012,.015]),18); P=p; U=np.stack([P[:,0]+.5,P[:,1]+.5],1); return P,f,U[f.ravel()].astype(np.float32)
def glas(): return dreh(np.array([.30,.62,.74,.66,.30]),np.array([0,.22,.5,.8,1.]),6)
def teile_elfen(): return {'Birke':(*birke(),'birke'),'Laubkarte':(*karte(),'kupfer'),'Blatt':(*karte(),'kupfer_boden'),'Stumpf':(*stumpf(),'birke'),'Schnitt':(*scheibe(),'schnitt'),'Glas':(*glas(),'bernstein'),'Balken':(*balken(),'balken'),'Kupferband':(*balken(.05),'bronze')}
def krone():
    B=Bau(61); r=B.r; B.setz('Birke',(0,0,0),(1,1,1)); S=np.array(SPITZEN); c=S.mean(0)-[0,0,1.6]
    for q in S:
        for k in range(5):
            p=q+r.normal(0,.55,3); v=un((p-c)*[1,1,.8]+r.normal(0,1.6,3)); z=un(un(p-c)*[1,1,1.3]+[0,0,.55]+r.normal(0,.30,3)); x=np.cross(v,z); g=r.uniform(1.15,1.9); B.m('Laubkarte',p,x,z,(g,g,g))
    print('Bueschel',len(B.L)); return B.L
def laterne():
    """Kleines Zeichen am Kasernenplatz: Pfosten aus Birkenholz mit Bernsteinlaterne, 2,4 m"""
    B=Bau(62); B.setz('Stumpf',(0,0,-.05),(.42,.42,2.35)); B.setz('Schnitt',(0,0,2.30),(.42,.42,1)); B.balken((-.06,0,2.02),(.80,0,2.14),.11); B.balken((.05,0,1.45),(.55,0,2.06),.07); B.balken((.66,0,2.10),(.66,0,1.92),.035,n='Kupferband')
    B.setz('Glas',(.66,0,1.34),(.27,.27,.52)); 
    for a in np.arange(6)*pi/3: e=np.array([np.cos(a),np.sin(a)]); B.balken((.66+e[0]*.10,e[1]*.10,1.32),(.66+e[0]*.21,e[1]*.21,1.60),.03,n='Kupferband'); B.balken((.66+e[0]*.21,e[1]*.21,1.60),(.66+e[0]*.10,e[1]*.10,1.90),.03,n='Kupferband')
    B.balken((.52,0,1.30),(.80,0,1.30),.26,.05,n='Kupferband'); B.balken((.50,0,1.89),(.82,0,1.89),.30,.05,n='Kupferband'); B.balken((.58,0,1.93),(.74,0,1.93),.15,.05,n='Kupferband')
    return B.L
def haufen(seed):
    """Laubhaufen mit Birkenstumpf, hoechstens 1,2 m"""
    B=Bau(seed); r=B.r; h=.5+.5*r.random()
    if seed%2: B.setz('Stumpf',(.3,.2,0),(1.,1.,h)); B.setz('Schnitt',(.3,.2,h),(1,1,1))
    for k in range(75):
        d=1.9*r.random()**.6; a=r.uniform(0,2*pi); z=.40*np.exp(-(d/1.05)**2)+.03; n=un(np.array([np.cos(a)*.35*d,np.sin(a)*.35*d,1.])+r.normal(0,.20,3)); x=un(np.cross(r.normal(0,1,3),n)); g=r.uniform(.55,.95); B.m('Blatt',(np.cos(a)*d,np.sin(a)*d,z),x,n,(g,g,g*.7))
    return B.L
def bauten_elfen(): return {'birke':krone(),'laterne':laterne(),'haufen0':haufen(70),'haufen1':haufen(71)}
def kaserne(n):
    b=open(f'/root/w/elf/web/BarracksElf{n}.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); D=b[28+k:]
    vw=lambda i:D[j['bufferViews'][i].get('byteOffset',0):][:j['bufferViews'][i]['byteLength']]; pr=j['meshes'][0]['primitives'][0]
    def ac(i): a=j['accessors'][i]; return np.frombuffer(vw(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
    p,nn,uv,ix=[ac(i) for i in(pr['attributes']['POSITION'],pr['attributes']['NORMAL'],pr['attributes']['TEXCOORD_0'],pr['indices'])]; g=float(np.abs(p).max()); e=lambda a:base64.b64encode(a.tobytes()).decode()
    uv=np.stack([uv[:,0],1-uv[:,1]],1); uo=np.floor(uv.min(0)); assert (uv-uo).max()<1.001,(uv.min(0),uv.max(0))
    T={'g':f'elf{n}','fest':g,'p':e(np.round(p/g*32767).astype('<i2')),'n':e(np.round(nn*127).astype(np.int8)),'uv':e(np.round(np.clip(uv-uo,0,1)*65535).astype('<u2')),'i':e(ix.astype('<u2'))}
    bild=lambda i:cv2.imdecode(np.frombuffer(vw(j['images'][i]['bufferView']),np.uint8),-1); m=j['materials'][0]; q=m['pbrMetallicRoughness']; tx=lambda t:bild(j['textures'][t]['source'])
    C=tx(q['baseColorTexture']['index']).astype(np.float32); O=tx(q['metallicRoughnessTexture']['index']).astype(np.float32); N=tx(m['normalTexture']['index']); E=tx(m['emissiveTexture']['index']); t=tx(m['extras']['teamMask']); s=C.shape[:2][::-1]; E=cv2.resize(E,s).max(-1).astype(np.float32); t=cv2.resize(t if t.ndim==2 else t[...,0],s).astype(np.float32)
    # gemalte Malspur auch hier: Holz und Rinde bekommen dieselbe Machart wie die uebrigen Bauten
    ppm=s[0]/14.; y,x=np.mgrid[0:s[1],0:s[0]].astype(np.float32); z=platten.leg(platten.spur('holz',2.6,330,.5,.10),x/ppm,y/ppm,330,0.); C=C*np.exp(z*.55*(1-t/255)[...,None])
    C*=(.55+.45*O[...,2:]/255); X=np.stack([np.where(E>24,128+E*.498,t*.45),O[...,0],O[...,1]],-1)   # BGR: B Team/Glut, G Metall, R Rauheit
    for a,k,w in((C,'c',84),(N,'n',84),(X,'x',88)): cv2.imwrite(W+f'elf{n}_{k}.webp',np.clip(a,0,255).astype(np.uint8),[64,w])
    return T
def kaserne_ruine():
    """Aus Stufe 1: unten stehen Waende und Wurzeln mit unregelmaessiger Bruchkante, zwei Dachfluegel liegen gekippt daneben"""
    T=json.load(open(W+'bau_elfen.json')) if 0 else kaserne(1); dec=lambda k,t,n:np.frombuffer(base64.b64decode(T[k]),t).reshape(-1,n); P=dec('p','<i2',3)/32767*T['fest']; N=dec('n',np.int8,3)/127.; U=dec('uv','<u2',2); I=dec('i','<u2',3).astype(int); C=P[I].mean(1); w=np.arctan2(C[:,2],C[:,0])
    h=1.7+.7*np.sin(w*2+1)+.45*np.sin(w*5)+.35*np.sin(w*11); L=[(I[C[:,1]<h],np.eye(3),np.zeros(3))]
    for sx,win,kipp,ort in((1,.5,1.25,(3.1,.25,1.2)),(-1,-.9,-1.1,(-2.9,.2,-1.6))):
        m=(C[:,1]>3.2)&(C[:,0]*sx>.35)&(C[:,2]*sx>-.2); c=C[m].mean(0); a,b=np.cos(win),np.sin(win); k,l=np.cos(kipp*.62),np.sin(kipp*.62); R=np.array([[a,0,b],[0,1,0],[-b,0,a]])@np.array([[k,-l,0],[l,k,0],[0,0,1]]); q=(P[I[m]].reshape(-1,3)-c)@R.T; L.append((I[m],R,np.array(ort)-R@c+[0,-np.quantile(q[:,1],.12),0]))
    V=[];M=[];X=[];J=[];o=0
    for t,R,d in L: u,i=np.unique(t,return_inverse=True); V.append(P[u]@R.T+d); M.append(N[u]@R.T); X.append(U[u]); J.append(i.reshape(-1,3)+o); o+=len(u)
    V=np.concatenate(V); g=float(np.abs(V).max()); e=lambda a:base64.b64encode(a.tobytes()).decode(); assert o<65536
    return {'g':'elf1','fest':g,'p':e(np.round(V/g*32767).astype('<i2')),'n':e(np.round(np.concatenate(M)*127).astype(np.int8)),'uv':e(np.concatenate(X)),'i':e(np.concatenate(J).astype('<u2'))}
def texturen():
    from leaves import leaf
    # Rinde: helle, gemalte Grundflaeche, dunkle Querstriche, abgeloeste Stellen, gruenlicher Fuss kommt aus dem Shader
    n=1024; S=(n,n); r=np.random.default_rng(8); n1=fbm(S,(3,3),5,81); n2=fbm(S,(3,22),5,82); C=pal3(np.clip(.52+n1*.45+n2*.35,0,1),['#8f8478','#b9aea0','#d3cabd','#e6dfd3']); z=platten.spur('fels',2.4,n/2.4,.5,.11)[:n,:n]; z=cv2.resize(z,(n,n)); C=C*np.exp(z*1.0); H=(n2*.25+z.mean(-1)*.8).astype(np.float32); M=np.zeros((n,n),np.float32)
    for k in range(330):
        x,y=r.uniform(0,n,2); l=r.lognormal(3.3,.7); h=r.uniform(1.5,5)*(1+l/130)
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if -200<x+ox<n+200 and -60<y+oy<n+60: cv2.ellipse(M,(int(x+ox),int(y+oy)),(int(l),max(1,int(h))),r.uniform(-4,4),0,360,float(r.uniform(.5,1)),-1,cv2.LINE_AA)
    M=np.clip(cv2.GaussianBlur(M,(0,0),1.2)*(1+n2*.8),0,1); C=C+(hexc('2c2522')-C)*(M*.88)[...,None]; ab=sm(.30,.42,fbm(S,(5,9),5,83)); C=C+(hexc('8a5a3a')-C)*(ab*.62)[...,None]; li=np.clip(ab-np.roll(ab,3,0),0,1); C=C+(hexc('f2ebdd')-C)*(li*.8)[...,None]; H=H-M*.9-ab*.5
    gx=cv2.Sobel(H.astype(np.float32),5,1,0)*1.0; gy=cv2.Sobel(H.astype(np.float32),5,0,1)*1.0; N=np.stack([-gx,gy,np.ones_like(H)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    for a,k in((C,'birke_c'),(N*.5+.5,'birke_n')): cv2.imwrite(W+k+'.webp',(np.clip(a,0,1)*255).astype(np.uint8)[...,::-1],[64,86])
    y,x=np.mgrid[0:256,0:256]/256-.5; d=np.hypot(x,y)*(1+.05*np.sin(3*np.arctan2(y,x))); q=pal3(np.clip(.62+.30*np.sin(d*150+fbm((256,256),(5,5),3,5)*1.5)-d*.6,0,1),['#6d4e34','#a27c55','#c9a878','#dcc39a']); cv2.imwrite(W+'schnitt.webp',(np.clip(q,0,1)*255).astype(np.uint8)[...,::-1],[64,86])
    # Kupferlaub: einzelne gemalte Blaetter mit Rippe, hell und dunkel gemischt
    SS=2; Q=1024; im=np.zeros((Q*SS,Q*SS,3),np.float32); al=np.zeros((Q*SS,Q*SS),np.uint8); cols=['#4a2516','#74361c','#98502a','#b86b3a','#cf8a55']
    for i in range(150):
        rr=.40*Q*r.random()**.55; a=r.uniform(0,2*pi); x=Q/2+np.cos(a)*rr; y=Q/2+np.sin(a)*rr; aa=a+r.normal(0,.6); L=r.uniform(95,145); leaf(im,al,x-np.cos(aa)*L*.5,y-np.sin(aa)*L*.5,aa,L,r.uniform(26,36),hexc(cols[min(4,int(i/150*3.4+r.random()*1.6))])[::-1],r)
    f=cv2.resize(im,(Q,Q),interpolation=3); A=cv2.resize(al,(Q,Q),interpolation=3); g=cv2.GaussianBlur(f*(A[...,None]/255.),(0,0),9); w=cv2.GaussianBlur(A/255.,(0,0),9)[...,None]; f=np.where(A[...,None]>120,f,g/np.maximum(w,.02)); z=cv2.resize(platten.spur('holz',2.4,Q/2.4,.4,.10)[:Q,:Q],(Q,Q)); f=f*np.exp(z*.9); cv2.imwrite(W+'kupfer.webp',np.dstack([np.clip(f,0,1)*255,A]).astype(np.uint8),[64,88])
if __name__=='__main__':
    if 'texturen' in sys.argv: texturen()
    schreiben('elfen',teile_elfen(),bauten_elfen()); f=W+'bau_elfen.json'; J=json.load(open(f))
    for n in(1,2,3): J['teile'][f'Kaserne{n}']=kaserne(n); J['bauten'][f'halle{n}']={f'Kaserne{n}':base64.b64encode(np.eye(4,dtype=np.float32)[:3].tobytes()).decode()}
    J['teile']['KaserneR']=kaserne_ruine(); J['bauten']['ruine']={'KaserneR':base64.b64encode(np.eye(4,dtype=np.float32)[:3].tobytes()).decode()}
    json.dump(J,open(f,'w')); print(os.path.getsize(f)//1000,'kB')
