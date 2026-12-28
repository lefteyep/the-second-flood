import json,numpy as np
J=json.load(open('out/halb.json'));Q=np.fromfile('out/halb.bin','<f4').reshape(-1,24,3,4);F=json.load(open('fig_halb.json'));h=np.array(F['heads']);b=np.array(F['blade']);e=np.array(F['axe']);g=h[20]
pt=lambda c,j,p:(np.einsum('nij,j->ni',Q[c['start']:c['start']+c['frames'],j,:,:3],p[[1,2,0]])+Q[c['start']:c['start']+c['frames'],j,:,3])[:,[2,0,1]]
print(len(Q),np.isfinite(Q).all())
for c in J['clips']:
    n=c['frames'];A=Q[c['start']:c['start']+n];tip=pt(c,20,g+b*1.35);butt=pt(c,20,g-b*.8);ax=pt(c,20,g+b*1.06+e*.15);ed=ax-pt(c,20,g+b*1.06);lh=pt(c,13,h[13]);
    d=tip-butt;d/=np.linalg.norm(d,axis=1)[:,None];o=lambda x:np.linalg.norm((x-butt)-((x-butt)*d).sum(1)[:,None]*d,axis=1);l=o(lh);r=o(pt(c,19,g))
    s=f"{c['name']:9}{n:4} loop {abs(A[0]-A[-1]).max():.3f} left off {np.median(l):.3f}/{l.max():.2f} right {r.max():.3f} low tip {tip[:,2].min():.2f} axe {ax[:,2].min():.2f} butt {butt[:,2].min():.2f}"
    if 'hit' in c: i=round(c['hit']*(n-1));v=ax[i]-ax[i-1];s+=f" reach {tip[i,0]:.2f} z {tip[i,2]:.2f} edge·v {(ed[i]@v)/np.linalg.norm(ed[i])/np.linalg.norm(v):.2f} {np.linalg.norm(v)*30:.0f} m/s"
    print(s)
