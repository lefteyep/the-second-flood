"""Joint weights for the ox (36 joints: the 35 of the four-legged skeleton and sattel). Points in the rest pose, metres."""
from base import *
import skin as sk
from skin import hp
NAMES='root hips spine chest head jaw sailA sailB flapL flapR armL foreL pawL bladeL thighL shinL hockL armR foreR pawR bladeR thighR shinR hockR neck1 neck2 toesFL toesFR toesHL toesHR tail1 tail2 earL earR mouth sattel'.split(); I=NAMES.index
def torso(P):
    x,z=P[:,0],P[:,2]; k=np.array([-.72,-.28,.30,.66,.84,1.02]); n=['hips','spine','chest','neck1','neck2','head']; W=np.zeros((len(P),len(NAMES))); xs=np.where(z<1.0,np.minimum(x,.45),x); xs=np.where((z>=1.0)&(z<1.25),np.minimum(x,.45+(z-1.0)*2.6),xs)
    for i in range(len(k)):
        a=np.ones(len(P)) if i==0 else st(k[i-1],k[i],xs); b=np.ones(len(P)) if i==len(k)-1 else 1-st(k[i],k[i+1],xs); W[:,I(n[i])]=np.minimum(a,b)
    return W
def cloth(P):
    W=torso(P); x,y,z=P.T; r=st(-.85,-1.10,x)*st(1.30,.85,z)*.85; W*=(1-r)[:,None]; W[:,I('sailB')]=r; s=st(1.25,.80,z)*st(-1.02,-.80,x)*.8
    for n,g in (('flapL',1),('flapR',-1)): q=s*(y*g>0); W*=(1-q)[:,None]; W[:,I(n)]+=q
    return W
def head(P):
    W=np.zeros((len(P),len(NAMES))); m=P-hp(.590,0,-.030); j=st(-.046,-.064,m[:,2]+.10*np.minimum(m[:,0]+.06,0))*st(-.20,-.05,m[:,0]); W[:,I('jaw')]=j; W[:,I('head')]=1-j; return W
def leg(P,k,s):
    z=P[:,2]; W=np.zeros((len(P),len(NAMES))); N=['blade'+s,'arm'+s,'fore'+s,'paw'+s,'toesF'+s] if k=='F' else ['hips','thigh'+s,'shin'+s,'hock'+s,'toesH'+s]
    c=[(.93,.70),(.49,.35),(.20,.12),(.085,.045)] if k=='F' else [(1.06,.90),(.76,.62),(.50,.36),(.13,.07)]
    r=1.
    for n,(a,b) in zip(N,c): t=st(a,b,z); W[:,I(n)]=r*(1-t); r=r*t
    W[:,I(N[-1])]=r; return W
PEN=np.zeros((0,3))     # where the streamers are tied
def weigh(P,b):
    if b=='sailA': W=np.zeros((len(P),len(NAMES))); a=st(.02,.55,cKDTree(PEN).query(P)[0]); W[:,I('sailA')]=a; W[:,I('sattel')]=1-a; return W
    if b=='torso': return torso(P)
    if b=='cloth': return cloth(P)
    if b=='headjaw': return head(P)
    if b[:3]=='leg': return leg(P,b[3],b[4])
    W=np.zeros((len(P),len(NAMES))); W[:,I(b)]=1; return W
def top3(W): j=np.argsort(-W,1)[:,:3]; w=np.take_along_axis(W,j,1); w=np.where(w<.01,0,w); w/=w.sum(1,keepdims=True); return np.where(w>0,j,0),w
