"""blaetter.py shezra|urmok OUTDIR : flat-lit sheets of the finished figure to paint over, straight views without perspective, and a .json with the exact place of every view for laying the paint back"""
import sys,json,pickle,numpy as np; from PIL import Image; from sd import *; from flat import scene,shot
who,out=sys.argv[1:3]; nur=sys.argv[3:]; sh=who=='shezra'; P=pickle.load(open('/root/w/painted_%s.pkl'%who[0],'rb')); GL=('haft','axeblade','axehead'); print(sorted({p.name for p in P}))
glaive=[p for p in P if p.name in GL or (sh and p.name in('wrap','rivet','band') and p.v[:,1].mean()<-.26 and .62<p.v[:,2].mean()<.82)]; ids={id(p) for p in glaive}; body=[p for p in P if id(p) not in ids]
F,L,B,R=(1,0,0),(0,1,0),(-1,0,0),(0,-1,0); T=(.42,.050,.035); W,H=1672,941; S=2
def sheet(parts,name,views):
    if nur and name.split('-')[2] not in nur: return
    s,c=scene(parts,flat=True,team=T); s.cycles.samples=24; im=Image.new('RGB',(W*S,H*S),(119,)*3); ma=Image.new('L',im.size); info=[]; x=0
    for n,d,cen,w,sc in views:
        a=shot(s,c,d,cen,w/sc,H/sc,sc*S); a=a.resize((w*S,H*S)); im.paste(a,(x*S,0),a); ma.paste(a.getchannel('A'),(x*S,0)); info.append(dict(view=n,direction=d,centre_m=[round(float(v)*K,4) for v in cen],pixel_box=[x,0,x+w,H],metres_per_pixel=K/sc)); x+=w
    im.resize((W,H),Image.LANCZOS).save(f'{out}/{name}.png'); ma.resize((W,H),Image.LANCZOS).save(f'{out}/{name}-maske.png'); json.dump(dict(size=[W,H],axes='X forward, Y the figure\'s left, Z up, metres',views=info),open(f'{out}/{name}-kameras.json','w'),indent=1); print(name,x)
if sh:
    q=418; sheet(body,'shezra-1-koerper',[(n,d,(0,0,392),q,1.1) for n,d in(('front',F),('left side',L),('back',B),('right side',R))])
    q=557; sheet(body,'shezra-2-kopf',[(n,d,(-35 if d[1] else 0,0,600),q,2.0) for n,d in(('front',F),('left side',L),('right side',R))])
    q=418; sheet(body,'shezra-3-oben',[(n,(d[0]*.707,d[1]*.707,.707),(0,0,390),q,1.1) for n,d in(('front from above',F),('left side from above',L),('back from above',B),('right side from above',R))])
    c=np.vstack([p.v for p in glaive]); c=(c.min(0)+c.max(0))/2/K; sheet(glaive,'shezra-4-glefe',[('broad side',(0,0,1),c,836,1.35),('other broad side',(0,0,-1),c,836,1.35)])
else:
    q=418; sheet(body,'urmok-1-koerper',[(n,d,(35 if d[1] else 0,0,370),q,.84) for n,d in(('front',F),('left side',L),('back',B),('right side',R))])
    k=[p for p in body if p.bone in('head','jaw') or p.name=='body']
    for i,p in enumerate(k):
        if p.name=='body': p=p.copy(); f=np.asarray(p.f); p.f=f[(p.v[f][...,0]>.26).all(1)]; k[i]=p      # only the throat, or both side views grow together
    q=557; sheet(k,'urmok-2-kopf',[(n,d,(150 if d[1] else 0,0,480),q,2.0) for n,d in(('front',F),('left side',L),('right side',R))])
    q=418; sheet(body,'urmok-3-oben',[(n,(d[0]*.707,d[1]*.707,.707),(30,0,370),q,.80) for n,d in(('front from above',F),('left side from above',L),('back from above',B),('right side from above',R))])
