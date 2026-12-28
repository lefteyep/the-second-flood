"""python skripte/arm_offen.py ALT.json NEU.json [Unterarm=20] [Oberarm=12] [Klaue=68] : oeffnet Selkas linken Arm in allen ruhigen Bewegungen nach aussen, damit die Klaue frei vor dem Boden steht (Wunsch Paulo 24.12.).
Oberarm hebt sich ab, der aufrechte Unterarm neigt sich nach aussen, der haengende Aermel bleibt senkrecht. Nur an der Schulter gedreht wanderte die Hand zum Kopf hin."""
import sys,json,numpy as np
a,n=sys.argv[1:3];u,o,kl=[float(x) for x in (sys.argv[3:]+['20','12','68'][len(sys.argv)-3:])];d=json.load(open(a));assert not d.get('armOffen'),'Arm ist schon geoeffnet'
A=np.fromfile(a[:-4]+'bin','<f4').reshape(-1,27,3,4).copy();I=d['names'].index;S,E=np.array([.205,1.975,-.045,1]),np.array([.340,1.625,-.010,1])   # glTF-Achsen: links, oben, vorn
def dreh(f,T,g,q):                       # um die Achse nach vorn (Brust), Punkt q im Oberarm; plus = Ellbogen nach aussen
    g=np.radians(g);C=A[f,I('chest'),:,:3];R=C@np.array([[np.cos(g),-np.sin(g),0],[np.sin(g),np.cos(g),0],[0,0,1]])@C.T;p=A[f,I('armL')]@q;T=[I(k) for k in T];A[f,T,:,3]=(A[f,T,:,3]-p)@R.T+p;A[f,T,:,:3]=R@A[f,T,:,:3]
def klaue(f,g):                           # Hand am Handgelenk nach vorn unten beugen: aufrecht liest sie sich aus der Spielkamera als offene Hand
    g=np.radians(g);W=np.array([.463,1.915,.066]);L=np.array([[1,0,0],[0,np.cos(g),-np.sin(g)],[0,np.sin(g),np.cos(g)]]);h=I('handL');M=A[f,h].copy();A[f,h,:,:3]=M[:,:3]@L;A[f,h,:,3]=M[:,:3]@(W-L@W)+M[:,3]
for c in d['clips']:
    if c['name'].rstrip('0123456789') not in('idle','ready','walk','run'): continue
    for f in range(c['start'],c['start']+c['frames']):
        dreh(f,['armL','foreL','handL','itemL','sleeveL'],o,S);dreh(f,['foreL','handL','itemL'],-o-u,E);dreh(f,['sleeveL'],-o,E);klaue(f,kl)
d['armOffen']=[u,o,kl];json.dump(d,open(n,'w'));A.astype('<f4').tofile(n[:-4]+'bin')
