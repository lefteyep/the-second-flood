"""colours of the harpoon shooter: from his painted sheets when all of them are in BLATT_DIR, otherwise from the painted soldier"""
import os; os.environ.update(FIG='harp',PKO='/root/w/roh_h.pkl'); D=os.environ.setdefault('BLATT_DIR','/root/w/bl_h')
import pickle,harpun,maler_t,time
t=time.time(); P=harpun.load()
if all(os.path.exists(f'{D}/{s}-gemalt.png') for s,_ in maler_t.SHEETS): maler_t.paint(P)
else: import spender; from sd import K; spender.light(spender.paint(P,lambda v:harpun.unw(v/K)*K),'/root/w/roh_h.pkl')
pickle.dump(P,open('/root/w/painted_h.pkl','wb'),4); print('painted',round(time.time()-t))
