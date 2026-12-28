"""werfer09.py: axe thrower after Gemini's review: torn hood cape with long points instead of the smooth shawl, duller olive skin, darker iron, mane as locks. painted_w8.pkl -> painted_w9.pkl
python werfer09.py cape (shape) ; python werfer09.py (colours)"""
import pickle,inspect,sys,os,numpy as np,werfer as w; from werfer import *; from scipy.spatial import cKDTree
def quelle():
    s=inspect.getsource(w.cape_sd).replace('def cape_sd','def cape9_sd')
    def r(a,b):
        nonlocal s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    r('np.minimum(b.d,42),2.)','np.minimum(b.d,42),5.)'); r('r=lambda c:np.abs(np.sin(c*np.pi/2))**.62*2-1.25','r=lambda c:np.exp(-((((c+1)%2)-1)/.32)**2)-.25'); r('c1=a1*9+w; c2=a2*7+w*1.3','c1=a1*5+w; c2=a2*5+w*1.3'); r('am*6.*','am*7.5*')
    r('+18*sst(105,140,ay)-layer','+18*sst(105,140,ay)+34-layer'); r('np.linspace(-2.9,2.9,17)','np.linspace(-3.02,3.02,29)'); r('hh=rg.uniform(35,90); wd=rg.uniform(4,9)','hh=rg.uniform(60,165); wd=rg.uniform(6,13)'); r('(q-.9)*18-16','(q-1.12)*18-16'); r('if abs(c0)<.4: continue','if abs(c0)<.25: continue'); return s
exec(quelle(),globals()); V9=float(os.environ.get('V','1.35'))
if sys.argv[1:]==['cape']:
    P=[cape9_sd(V9*(.8 if not l else .85),l).mesh('cape','chest',RED,1,400,rough=.92,team=1.) for l in(0,1)]; pickle.dump(P,open('/root/w/cape9.pkl','wb'),4); print([len(p.v) for p in P]); sys.exit()
from umhang2 import cav; import neukopf
P=pickle.load(open('/root/w/painted_w8.pkl','rb')); OUT=[p for p in P if p.name not in('cape','mane')]
for p in pickle.load(open('/root/w/cape9.pkl','rb')):
    q=p.v/K; n=np.nan_to_num(p.normals()); x,y,z=q.T; N=lambda f,s,k=(1,1,1):noise(q*np.array(k),f,s); c=np.clip(cav(p.v,n)/3.2,-1.4,1.4); a=np.arctan2(y,x+5)*95; st=noise(np.stack([a,np.hypot(y,x+5)*.1-z*.1,0*x],-1),.16,71)+.6*noise(np.stack([a,np.hypot(y,x+5)*.1-z*.1,0*x],-1),.42,72); b=np.round((np.arctan2(y,x+5)+np.pi)*22).astype(int); lo=np.full(b.max()+1,1e9); np.minimum.at(lo,b,z); ed=z-lo[b]
    g=.27*np.exp(-.62*c+.42*np.clip(st,-1.6,1.1))*(1+.16*N(.05,5)+.12*N(.22,6))*(1-.28*np.clip(N(.022,8)*1.4-.15,0,1))*(1+.10*N(.40,13,(.12,.12,1)))*(1+.18*np.sign(np.sin(z*1.1))*np.sign(np.sin((x+y)*1.1)))*(1-.35*np.clip((55-ed)/55,0,1)); p.v=p.v+n*(np.clip(st,-1.4,1.)*.9*K)[:,None]
    p.col=np.repeat(np.clip(g,.03,.6)[:,None],3,1); p.team=np.ones(len(x)); p.rough=np.full(len(x),.88); p.metal=0*x; p.torn=True; OUT.append(p)
for p in OUT:
    if p.name in('body','arm','head'):      # dull olive as painted: less yellow-green, a little darker where it is brightest
        m=p.col.mean(1,keepdims=True); l=np.clip(p.col[:,1]/np.median(p.col[:,1]),.2,3)[:,None]; k=np.clip((p.col[:,1]-p.col[:,0]*.75)/np.maximum(p.col[:,1],1e-4)*4,0,1)[:,None]; o=m+(p.col-m)*.72; o=o*np.array([1.06,.97,1.02])*l**-.22*.88; p.col=p.col*(1-k)+o*k; p.rough=np.clip(np.asarray(p.rough)+.08,0,.85)
    if p.name in('schiene','axtkopf','faecher','chain'):
        y=p.col.mean(1); g=np.median(y); h=np.clip((y-.16)/.2,0,1)*(p.name=='axtkopf'); f=np.where(p.name=='chain',.6,.030/g)*(1-h)+h*.75; p.col=p.col*f[:,None]; p.rough=np.maximum(np.asarray(p.rough)*np.ones(len(y)),.84-.32*h); p.metal=np.asarray(p.metal)*np.ones(len(y))*.8
old=[p for p in P if p.name=='mane']
for b,ng,ns,rs,sd in(('head',90,(520,560,220),(4.6,3.,1.6),300),('chest',90,(560,600,220),(4.6,3.,1.6),320),('neck',60,(260,300,110),(4.4,2.9,1.6),340)):
    for q in neukopf.ruecken([p for p in old if str(p.bone)==b],b,ng,ns,rs,(1.,1.3),sd): q.col=np.array([.022,.016,.012])*(q.col.mean(1)/np.median(q.col.mean(1)))[:,None]; OUT.append(q)
pickle.dump(OUT,open('/root/w/painted_w9.pkl','wb'),4)
from flat import *
def bild(P): s,c=scene(P,team=(.17,.022,.02)); return [shot(s,c,(np.cos(np.radians(y))*np.cos(np.radians(e)),np.sin(np.radians(y))*np.cos(np.radians(e)),np.sin(np.radians(e))),(20,0,360),700,860,.8) for y,e in((0,0),(90,0),(180,0),(25,45))]
im=Image.new('RGB',(2240,1376),(118,)*3)
for r,A_ in enumerate((P,OUT)): [im.paste(q,(560*i,688*r),q) for i,q in enumerate(bild(A_))]
im.save('/root/w/w9.jpg',quality=92)
