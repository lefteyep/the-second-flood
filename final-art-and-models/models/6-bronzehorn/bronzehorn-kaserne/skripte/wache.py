"""guards for the gallery: the finished mask warrior (coarse level), standing with the spear, two poses"""
import sys,pickle; sys.path.insert(0,'/root/w/wache/py'); import numpy as np, glbsicht as g
G=g.G('/root/w/wache/w.glb'); R=[]
for c,t in (('idle',.3),('ready',.2)):
    P,N,U,F=G.mesh(2,c,t); P=P[:,[1,2,0]]; print(c,P.min(0).round(2),P.max(0).round(2),len(F)); R.append((P.astype(float),F.astype(int),U.astype(float)))
pickle.dump(R,open('/root/w/bau/wache.pkl','wb'))
