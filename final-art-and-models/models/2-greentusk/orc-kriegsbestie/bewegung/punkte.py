"""punkte.py NAME SC clip:frac,frac[:yaw:pitch] ... -> /tmp/p.jpg : quick point pictures of the skinned full model"""
import sys, json, pickle, numpy as np, cv2; sys.path.insert(0, '/root/w/o')
nm, SC = sys.argv[1], float(sys.argv[2]); D = pickle.load(open(f'/root/w/o/{nm}.pkl', 'rb')); V=[];C=[];J=[];W=[]
rng=np.random.default_rng(1)
for m in D['m']:
    k=min(len(m.v), 26000 if m.name in('body','cloth','haut','rkopf','shawl','plate','kette','horn','klinge','schaft') else 3000)
    if m.kind=='fur': continue
    i=rng.choice(len(m.v),k,False); V.append(m.v[i]);C.append(m.c[i]);J.append(m.J[i]);W.append(m.W[i]/m.W[i].sum(1,keepdims=True))
V,C,J,W=map(np.concatenate,(V,C,J,W)); js=json.load(open(f'/root/w/anim/out/{nm}.json')); nb=js['joints']; B=np.fromfile(f'/root/w/anim/out/{nm}.bin','<f4').reshape(-1,nb,3,4).astype(float); B[...,3]/=SC; G=np.array([[0,1,0],[0,0,1],[1,0,0.]]); R=G.T@B[...,:3]@G; T=B[...,3]@G; rows=[]
for a in sys.argv[3:]:
    q=a.split(':'); c=[x for x in js['clips'] if x['name']==q[0]][0]; yaw,pit=[np.radians(float(x)) for x in (q[2:4] if len(q)>3 else (90,8))]; row=[]
    for t in q[1].split(','):
        f=c['start']+int(round(float(t)*(c['frames']-1))); P=sum((np.einsum('vij,vj->vi',R[f][J[:,k]],V)+T[f][J[:,k]])*W[:,k:k+1] for k in range(3))
        x=np.cos(yaw)*P[:,1]-np.sin(yaw)*P[:,0]; d=np.cos(yaw)*P[:,0]+np.sin(yaw)*P[:,1]; x=np.cos(yaw)*P[:,0]*0+(-np.sin(yaw)*P[:,0]+np.cos(yaw)*P[:,1]); y=P[:,2]*np.cos(pit)-d*np.sin(pit); z=d*np.cos(pit)+P[:,2]*np.sin(pit); s=74; H,L=430,460; X=(L/2+x*s).astype(int); Y=(H-60-y*s).astype(int); im=np.full((H,L,3),.55,'f'); cv2.line(im,(0,H-60),(L,H-60),(.3,.3,.3),1); o=np.argsort(z); ok=(X[o]>1)&(X[o]<L-2)&(Y[o]>1)&(Y[o]<H-2); o=o[ok]
        for dx in (0,1):
            for dy in (0,1): im[Y[o]+dy,X[o]+dx]=C[o][:,::-1]*(.55+.45*((z[o]-z.min())/np.ptp(z)))[:,None]
        im=np.ascontiguousarray((im*255).clip(0,255).astype('u1')); cv2.putText(im,f'{q[0]} {t}',(6,16),0,.5,(255,255,255),1); row.append(im)
    rows.append(np.hstack(row))
w=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in rows]; cv2.imwrite('/tmp/p.jpg',np.vstack(rows))
