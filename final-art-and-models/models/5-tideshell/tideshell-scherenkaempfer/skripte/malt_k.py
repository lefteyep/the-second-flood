"""colours of the claw fighter: from his painted sheets when all of them are in BLATT_DIR, otherwise from the painted soldier and the close-up of his sheet"""
import os; os.environ.update(FIG='kralle',PKO='/root/w/roh_k.pkl'); D=os.environ.setdefault('BLATT_DIR','/root/w/bl_k')
import pickle,kralle,maler_t,time
t=time.time(); P=kralle.load()
if all(os.path.exists(f'{D}/{s}-gemalt.png') for s,_ in maler_t.SHEETS): maler_t.paint(P)
else: import spender; spender.light(spender.paint(P),'/root/w/roh_k.pkl')
pickle.dump(P,open('/root/w/painted_k.pkl','wb'),4); print('painted',round(time.time()-t))
