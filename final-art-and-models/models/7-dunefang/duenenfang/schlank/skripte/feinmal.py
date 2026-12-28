"""python3 feinmal.py Name game_module : last colour corrections on out/T_<Name>_C.png after the painted sheets are laid on (run once per lay-back).
SaltCaller: white badger face -> grey-brown, only crest and brow stay paler. BladeWolf: sabre brighter, less rust, so that it shows from the game camera."""
import sys,importlib,numpy as np,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from fellfarbe import raster,OUT
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
name,mod=sys.argv[1:3]; g=importlib.import_module(mod); names=list(g.R.names); L,_=f2.read(f'{OUT}/{name}.fig',0); F=L['F'].reshape(-1,3); J=L['J'].astype(int); W=L['W']/L['W'].sum(1,keepdims=True); f=f'{OUT}/T_{name}_C.png'
if name not in('SaltCaller','BladeWolf'): sys.exit()
im=np.array(Image.open(f).convert('RGBA')); S=im.shape[0]; C=im.reshape(-1,4); w=lambda *n:(np.where(np.isin(J,[names.index(k) for k in n]),W,0).sum(1))[F].mean(1); P=np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1]; mi=P[F].mean(1)
if name=='SaltCaller':
    ds=np.full(len(F),9.)
    for a in('salz','zahn','auge','lid','zunge'):
        v=np.concatenate([p.v[::3] for p in g.teile()[1] if p.name==a]); d,_=cKDTree(v).query(mi,workers=-1); ds=np.minimum(ds,d)
    sel=np.flatnonzero((w('head','jaw','neck')>.5)&(ds>.006)); px,t,_=raster(L['U'].reshape(-1,3,2)[sel]*S,S); c=(C[px,:3]/255.)**2.2; l=c.mean(1); z=mi[sel[t],2]; y=np.abs(mi[sel[t],1]); print('face light before',np.percentile(l,[10,50,90]).round(3),'height',z.min().round(2),z.max().round(2))
    lm=np.where(l>.13,.13+(l-.13)*.30,l); lm=lm*(1+.35*np.exp(-(y/.022)**2)*st(1.86,1.94,z)); ton=np.array([1.33,.98,.66]); h=st(.02,.10,l)[:,None]; c2=lm[:,None]*((1-h)*c/np.maximum(l,1e-4)[:,None]+h*(.25*c/np.maximum(l,1e-4)[:,None]+.75*ton)); ok=C[px,3]<60; C[px[ok],:3]=np.clip(c2[ok]**(1/2.2)*255,0,255)
else:
    sel=np.flatnonzero(w('itemR')>.9); H=np.array(g.R.head['handR'],float); H=H/100 if np.abs(H).max()>20 else H; px,t,_=raster(L['U'].reshape(-1,3,2)[sel]*S,S); fern=np.linalg.norm(mi[sel[t]]-H,axis=1); b=st(.16,.22,fern)[:,None]; c=(C[px,:3]/255.)**2.2; l=c.mean(1,keepdims=True); print('sabre light before',np.percentile(l,[10,50,90]).round(3),'length',fern.max().round(2)); r=l/max(np.median(l[b[:,0]>.9]),1e-4); stahl=np.clip(.115*r**1.15,.02,.34)*np.array([1.05,1.,.93]); rost=st(1.5,2.6,c[:,:1]/np.maximum(c[:,2:],1e-4)); c2=stahl*(1-.45*rost)+.45*rost*np.clip(c*1.0,0,.3); C[px,:3]=np.clip((c*(1-b)+c2*b)**(1/2.2)*255,0,255)
if name=='BladeWolf':      # smooth metal burns out white in the game's sun: rougher blade, only the edge stays shiny
    fo=f'{OUT}/T_BladeWolf_O.png'; O=np.array(Image.open(fo)); o=O.reshape(-1,O.shape[-1]); so=O.shape[0]; assert so==S or so*2==S,(so,S); q=px if so==S else (px//S//2)*so+(px%S)//2; k=b[:,0]>.5; print('blade roughness before',np.percentile(o[q[k],1],[10,50,90]),'metal',np.median(o[q[k],2])); o[q[k],1]=np.maximum(o[q[k],1],150+(40*np.random.default_rng(1).random(k.sum())).astype(int)); Image.fromarray(O).save(fo,compress_level=1)
Image.fromarray(im).save(f,compress_level=1)
