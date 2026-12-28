"""haarton.py FIGDIR : after the export, only in the textures: mane, beard and fur darker (near black, as in the battle painting), bright yellow-green on brow and ears calmer, corner shadow in the team cloth halved"""
import sys,os,shutil,pickle,io,contextlib,numpy as np,fig2glb as f2; from PIL import Image,ImageDraw; from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS=None; D=sys.argv[1]; B=lambda k:f'{D}/T_{"OrcAxeThrower" if len(sys.argv)>2 else "OrcWarrior"}_{k}.png'
for k in 'CO':
    if not os.path.exists(D+f'/roh_{k}.png'): shutil.copy(B(k),D+f'/roh_{k}.png')
W=len(sys.argv)>2      # second argument: the axe thrower
N='OrcAxeThrower' if W else 'OrcWarrior'
import feinschliff
with contextlib.redirect_stdout(io.StringIO()): P=pickle.load(open('/root/w/painted_w9.pkl','rb')) if W else feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb')))
L,_=f2.read(D+'/'+N+'.fig',0); F=L['F'].reshape(-1,3); m=(L['P']/100*[1,-1,1])[F].mean(1); V=np.concatenate([p.v[::3] for p in P]); n=np.concatenate([np.full(len(p.v[::3]),1 if p.name in('mane','beard','fur','unterfell') else 2 if p.name=='head' else 3 if p.name in('cape','loinF','loinB','tail') else 0) for p in P]); k=n[cKDTree(V).query(m,workers=4)[1]]
C=np.asarray(Image.open(D+'/roh_C.png')).copy(); O=np.asarray(Image.open(D+'/roh_O.png')).copy(); s=C.shape[0]; M=Image.new('L',(s,s)); d=ImageDraw.Draw(M); U=L['U'].reshape(-1,3,2)*s
for t,q in zip(U[k>0],k[k>0]): d.polygon([tuple(x) for x in t],fill=int(q),outline=int(q))
M=np.asarray(M); h=M==1; e=M==2; c=C[h][:,:3].astype("f4"); g=c.mean(1,keepdims=True); md=np.median(g); print("hair",h.mean().round(3),"median",np.median(c,0),"rough",np.median(O[h],0)); c=(.75*c+.25*g)*(np.maximum(g,1)/md)**-.45*.62; C[h,:3]=np.clip(c,0,255); O[h,1]=np.maximum(O[h,1],246)
c=C[e][:,:3].astype('f4'); y=c.max(1); w=np.clip((y-95)/90,0,1)*(c[:,1]>c[:,2]*1.5); f=1-.32*w; print('head bright share',(w>.3).mean().round(3)); c*=f[:,None]; c[:,0]*=1-.08*w; C[e,:3]=c
t=M==3; O[t,0]=255-(255-O[t,0].astype(int))*45//100; print('cloth corner shadow lifted, median',np.median(O[t,0]))
# TUCH: team cloth and the painted stripe on the shield: one clear brightness, highlights calmer, so no team colour bleaches or sinks
A=C[...,3]>140; a=C[A][:,:3].astype('f4'); g=np.maximum(a.mean(1,keepdims=True),2); md=np.median(g); C[A,:3]=np.clip(a/g*122*(g/md)**.62,0,190); print('team cloth',A.mean().round(3),'median',md,'-> 122')
Image.fromarray(C).save(B('C')); Image.fromarray(O).save(B('O'))
