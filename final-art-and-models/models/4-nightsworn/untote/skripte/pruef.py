"""python pruef.py <Figur> <Ansichten,...|leer> [Teile,...]   Umgebung: DETAIL (1 = fein), SPP, FRISCH=1. Rechnet nur geaenderte Teile neu."""
import sys,os,importlib,pickle,time,fcntl
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
name=sys.argv[1];views=[v for v in sys.argv[2].split(',') if v];only=sys.argv[3].split(',') if len(sys.argv)>3 else None
D=os.environ.get('DETAIL','1');B=os.environ.get('UNDIR',os.path.expanduser('~/un'));t=time.time()
def slot(n):   # hoechstens n Rechnungen zugleich, sonst reicht der Speicher nicht
    fs=[open(f'{B}/slot{i}','w') for i in range(n)]
    while 1:
        for f in fs:
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);return f
            except OSError: pass
        time.sleep(.5)
_s=slot(int(os.environ.get('SLOTS','2')));print('Platz nach',round(time.time()-t,1),'s',flush=True);t=time.time()
m=importlib.import_module('fig_'+name);cf=f'{B}/cache/{name}_{D}.pkl';old={}
if os.path.exists(cf): old=pickle.load(open(cf,'rb'))
if only is None and (not old or os.environ.get('FRISCH')): old={}
if only or not old:
    neu=m.parts(only);keys={p[0] for p in neu};old={k:v for k,v in old.items() if k not in keys};old.update({p[0]:p for p in neu});pickle.dump(old,open(cf+'.neu','wb'),protocol=4);os.replace(cf+'.neu',cf)
P=list(old.values());print(len(P),'Teile',sum(len(p[3][1]) for p in P),'Dreiecke',round(time.time()-t,1),'s')
if views:
    import studio;studio.MATS.update(getattr(m,'MATS',{}));K=float(os.environ.get('BILD','.75'));Q=lambda w,h:(int(w*K),int(h*K));studio.scene(P,getattr(m,'H',1.9),os.environ.get('TEAM'))
    if os.environ.get('BLEND'):
        import bpy;bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND'],compress=True)
    fs=[]
    for v in views:
        f=f'{B}/out/{name}_{v}.png';spp=int(os.environ.get('SPP','16'));C=getattr(m,'CLOSE',{})
        if v in C: studio.shot(f,None,m.H,Q(1000,1000),spp,**C[v])
        elif v=='spiel': studio.shot(f,v,m.H,Q(*getattr(m,'FORMAT',(900,1200))),spp,span=m.H*1.25)
        else: studio.shot(f,v,m.H,Q(*getattr(m,'FORMAT',(900,1200))),spp)
        fs.append(f)
    studio.strip(fs,f'{B}/out/{name}{'_'+os.environ['TAG'] if os.environ.get('TAG') else ''}.jpg')
print('fertig',round(time.time()-t,1),'s')
