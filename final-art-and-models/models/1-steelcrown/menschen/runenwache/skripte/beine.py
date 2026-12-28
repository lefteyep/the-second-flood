"""beine.py <in.fig> <out.fig> <gelenke/fig json> : legs hidden under a long coat become slimmer above the boots, so that knees stop pushing through the feathers"""
import sys,json,numpy as np,figio
a,b,f=sys.argv[1:4]; g=figio.read(a); h=json.load(open(f))['heads']; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for l,d in enumerate(g['L']):
    V=d['V']; j=d['J'][np.arange(len(V)),d['W'].argmax(1)].astype(int); mv=0
    for t,s,fo in ((14,15,16),(21,22,23)):
        T,S,F=(np.array(h[k],float) for k in (t,s,fo)); i=np.flatnonzero(np.isin(j,[t,s])); p=V[i]; ax=np.where(p[:,2:3]>S[2],S+(T-S)*np.clip((p[:,2:3]-S[2])/(T[2]-S[2]),0,1),F+(S-F)*np.clip((p[:,2:3]-F[2])/(S[2]-F[2]),0,1)); r=np.linalg.norm((p-ax)[:,:2],axis=1); k=(r<.125)*sm(.36,.46,p[:,2])*(1-sm(.80,.92,p[:,2])); V[i]=p+(ax-p)*np.array([1,1,0])*(.55*k)[:,None]; mv+=(k>.5).sum()
    print(l,'points moved',mv)
figio.write(b,g)
