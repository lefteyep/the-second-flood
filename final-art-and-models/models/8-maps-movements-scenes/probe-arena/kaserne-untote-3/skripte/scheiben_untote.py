"""Leuchtende Fensterscheiben für die Nightsworn-Kaserne Stufe 3 (warmes Kerzenlicht von innen): eine Scheibe, vielfach gesetzt. Lagen aus haus_untot.py. python3 scheiben_untote.py <bau_untote.json>"""
import sys,json,base64,numpy as np
F=sys.argv[1]; e=lambda a:base64.b64encode(a.tobytes()).decode(); d=json.load(open(F))
FW,FH=.66,1.55; w,h=FW/2,FH/2; V=np.array([(0,0),(-w*.62,h),(-w,h-FH*.30),(-w*.55,-h),(w*.55,-h),(w,h-FH*.30),(w*.62,h)],float); P=[];I=[]
for i in range(1,7): I+=[0,i,i%6+1]
P=np.c_[V,np.zeros(7)]
d['teile']['Scheibe']={'g':'licht','fest':1.0,'p':e(np.round(P*32767).astype('<i2')),'n':e(np.tile(np.array([0,0,127],np.int8),(7,1))),'uv':e(np.round((V/[FW,FH]+.5)*65535).astype('<u2')),'i':e(np.array(I,'<u2'))}
C=np.array([(2.9,-1.75),(2.9,1.75),(1.1,2.65),(-3.7,1.45),(-3.7,-1.45),(1.1,-2.65)])
def einzug(p,q):
    n=len(p); L=[]
    for i in range(n): a,b=p[i],p[(i+1)%n]; t=(b-a)/np.linalg.norm(b-a); L.append((a+np.array((-t[1],t[0]))*q,t))
    return np.array([L[i-1][0]+L[i-1][1]*np.linalg.solve(np.stack([L[i-1][1],-L[i][1]],-1),L[i][0]-L[i-1][0])[0] for i in range(n)])
RM=einzug(C,.70); S=[]
def wand(p,i,f,z,s): a,b=p[i],p[(i+1)%6]; t=(b-a)/np.linalg.norm(b-a); S.append((np.array([*(a+(b-a)*f),z]),np.array([*t,0]),s))
for i in(2,4):
    for f in(.235,.755): wand(C,i,f,2.02,1.)
    for f in(.125,.375,.625,.875): wand(RM,i,f,5.52,.74)
S.append((np.array([2.80,0,6.42]),np.array([0,1.,0]),1.42))
M=[]
for o,t,s in S:
    n=np.cross(t,[0,0,1]); o=o-n*.03; Z=lambda v:np.array([v[1],v[2],v[0]])        # Bauplan (x vorn, y quer, z hoch) -> Spiel
    M.append(np.c_[Z(t)*s*1.18,[0,s*1.18,0],Z(n)*1.18,Z(o)*1.18].ravel())
d['bauten']['halle3']={'KaserneU3':d['bauten']['halle3']['KaserneU3'],'Scheibe':e(np.array(M,'<f4'))}; json.dump(d,open(F,'w')); print(len(M),'Scheiben')
