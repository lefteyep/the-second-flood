import pickle,maler_t
P=pickle.load(open('/root/w/roh.pkl','rb')); maler_t.finish(P); pickle.dump(P,open('/root/w/painted.pkl','wb'),4)
