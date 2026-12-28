import sys; from fit2 import *
n=sys.argv[1]; fit(n,(1000,1000),6,lam_id=.12,lam_ex=.8,nid=100,wov=.35); refine(n)
