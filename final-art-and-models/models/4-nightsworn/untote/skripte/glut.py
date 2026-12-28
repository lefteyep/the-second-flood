"""python glut.py <Figur> <Teil=Faktor> ... : Leuchten einzelner Teile in T_<Figur>_O.png (Alpha) aendern, immer vom ungemalten Stand in spiel/roh/ aus. Teile nach Namensanfang."""
import sys,os,numpy as np
from PIL import Image
B=os.path.expanduser('~/un');n=sys.argv[1];z=np.load(f'{B}/cache/{n}_teile.npz');J,tt,na=z['J'],z['tt'],[str(s) for s in z['namen']]
p=f'{B}/spiel/T_{n}_O.png';o=np.asarray(Image.open(p)).copy();r=np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_O.png'))[...,3].reshape(-1).astype(float);a=r.copy()
for s in sys.argv[2:]:
    k,f=s.split('=');i=[j for j,x in enumerate(na) if x.startswith(k)];m=np.isin(tt,i);a[J[m]]=r[J[m]]*float(f);print(k,[na[j] for j in i],'vorher',r[J[m]].mean().round(1),'nachher',a[J[m]].mean().round(1))
o[...,3]=np.clip(a,0,255).reshape(o.shape[:2]);Image.fromarray(o).save(p)
