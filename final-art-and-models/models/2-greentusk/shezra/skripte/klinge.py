"""klinge.py : the glaive blade traced from the hero picture (held_HE_BladeDancer.webp, cut out and enlarged 5 times). Clean outline, flat bevel with a sharp edge, hammered facets, rusted holes. Colour is set here ('fest'), so malt_s.py and projektion.py leave it alone."""
import numpy as np; from scipy.ndimage import distance_transform_edt as EDT, map_coordinates as MC, gaussian_filter as G; from scipy.spatial import cKDTree; from PIL import Image,ImageDraw
from sd import S3; from shezra import noise,K
A=lambda *a:np.array(a,float); U=4; W,H=600,1450
def cr(p,n=14):      # smooth curve through points
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); t=np.linspace(0,1,n,endpoint=False)[:,None]; o=[]
    for a,b,c,d in zip(q[:-3],q[1:-2],q[2:-1],q[3:]): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
E1=[(474,66),(430,78),(380,112),(320,165),(260,232),(205,320),(165,405),(135,490),(122,560),(119,610),(125,648)]
HOOK=[(125,648),(133,610),(146,570),(165,538),(190,524),(215,526),(235,545),(245,580),(245,630),(238,680),(225,730),(216,770),(220,796),(234,807),(250,796),(252,770),(246,740),(251,700),(260,672),(272,664),(278,680),(277,712)]
E2=[(277,712),(275,765),(268,840),(250,920),(220,990),(188,1038),(157,1072)]; E3=[(157,1072),(145,1150),(132,1230),(123,1300),(120,1360)]
SP=[(240,1360),(246,1280),(250,1200),(262,1120),(285,1072),(305,1044),(322,1042),(334,1065),(338,1110),(331,1160),(328,1198),(340,1222),(354,1205),(353,1160),(353,1100),(359,1030),(363,960),(367,860),(369,760),(372,655)]
SP2=[(372,655),(352,610),(337,560),(331,510),(334,470),(343,456),(353,468),(359,500),(366,533)]; SP3=[(366,533),(371,495),(366,440),(351,405),(352,350),(358,290),(372,230),(400,170),(440,110),(474,66)]
HO=[[(218,415),(224,386),(252,366),(284,346),(281,384),(264,404),(247,432),(228,430)],[(322,872),(338,832),(352,858),(347,905),(334,892)],[(203,1192),(213,1165),(230,1153),(226,1185),(213,1208)],[(222,1100),(233,1085),(241,1102),(230,1116)],[(186,1272),(197,1246),(206,1262),(194,1282)],[(306,578),(315,560),(323,578),(315,598)],[(290,925),(300,908),(310,924),(300,942)],[(290,272),(300,256),(306,268),(296,282)],[(323,748),(331,736),(338,748),(331,762)]]
# short rear blade: the sickle end of the same painting on a straight tang
RB=dict(g=1,e=[E1],o=[E1,HOOK[:8],[(245,580),(238,650),(226,740),(214,800),(208,860)],[(318,860),(322,760),(326,680),(331,600),(331,510)],SP2[3:],SP3],h=[HO[0],HO[7],[(262,640),(276,612),(286,636),(272,664)],[(262,770),(272,748),(280,768),(270,790)]],y=860)
GB=dict(g=1,e=[E1,E2+E3[1:]],o=[E1,HOOK,E2,E3,SP,SP2,SP3],h=HO,y=1360)
def warp(q,s): Q=np.stack([q[:,0],q[:,1],0*q[:,0]],-1); return q+np.stack([4.2*noise(Q,.09,s+31)+1.2*noise(Q,.35,s+33),4.2*noise(Q,.09,s+32)+1.2*noise(Q,.35,s+34)],1)
def facets(q,size,seed):      # hammered cells: height, distance to the ridge, brightness of the cell
    r=np.random.default_rng(seed); lo=q.min(0)-size*2; n=np.ceil((np.ptp(q,axis=0)+size*4)/size).astype(int); g=np.stack(np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij'),-1).reshape(-1,2); c=lo+(g+.5+r.uniform(-.42,.42,g.shape))*size
    d,i=cKDTree(c).query(q,2,workers=4); e=d[:,1]-d[:,0]; ti=r.normal(0,1,(len(c),2)); return ((q-c[i[:,0]])*ti[i[:,0]]).sum(1)/size, e/size, r.uniform(-1,1,len(c))[i[:,0]]
def blade(S,sc,th,vox,seed,bw=34.,wide=1.15,cell=7.5,fuss=0.):
    """local axes like plate(): x = picture x, y = -(picture y), z = thickness"""
    y0=66; Y1=S['y']; im=Image.new('L',(W*U,H*U)); d=ImageDraw.Draw(im); d.polygon([tuple(v*U) for s in S['o'] for v in cr(s)],fill=1); m=np.asarray(im)>0
    hi=Image.new('L',im.size); d=ImageDraw.Draw(hi); rg=np.random.default_rng(seed)
    for h in S['h']: p=np.array(h,float); c=p.mean(0); d.polygon([tuple(v*U) for v in cr(np.vstack([p,p[:1]]),6)],fill=1)
    hm=np.asarray(hi)>0; sd=G((EDT(~m)-EDT(m)).astype(np.float32),2)/U; sh=G((EDT(~hm)-EDT(hm)).astype(np.float32),1.5)/U
    ln=np.vstack([cr(e,40) for e in S['e']]); tr=cKDTree(ln); ends=np.vstack([s[k] for s in (S['e'][0],) for k in(0,-1)])
    x0=S.get('x0',90)*sc*wide; tm=th*(1+fuss)+3; g=S3((x0-3,-(Y1-y0)*sc-2,-tm),((max(v[0] for q in S['o'] for v in q)+6)*sc*wide+3,3,tm),vox); X,Y=np.meshgrid(g.ax[0],g.ax[1],indexing='ij'); py=y0-Y/sc; breit_=lambda x,y:S['cx']+(x-S['cx'])/(1+.45*fuss*np.clip((y-y0)/(Y1-y0)*1.7-.7,0,1)) if fuss else x; px=breit_(X/(sc*wide),py)
    f=lambda a,x,y:MC(a,[np.clip(y,0,H-1)*U,np.clip(x,0,W-1)*U],order=1); q2=np.stack([X.ravel(),Y.ravel()],1)
    def field(x,y,Q):
        a=f(sd,x,y)*sc; b=f(sh,x,y)*sc; e=tr.query(np.stack([x.ravel(),y.ravel()],1),workers=4)[0].reshape(x.shape); w=bw*np.clip(np.minimum((y-y0)/150,1),.3,1)*(np.clip(np.hypot(x-277,y-712)/85,.12,1) if 'g' in S else 1)      # bevel narrows to the tip
        w=w*(1+.10*noise(np.stack([Q[:,0],Q[:,1],0*Q[:,0]],-1),.05,seed).reshape(x.shape)); u=np.clip(e/w,0,1.6); return a,b,e,np.where((x<258)&(y>655)&(y<815)&('g' in S),1.6,u)
    a,b,e,u=field(px,py,q2); hgt,rid,_=facets(warp(q2,seed),cell,seed); hgt=hgt.reshape(X.shape); rid=rid.reshape(X.shape); body=np.clip((u-1)/.12,0,1)
    th_=th*(1+fuss*np.clip((py-y0)/(Y1-y0),0,1)**1.6)      # fuss: thicker towards the root
    T=np.where(u<1,.22+(th_-.22)*u,th_)-body*(.30*np.clip(rid/.28,0,1)+.30*np.clip(hgt,-1,1)*np.clip(rid/.3,0,1)); T=np.minimum(T,np.where(u<1,99,.55+(1.05+.5*fuss)*np.maximum(-a,0))); T=np.minimum(T,.7+1.3*np.maximum(b,0)); nick=.35*np.clip(noise(np.stack([q2[:,0],q2[:,1],0*q2[:,0]],-1),.22,seed+4).reshape(X.shape)-.35,0,1)*(u<.6)      # few small nicks in the edge
    s2=np.maximum(a+nick*3,-b)[...,None]; z=np.abs(g.ax[2])[None,None]-T[...,None]; s2=np.broadcast_to(s2,z.shape); g.d=np.where((z>-.6)&(s2>-.6),np.sqrt(np.maximum(z+.6,0)**2+np.maximum(s2+.6,0)**2)-.6,np.maximum(z,s2)).astype(np.float32)
    p=g.mesh('axeblade','itemR',A(.12,.1,.09),1,60,rough=.6,metal=.6); q=p.v/K; y=y0-q[:,1]/sc; x=breit_(q[:,0]/(sc*wide),y); a,b,e,u=field(x,y,q[:,:2]); _,rid,cb=facets_at(warp(q[:,:2],seed),warp(q2,seed),cell,seed)
    N=lambda k,s:noise(q,k,s); bod=np.clip((u-.97)/.08,0,1); ridge=np.exp(-(rid/.07)**2)*bod*np.clip(.35+1.5*N(.13,seed+9),0,1); pit=np.clip(N(.28,seed+12)-.42,0,.5)*2*bod; dark=np.exp(-(np.maximum(b,0)/1.6)**2); rim=np.exp(-((u-1)/.05)**2)
    y_=np.clip(1+.13*cb+.38*N(.12,seed+1)+.22*N(.5,seed+2),.35,1.9); ru=np.clip(N(.07,seed+3)*1.5+.5*N(.3,seed+6)-.05,0,.8)*bod
    c=A(.115,.093,.080)*y_[:,None]; c=c*(1-ru[:,None])+A(.125,.060,.030)*(y_*ru)[:,None]; sch=np.clip((1-u)/.06,0,1); st=.5+.5*np.sin(e*1.1+2*N(.2,seed+8)); ce=A(.30,.262,.232)*np.clip(1+.16*N(.10,seed+5)+.14*N(.6,seed+7)+.08*st+.22*(1-u),.5,1.5)[:,None]
    mix=lambda a,b,t:a+(b-a)*t[:,None]; c=mix(c,ce,sch); c=mix(c,A(.27,.225,.19),.55*ridge); c=mix(c,A(.36,.31,.27),.6*rim); c=c*((1-.62*dark)*(1-.5*pit))[:,None]
    p.col=np.clip(c,.004,.6); p.metal=np.clip(.45-.35*ru,.1,.5); p.rough=np.clip(.80+.08*ru-.10*sch,.66,.95); p.schneide=sch; p.fest=True; return p
def facets_at(q,ref,size,seed):      # same cells as on the grid
    r=np.random.default_rng(seed); lo=ref.min(0)-size*2; n=np.ceil((np.ptp(ref,axis=0)+size*4)/size).astype(int); g=np.stack(np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij'),-1).reshape(-1,2); c=lo+(g+.5+r.uniform(-.42,.42,g.shape))*size; d,i=cKDTree(c).query(q,2,workers=4); r.normal(0,1,(len(c),2)); return None,(d[:,1]-d[:,0])/size,r.uniform(-1,1,len(c))[i[:,0]]

# hair blades, traced from the same picture (cut out at 150,0 and enlarged 8 times)
def ell(x,y,a,b): t=np.linspace(0,6.28,8)[:-1]; return [(x+a*np.cos(i)*(1+.15*np.sin(3*i)),y+b*np.sin(i)) for i in t]
def _s(d,ox,oy,k): f=lambda L:[((x-ox)*k+20,(y-oy)*k+66) for x,y in L]; return dict(x0=0,y=(d['y']-oy)*k+66,cx=(d['cx']-ox)*k+20,e=[f(l) for l in d['e']],o=[f(l) for l in d['o']],h=[f(l) for l in d['h']])
_a=[(665,42),(590,50),(500,75),(400,125),(290,190),(200,265),(140,335),(100,400),(85,445)]; _b=[(195,475),(150,520),(115,565),(92,605),(82,645)]
C1=_s(dict(y=760,cx=268,e=[_a,_b],o=[_a,[(85,445),(110,410),(150,370),(195,340),(232,330),(248,352),(245,395),(222,440),(195,475)],_b,[(82,645),(110,592),(150,552),(195,532),(225,538),(235,570),(225,612),(210,645),(205,720),(205,760)],[(330,760),(335,650),(350,570),(380,512),(425,488)],[(425,488),(398,452),(386,410),(396,372),(420,352),(452,374)],[(452,374),(446,335),(434,295),(445,255),(470,238),(500,270)],[(500,270),(506,220),(522,168),(560,115),(610,75),(665,42)]],h=[ell(362,245,22,30),ell(343,350,13,16),ell(312,490,16,34)]),70,42,.8)
_c=[(950,205),(880,205),(800,225),(720,262),(650,310),(595,360),(555,410)]
C2=_s(dict(y=590,cx=690,e=[_c],o=[_c,[(555,410),(590,386),(620,379),(643,398),(645,430),(628,458),(604,480),(608,540),(612,590)],[(770,590),(773,520),(766,470),(768,436),(788,410),(820,418)],[(820,418),(822,385),(810,350),(820,310),(850,270),(895,235),(950,205)]],h=[ell(750,295,21,16),ell(725,348,14,15),ell(695,445,13,11)]),540,205,1.1)
