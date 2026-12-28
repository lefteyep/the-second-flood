"""python3 rippen.py : the hyena warrior's three chest tusks lie side by side like fingers. Turns the middle one against the others and makes them unequal (new shape only, colours travel along).
Runs kopfform.py itself (which repaints the ears: copy the painted texture in afterwards), before zotteln.py; writes DunefangWarrior_P0form.npy and _N0.npy."""
import numpy as np,fig2glb as f2,kopfform as k; from scipy.spatial import cKDTree
name='DunefangWarrior'; OUT=k.OUT; k.main(name,'game_hy')      # always starts from the freshly made head shape, so running it twice changes nothing
import game_hy as g; Q=np.load(f'{OUT}/{name}_P0form.npy')/100*[1,-1,1]; N=np.load(f'{OUT}/{name}_N0.npy')*[1,-1,1]; P=np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1]; L,_=f2.read(f'{OUT}/{name}.fig',0); ce=L['F'].reshape(-1)
R=[p.v for p in g.teile()[1] if p.name=='rippe']
for i,(v,soll,um,gr,dy,dz) in enumerate(zip(R,(30,6,-14),(0,180,0),(1.0,.92,.62),(.030,-.030,.035),(.010,.002,.002))):      # wanted tilt, tip on the other side, size, shift
    dd,_=cKDTree(v).query(P,distance_upper_bound=.01,workers=-1); m=dd<.003; c=Q[m].mean(0); l=Q[m]-c; u=np.linalg.svd(l[::5]-l[::5].mean(0),full_matrices=False)[2][0]; w=np.degrees(np.arctan2(u[2],u[1])); w=(w+90)%180-90; a=np.radians(um+soll-w); print(i,'points',int(m.sum()),'tilt',round(float(w)),'length',round(float(np.ptp(l@u)),3))
    M=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Q[m]=c+(l*gr)@M.T+[-.012*(1-gr)-2.*dy*dy,dy,dz]; h=m[ce]; N[h]=N[h]@M.T
np.save(f'{OUT}/{name}_P0form.npy',Q*[1,-1,1]*100); np.save(f'{OUT}/{name}_N0.npy',N*[1,-1,1])
