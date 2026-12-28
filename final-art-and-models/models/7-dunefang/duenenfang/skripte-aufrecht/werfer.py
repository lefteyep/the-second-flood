"""Tusk thrower (sheet 27): body, head and pose of the hyena warrior, bare furred chest with crossed straps, quiver of tusk spears, dark red skirt.
V=1.25 python3 werfer.py [parts]"""
import os,sys,pickle; os.environ.setdefault('FIG','werf')
from fell import *; import hyaene as H0; from tuch import *; from hyaene import J,GRIP,SHAFT,body_sd,head,face,headfur,feet,hands
H0.MANE=hexc('#6a4326'); ROT=hexc('#5c221a')
def keep(P):
    r=ZB-P[:,2]; k=(r<733)&~((r>378)&(r<430)&(np.abs(P[:,1])<100))
    for a_,b_,t0 in((J['foreR'],J['handR'],.16),(J['foreL'],J['handL'],.34)): d=b_-a_; t=(P-a_)@d/(d@d); k&=~((t>t0)&(np.linalg.norm(P-a_-np.clip(t,0,1.2)[:,None]*d,axis=1)<52))
    return k
H0.fur_keep=keep; body=H0.body
def fur(): return H0.fur()
def mane():
    P=H0.mane(); o,up,L,k,c=P[0].tuft; P[0].tuft=(o,up,L*.55,k,H0.MANE); return P
def tail():
    P=H0.tail()
    for p in P: p.col=p.col*A(.46,.44,.50)
    return P
def scarf():
    P=[H0.scarf()[0]]; b=body_sd(2.6,False,34.,False)
    def folds(Y,r,q): yy=Y.ravel(); rr=r.ravel(); c=(yy+(rr-200)*.22)*np.interp(rr,[180,260,420],[.055,.075,.085])+1.3*noise(q,.016,4)+.4*noise(q,.05,5); z=np.clip((rr-190)/60,0,1); return (falte(c*.8)*6.*z*(.8+.6*noise(q,.02,31))+1.4*falte(c*2.1+1)*z).reshape(Y.shape)
    def mask(Y,r,q): hem=np.interp(Y,[-112,-96,-80,-62,-44,-26,-8,14,40],[398,440,408,428,372,350,300,262,232]); w=np.interp(r,[180,215,300,440],[58,86,100,112]); rg=ragged(q,.045,33,17).reshape(Y.shape); rt=np.interp(r,[180,230,300,360,440],[60,40,4,-26,-50]); return np.maximum(np.maximum((r-hem)+rg*1.1,np.maximum(-Y-w,Y-rt)+rg*.6*sst(215,260,r))*.55,(188-r)*.8)
    g=curtain(b,V*.66,-124,70,178,460,-1,9.,lambda Y,r:np.interp(r,[180,215,250,300,450],[60,86,96,98,104]),mask,folds,1.05,3); p=g.mesh('umhang','capeA',GOLD,1,150,rough=.92,team=1.); q=p.v/K; r=ZB-q[:,2]; y=q[:,1]; c=(y-(-(r-200)*.42+22))*.9; wn=noise(q,.05,3)*2; z=H0.zig(r*.85+wn,(c+wn)/12.); p=clothcol(p,9); k_=(z*np.clip(.80+.7*noise(q,.22,9),0,1)*.92*(np.abs(c)<14))[:,None]; p.col=lerp(p.col,hexc('#241a14'),k_); p.team=p.team*(1-k_[:,0]*.92); return P+[p]
def straps():
    g=body_sd(2.6,False,34.,False); P=[]
    for s,k in((1,3),(-1,5)): P+=riemen(g,lambda a,s=s:(lambda c:300-np.where(c>0,128,84)*c)(np.cos(a-s*np.radians(74))),7.+(s<0)*3.4,8.5,'chest',k,cx=0.)
    o=A(150,0,ZB-291)
    for _ in range(80): o=o-A(1,0,0)*max(min(float(g.at(o[None])[0])-13,6),0.)
    for i in range(2): a=np.radians(45+90*i); P.append(leather(ball(o+A(1,0,0),1,'chest',LEA,'riemen',30,0,.62),9)); P.pop()
    P.append(scheibe(o,A(1,0,.1),9.5,'chest',4)); P[-1].name='niete0'; return P
def belt():
    g=body_sd(2.6,False,34.,False); P=[]; row=lambda a:np.interp(np.cos(a),[-1,-.4,.3,1],[384,388,392,396])
    for i,(dr,of,w) in enumerate(((-15,6,7.5),(1,9,9.5),(17,7,7.))): P+=riemen(g,lambda a,dr=dr:row(a)+dr+2*np.sin(a*2+i*1.7),of,w,'hips',20+i,cx=-18.,name='guertel',rivets=(0,14,0)[i])
    f=H0.ring(g,lambda a:397,13,7,(-18,0),-.1,.1)[3]; P.append(scheibe(f+A(3,0,0),A(1,0,.06),19,'hips',14)); return P
