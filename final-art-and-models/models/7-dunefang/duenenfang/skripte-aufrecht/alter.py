"""python3 alter.py Name data.npz : age on everything that is not fur, painted into the finished textures (runs after fellfarbe.py):
golden cloth gets sun-bleached folds, sand from the hem upwards, dirty creases and pulled threads; leather and wood get scratches and rubbed edges."""
import sys,numpy as np,time,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates,gaussian_filter; from fellfarbe import raster,OUT,log
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def main(name,data):
    L,_=f2.read(f'{OUT}/{name}.fig',0); d=np.load(data); P=L['P']/100*[1,-1,1]; F=L['F'].reshape(-1,3); _,j=cKDTree(d['v'][::3]).query(P,workers=-1); T=np.median(d['n'][::3][j][F],axis=1); im={k:np.array(Image.open(f'{OUT}/T_{name}_{k}.png').convert('RGBA')) for k in 'CON'}; S=im['C'].shape[0]
    use=np.flatnonzero(T==0); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); _,u=np.unique(px[::-1],return_index=True); u=len(px)-1-u; px,t,B=px[u],t[u],B[u]; q=np.einsum('nk,nkj->nj',B,P[F[use[t]]]).astype('f4'); v=np.random.default_rng(8).random((96,)*3).astype('f4'); v=(v-.5)/v.std()
    n=lambda c,off=0,sc=(1,1,1):map_coordinates(v,((q*np.array(sc,'f4'))/c+off).T,order=1,mode='grid-wrap')
    C=im['C'].reshape(-1,4); O=im['O'].reshape(-1,4); c=C[px,:3]/255.; al=C[px,3]/255.; ao=O[px,0]/255.; met=O[px,2]/255.; lum=c.mean(1)
    blur=gaussian_filter(im['C'][...,:3].mean(2).astype('f4'),S/250).ravel()[px]/255.; rel=np.clip((lum-blur)*5,-1,1)
    dicht=gaussian_filter((im['C'][...,3]>90).astype('f4'),S/170).ravel()[px]; muster=(al<=.35)&(dicht>.42)&(met<.3)&(lum>.30); och=np.median(c[al>.35],axis=0); c[muster]=c[muster]*.30+och*.80*(.6+.8*lum[muster][:,None])*.70; al=np.where(muster,.80,al); lum=c.mean(1); log('woven pattern toned down',int(muster.sum()))      # pale woven bands turned into white streaks under blue or green cloth
    big=n(.09)*.6+n(.034,7)*.4; mid=n(.012,3); fine=n(.0035,11); z=q[:,2]; zt=np.percentile(z,99.5)
    tuch=al>.35; out=c.copy(); k=tuch
    faden=np.exp(-(n(.02,5,(4,4,.35))/.10)**2)*st(-.1,.9,n(.05,9))             # pulled threads, along the hang
    staub=np.clip(.30+.30*big+.10*mid+.40*st(.62,.15,z/zt),0,.85); hell=st(.70,.97,ao)*np.clip(.55+.45*big,0,1); tief=st(.75,.35,ao)
    mt=np.median(lum[tuch]); glatt_=(np.maximum(lum,.004)/mt)**.30*mt/np.maximum(lum,.004); c=np.where(tuch[:,None],np.clip(c*np.clip(glatt_,.5,4)[:,None],0,1),c); O[px[k],0]=np.clip(255-(255-O[px[k],0].astype(float))*.55,0,255)      # plain worn cloth: no dark stripes baked into the creases
    f=(1.22+.20*hell+.05*rel-.12*tief-.16*st(.3,1.2,-big+.4*mid)+.05*fine)-.14*faden; x=c*f[:,None]; sand=np.array([.60,.48,.27]); g=(.17*staub*st(.5,.9,ao))[:,None]; x=x*(1-g)+sand*g*(.75+.5*lum[:,None]); out[k]=x[k]
    a2=al*(1-.18*staub*st(.5,.9,ao)); C[px[k],3]=np.clip(a2[k]*255,0,255); O[px[k],1]=np.clip(O[px[k],1]*1.0+14*staub[k],0,250)
    haut=(~tuch)&(met<.3)&((c.max(1)-c.min(1))<.105)&(lum>.05)&(lum<.36)      # grey skin of hands and feet, dark leather: warm brown as on the sheets
    bunt=c.max(1)-c.min(1); iris=(~tuch)&(met<.3)&(bunt>.22)&(c[:,2]<.30*c[:,0])&(c[:,1]>.42*c[:,0])&(c[:,1]<.85*c[:,0])&((O[px,3]>8)|(O[px,3].max()<9)); leder=(~tuch)&(~iris)&(met<.3)&(c[:,0]>c[:,2]*1.12)&(lum>.09)&(lum<.42)
    ritz=np.zeros(len(px),'f4')
    for sc,o in(((5,.5,1.2),1),((.6,4,1.6),17),((1.4,1.2,5),31)): ritz=np.maximum(ritz,np.exp(-(n(.03,o,sc)/.055)**2)*st(.35,1.1,n(.045,o+5)))
    rand=st(.86,1.,ao)*st(.0,.9,.6*big+.5*mid); f=1+.85*ritz+.5*rand+.10*mid-.22*st(.75,.4,ao); y=c*f[:,None]; w=(.32*ritz+.16*rand)[:,None]; y=y*(1-w)+np.array([.60,.50,.38])*w; out[leder]=y[leder]; O[px[leder],1]=np.clip(O[px[leder],1]+18*ritz[leder]-16*rand[leder]+8*mid[leder],60,245)
    out[iris]=np.clip(c[iris]*np.array([2.1,1.38,.5]),0,1); log('iris',int(iris.sum()),'glow',int(O[px,3].max()))
    out[haut]*=np.array([1.24,1.04,.90]) if name!='BladeWolf' else np.array([.98,.88,.82])
    C[px,:3]=np.clip(out*255+.5,0,255); [Image.fromarray(im[k]).save(f'{OUT}/T_{name}_{k}.png',compress_level=1) for k in 'CO']; log('aged cloth',int(tuch.sum()),'leather',int(leder.sum()))
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
