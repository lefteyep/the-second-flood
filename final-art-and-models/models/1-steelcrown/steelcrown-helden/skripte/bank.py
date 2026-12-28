"""skin a figure with one frame of a movement bank: python3 bank.py tam|orv q clip:frame views  -> o_<view>.png, v.png"""
import sys,os,json,numpy as np,importlib,srig
B=dict(tam='tamrin/tamrin',orv='orvell/orvell')
def mats(k,clip,fr):
    f='/mnt/project-files/footmen/modelle/bewegungen/'+B[k]+'.json'; d=json.load(open(f)); assert d['names']==srig.names(k); nb=d['joints']; c=next(c for c in d['clips'] if c['name']==clip); fr=min(int(fr),c['frames']-1)
    m=np.fromfile(f[:-4]+'bin','<f4',nb*12,offset=(c['start']+fr)*nb*48).reshape(nb,3,4).astype(float); G=np.array([[0,1,0],[0,0,1],[1,0,0.]]); a=np.zeros((nb,3,4)); a[:,:,:3]=G.T@m[:,:,:3]@G; a[:,:,3]=m[:,:,3]@G; return a
def apply(P,k,a):
    for q in P: T=np.einsum('nb,bij->nij',srig.weights(q,k),a); q.v=np.einsum('nij,nj->ni',T[...,:3],q.v)+T[...,3]
    return P
if __name__=='__main__':
    import tv; k,q,cf,vs=sys.argv[1:5]; F=importlib.import_module(k); P=apply(F.make(float(q)),k,mats(k,*cf.split(':'))); tv.V['z']=(130,10,0,108,50,40); tv.V['y']=(-34,50,-15,70,110,150); tv.V['g']=(34,50,0,130,150,150); tv.V['h']=(206,50,0,160,80,80); tv.V['i']=(24,50,0,90,80,80); tv.V['p']=(0,2,0,150,64,118); tv.setup(P); vs=vs.split(',')
    for v in vs: tv.shot(v,float(os.environ.get('S','5')))
    tv.sheet(vs,'/root/w/v.png')
