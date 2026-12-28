"""python emblem.py <dir> : last step on the Footman's finished colour texture. Removes the fan of five feathers (it read as a hand) from shield and tunic
and paints one closed, folded wing: a single solid shape with three shallow steps at the back edge. fluegel() is the shape for every human part and picture."""
import sys,numpy as np; from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,binary_dilation,binary_erosion,distance_transform_edt,binary_closing,label
def bez(P,n=24):
    t=np.linspace(0,1,n)[:,None]; P=np.array(P,float); return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
# x to the right, y up, height about 1.1
def _form():
    """folded wing: round wrist at the top left, one sweeping front edge that runs into a single curved tip, saw-edged feather tips on the hollow back edge"""
    front=np.concatenate([bez([(.20,.50),(.06,.62),(-.20,.62),(-.32,.40)],30),bez([(-.32,.40),(-.46,.10),(-.28,-.44),(.42,-.60)],50)]); B=bez([(.42,-.60),(.10,-.46),(.02,-.20),(.20,.50)],200); back=[]; lines=[]; k=[0,34,64,92,118,142,164,199]
    for a,b in zip(k[:-1],k[1:]):
        p,q=B[a],B[b]; d=np.array([.075,-.035])*(1-.35*a/199); back+=[p+(B[a+(b-a)//2]-p)*.0+d*0]; e=p+d*(a>0); back+=list(bez([e,e+(q-e)*.30+[.025,.0],e+(q-e)*.75+[.02,0],q],10))
        if a: lines.append(bez([p,p+[-.10,.03],p+[-.17,.12],p+[-.20,.24*(1-.5*a/199)]],16))
    sc=[]
    for (x0,y0,x1,y1,n) in ((-.33,.20,.13,.10,5),(-.31,.36,.17,.27,5)):
        for i in range(n): u=np.linspace(0,np.pi,10); X=x0+(x1-x0)*(i+(1-np.cos(u))/2)/n; Y=y0+(y1-y0)*(i+(1-np.cos(u))/2)/n-.055*np.sin(u); sc.append(np.c_[X,Y])
    return np.concatenate([front,np.array(back)]),lines[:5]+sc
RAND,RILLEN=_form()
def fluegel(size,o,up,right,h,line=.011):
    """-> wing mask, dark line mask (0..1) in a size x size picture; o centre, up/right unit vectors in picture coordinates, h height in pixels"""
    Q=2; m=Image.new('L',(size[0]*Q,size[1]*Q)); r=m.copy(); T=lambda P:[tuple(Q*(np.array(o)+h/1.12*(p[0]*np.array(right)+(p[1]+.03)*np.array(up)))) for p in P]; ImageDraw.Draw(m).polygon(T(RAND),fill=255); d=ImageDraw.Draw(r); w=max(2,int(line*h*Q)); [d.line(T(x),fill=255,width=w,joint='curve') for x in RILLEN]; d.line(T(np.r_[RAND,RAND[:1]]),fill=255,width=w,joint='curve')
    f=lambda i:np.asarray(i.resize(size,Image.LANCZOS)).astype(np.float32)/255; return f(m),f(r)
def main(D,n='Footman'):
    im=np.asarray(Image.open(f'{D}/T_{n}_C.png').convert('RGBA')).astype(np.float32)/255; S=len(im)/4096
    a=np.array([135.,660.]); a/=np.hypot(*a)
    for name,box,area,o,up,right,h,shift in (('shield',(100,3100,520,4080),((80,205),(300,205),(338,330),(352,490),(352,590),(190,590),(110,420)),(300,3460),-a,(a[1],-a[0]),310,(-14,-190)),('tunic',(1280,2920,1840,3520),((205,200),(498,200),(498,405),(205,405)),(1640,3238),(-1,0),(0,-1),250,(0,-150))):
        x0,y0,x1,y1=[int(v*S) for v in box]; c=im[y0:y1,x0:x1].copy(); H,W=c.shape[:2]; ar=Image.new('L',(W,H)); ImageDraw.Draw(ar).polygon([(x*S,y*S) for x,y in area],fill=255); ar=np.asarray(ar)>0; lb,k_=label((c[...,3]<.75)&ar); gr=np.bincount(lb.ravel()); old=binary_dilation((gr[lb]>250*S*S)&(lb>0),iterations=int(8*S)); cream=np.median(c[(c[...,3]<.15)&ar][:,:3],0); good=(c[...,3]>.9)&~old
        ix=distance_transform_edt(~binary_erosion(good,iterations=3),return_indices=True,return_distances=False); base=c[...,:3][ix[0],ix[1]]; low=np.stack([gaussian_filter(base[...,k],16*S) for k in range(3)],-1); det=np.where(good[...,None],c[...,:3]/np.maximum(low,.02),1.); dx,dy=int(shift[0]*S),int(shift[1]*S); det=np.roll(det,(-dy,-dx),(0,1)); w=gaussian_filter(old.astype(np.float32),1.2)[...,None]
        c[...,:3]=c[...,:3]*(1-w)+low*det.clip(.6,1.4)*w; c[...,3]=c[...,3]*(1-w[...,0])+w[...,0]
        m,r=fluegel((W,H),((o[0]-box[0])*S,(o[1]-box[1])*S),up,right,h*S); g=gaussian_filter(np.random.default_rng(4).normal(size=(H,W)),(5*S,5*S)); g/=g.std(); g2=gaussian_filter(np.random.default_rng(5).normal(size=(H,W)),1.6*S); g2/=g2.std(); worn=np.clip((g+.5*g2-2.0)/.5,0,1); m=m*(1-worn); paint=cream*(1+.10*g+.05*g2)[...,None]*(c[...,:3]/np.maximum(low,.02)).clip(.8,1.2)
        c[...,:3]=c[...,:3]*(1-m[...,None])+paint*m[...,None]; c[...,3]*=1-m; r=r*.72; c[...,:3]*=(1-r)[...,None]; c[...,3]*=1-.6*r; im[y0:y1,x0:x1]=c; print(name,'old pixels',int(old.sum()),'colour',cream.round(2))
    Image.fromarray((im.clip(0,1)*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png')
def svg(f):
    p=lambda P:'M'+'L'.join('%.1f %.1f'%(1024+1500*x,1024-1500*(y+.03)) for x,y in P); open(f,'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048"><path fill="#D8CDB8" d="%sZ"/><g fill="none" stroke="#3a3028" stroke-width="26" stroke-linecap="round">%s</g></svg>\n'%(p(RAND),''.join('<path d="%s"/>'%p(x) for x in RILLEN)))
if __name__=='__main__': main(sys.argv[1])
