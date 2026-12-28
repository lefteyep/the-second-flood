import pickle,json,numpy as np
v,f,W,uv,r=pickle.load(open('/root/un/cache/CoffinThrower_spiel.pkl','rb'));W=np.asarray(W,float);print(v.shape,W.shape)
W=W.copy()
if W.shape[1]==26: W[:,20]+=W[:,25];W=W[:,:25]
s=max(1,len(v)//4180);v=v[::s];W=W[::s];o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1)
json.dump(dict(v=np.round(np.c_[v[:,1],v[:,2],v[:,0],o,w],4).tolist()),open('/root/bew/skripte/mesh_cof.json','w'))