def skirt():
    g=body_sd(2.6,False,34.,False); b=body_sd(2.6,False,34.); br=hexc('#3a271e'); S=[]
    for i,(a,w,r1,o,f,c,t) in enumerate(((0.,.34,620,9,10,ROT,1),(.62,.36,492,6,16,ROT,1),(-.62,.36,500,6,16,ROT,1),(1.12,.36,500,9,26,ROT,1),(-1.12,.36,492,9,26,ROT,1),(1.66,.38,508,7,28,ROT,1),(-1.66,.38,512,7,28,ROT,1),(2.24,.36,520,8,24,ROT,1),(-2.24,.36,514,8,24,ROT,1),(2.86,.36,585,7,14,ROT,1),(-2.86,.34,560,8,14,ROT,1),(.34,.22,560,6,10,ROT*.75,0),(-.34,.22,575,6,10,ROT*.75,0))): S.append(fetzen(g,b,a,w,404,r1,o,f,70+i,'skirtF' if abs(a)<1.5 else 'skirtB',c,0.,-18.,hexc('#a8741f') if t else None,point=.25))
    for p in S: p.team[:]=0
    return S
def speer(a,d,ls,lt,bone,seed,bend,r=5.6,name=''):
    """shaft from a along d, bronze sleeve, curved tusk; bend = sideways bow of the tusk"""
    P=[holz(a,a+d*ls,r,bone,seed)]; e=a+d*ls; P.append(ring3([e-d*9,e,e+d*9],r+2.2,bone,seed)); P.append(ring3([a-d*2,a+d*3,a+d*9],r+1.6,bone,seed+1)); P.append(cord(e-d*16,d,r,bone,5,1.5,11,seed)); q=[e+d*5,e+d*(lt*.35)+bend*.04,e+d*(lt*.7)+bend*.42,e+d*lt*.95+bend*1.1]; P.append(tusk(q,r+2.6,bone,170,48,seed+3)); return P
def weapon(): d=SHAFT; return speer(GRIP-d*150,d,262,112,'itemR',3,nrm(np.cross(d,A(0,1,0)))*-32,7.6)
def quiver():
    P=[]; a=pc(872,34,356); b=pc(886,66,214); d=nrm(b-a); X=nrm(np.cross(d,A(1,0,0))); Y=np.cross(d,X); L=np.linalg.norm(b-a); g=S3(np.minimum(a,b)-46,np.maximum(a,b)+46,V*.6,m=7); g.cap(a,b,23,30,1); g.cap(a+d*14,b+d*50,20,27,2,op='-')
    def cut(Q): return np.maximum((Q-b)@d-1,-((Q-a)@d)-6)
    g.cut(cut); g.band(lambda Q:1.7*np.exp(-(((Q-b)@d+6)/4.)**2)+1.7*np.exp(-(((Q-a)@d-5)/4.)**2)+1.1*np.exp(-(((Q-a)@d-L*.62)/3.)**2)-1.6*np.exp(-(((Q-(a+b)/2)@X-3*np.sin((Q-a)@d*.35))/1.6)**2)*(((Q-a)@Y)<0)+1.1*noise(Q,.06,4),9); P.append(leather(g.mesh('koecher','chest',LEA,1,200),33,hexc('#3a241a'),hexc('#7a4a2a'),.9))
    for t,r in((.10,25.5),(.90,31.)): c=a+(b-a)*t; P.append(ring3([c-d*5,c,c+d*5],r,'chest',50+int(t*9),'reif',1.2,False)); P[-1]=rusty(P[-1],51)
    for i,(x,y,tx,ty,l) in enumerate(((-13,3,-.20,.0,72),(-4,-9,-.06,-.04,84),(6,6,.07,.0,78),(15,-3,.22,.0,64))): e=nrm(d+X*tx+Y*ty); s=b-d*60+X*x*.8+Y*y; P+=speer(s,e,64+l*.62,104,'chest',60+i*7,X*(-30)+A(-9,0,0),4.8)
    return P
def wraps():
    P=[p for p in H0.wraps() if p.name=='binde']; return P
GROUPS=dict(body=body,scarf=scarf,straps=straps,belt=belt,skirt=skirt,fur=fur,head=head,face=face,headfur=headfur,mane=mane,tail=tail,feet=feet,hands=hands,wraps=wraps,weapon=weapon,quiver=quiver)
def load(which=None): return [p for k in(which or GROUPS) for p in pickle.load(open(f'cache/werf_{k}.pkl','rb'))]
if __name__=='__main__': baue(sys.modules['__main__'])
