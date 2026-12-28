"""python durch.py [clip ...] : wie weit Beine durch den Rock stechen (mm je Bild), Rock als Zylinderkarte um die Huefte"""
import sys,pickle,numpy as np,pbau as b
K=pickle.load(open('klein.pkl','rb')); M=b.Moves(b.R); from pbau import kit
nm=[(str(q['name']),q) for q in K]; L=[q for n,q in nm if n=='bein']; R=[q for n,q in nm if n in('rock','robe')]
print({n:len([1 for m,_ in nm if m==n]) for n in {m for m,_ in nm}})
cat=lambda Q,k:np.concatenate([q[k] for q in Q]); lv,lw,rv,rw=cat(L,'v'),cat(L,'W'),cat(R,'v'),cat(R,'W')
sk=lambda v,W,A:(lambda T:np.einsum('nij,nj->ni',T[...,:3],v)+T[...,3])(np.einsum('nb,bij->nij',W,A))
def tief(c,t):
    p=M.frame(c,t); A=p.skin(); a,r=sk(lv,lw,A),sk(rv,rw,A); Rh,Th=p.world('hips'); m=(rv[:,2]<b.H0['hips'][2]-.02)
    q=lambda P:((P-Th)@Rh); a,r=q(a),q(r[m]); az=lambda P:((np.degrees(np.arctan2(P[:,1],P[:,0]))+180)//9).astype(int)%40; hz=lambda P:np.clip(((-P[:,2]+.2)/.03).astype(int),0,49)
    Mx=np.zeros((40,50)); np.maximum.at(Mx,(az(r),hz(r)),np.hypot(r[:,0],r[:,1])); v=Mx[az(a),hz(a)]; d=np.where(v>0,np.hypot(a[:,0],a[:,1])-v,0); d=d*(a[:,2]>-.62); i=d.argmax(); return d[i]*1000,(d>.004).mean()*100
for c in sys.argv[1:] or [c for c in kit.CLIPS if not c.startswith('swept')]:
    X=[tief(c,t) for t in np.linspace(0,1,13)]; print(c.ljust(8),'mm',' '.join(f'{x[0]:4.0f}' for x in X),' max %.0f'%max(x[0] for x in X),'Anteil %.1f%%'%max(x[1] for x in X))
