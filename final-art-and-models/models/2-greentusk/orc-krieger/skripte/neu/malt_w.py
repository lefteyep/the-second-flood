"""axe thrower: lay the four painted sheets onto the frozen shape, tune the colours, save /root/w/painted_w.pkl"""
import os; os.environ['BLATT_DIR']='/root/w/bw'
import maler,pickle,copy,numpy as np,werfer_frozen as w,feinschliff
maler.SHEETS=(('blatt1-koerper',1.),('blatt3-schraeg-von-oben',.7),('blatt2-axt-traeger',4.),('blatt4-kopf',5.)); og=maler.group
maler.group=lambda P,l:[p for p in P if p.name=='faecher'] if l.startswith('traeger') else og(P,l)
maler.KIND.update(faecher='eisen',axtkopf='eisen',schiene='eisen',stiel='holz',band='eisen',stud='eisen')
P=sum((pickle.load(open(f'werfer_frozen/{k}.pkl','rb')) for k in w.GROUPS),[]); maler.paint(P)
for p in P:
    if p.name in('axtkopf','stiel','wrap') and str(p.bone)=='chest':
        q=[x for x in P if x.name==p.name and str(x.bone)=='itemR'][0]; assert len(q.v)==len(p.v)
        for a in('col','rough','metal','team'):
            if isinstance(getattr(q,a,None),np.ndarray): setattr(p,a,getattr(q,a).copy())
    if p.name in('tusk','tooth','band'): p.neu=True
    if p.name=='band': p.metal=0*p.metal+.45
pickle.dump(P,open('/root/w/painted_w_roh.pkl','wb'),4)
P=feinschliff.tuch(feinschliff.farben(feinschliff.umhang(P),.66)); pickle.dump(P,open('/root/w/painted_w.pkl','wb'),4); print('done')
