# all movements in two halves, joined: bash alle.sh
cd /root/v/anim/un; export OMP_NUM_THREADS=1 FIG=varga
A="idle idle2 idle3 ready ready2 ready3 walk walk2 run run2 attack attack2 attack3 attack4 attack5 attack6 hit1 hit2 hithard block1 block2 cast castw ult victory victory2 awe panic brace swept swept2"
[ "$1" != tot ] && python3 varga.py $A > a.log 2>&1 || { tail -5 a.log; exit 1; }; [ "$1" != a ] && SUF=_t python3 varga.py death death2 death3 > t.log 2>&1
python3 - <<'P'
import json,os,numpy as np
o=[];a=None;at=0;D='out/varga'
for s in('','_t'):
    if not os.path.exists(D+s+'.json'): continue
    j=json.load(open(D+s+'.json')); b=np.fromfile(D+s+'.bin','<f4').reshape(-1,j['joints'],12)
    for c in j['clips']: c=dict(c); o.append(b[c['start']:c['start']+c['frames']]); c['start']=at; at+=c['frames']; a=a or {**j,'clips':[]}; a['clips'].append(c)
np.concatenate(o).tofile('out/alle.bin'); json.dump(a,open('out/alle.json','w'),indent=1); print(at,'pictures',len(a['clips']),'clips')
P
