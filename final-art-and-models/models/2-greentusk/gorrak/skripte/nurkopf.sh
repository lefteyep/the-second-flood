# only the head parts through malt_g, for quick looks
cd ~/g; python3 - <<'P'
import pickle; P=pickle.load(open('/root/w/painted_g_roh3.pkl','rb')); own=sum((pickle.load(open(f'gorrak_frozen/{k}.pkl','rb')) for k in __import__('gorrak').GROUPS),[]); ix=[i for i,p in enumerate(P) if str(p.bone) in('head','jaw')]
pickle.dump([P[i] for i in ix],open('/root/w/kopf_roh.pkl','wb'),4); pickle.dump([own[i] for i in ix],open('/root/w/kopf_own.pkl','wb'),4)
P
OWN=/root/w/kopf_own.pkl OUT=/root/w/kopf.pkl NOCAPE=1 ROH=/root/w/kopf_roh.pkl HAUT=.95 python3 malt_g.py | tail -1
