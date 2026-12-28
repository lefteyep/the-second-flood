from fit3v import *
import sys
C=contour('y6_s_ref.png',110,1390,(440,570),25); P={263:(464,586),291:(365,1139),4:(74,893),0:(194,1074),17:(215,1183),152:(375,1432),358:(280,920)}
fit3v('y6',[('y6',float(sys.argv[1]),1.,.5,0.)],'y6_s',float(sys.argv[2]),C,P,lam_id=.10,lam_ex=4,nfev=150,maxid=2.4)
import shutil; shutil.copy('y6_y6_fit.npz','y6_fit.npz'); refine('y6',sym=.6,smooth=1.5)
q=dict(np.load('y6_s_fit.npz')); q['v']=np.load('y6_fit.npz')['v']; np.savez('y6_s_fit.npz',**q)
