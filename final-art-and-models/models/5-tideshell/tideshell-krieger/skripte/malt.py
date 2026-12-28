import pickle,tide,maler_t,time
t=time.time(); P=tide.load(); maler_t.paint(P); pickle.dump(P,open('/root/w/painted.pkl','wb'),4); print('painted',round(time.time()-t))
