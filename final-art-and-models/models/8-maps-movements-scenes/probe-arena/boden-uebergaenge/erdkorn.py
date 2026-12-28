# python3 erdkorn.py <ziel-ordner>   nahtlose Feinkachel für blanke Erde, 3 m, 1024: R,G Neigung, B Helligkeit (0,5 = unverändert)
import sys,numpy as np,cv2
N,L=1024,3.; px=N/L; rng=np.random.default_rng(12); fx=np.fft.fftfreq(N)[:,None]*px; fy=np.fft.fftfreq(N)[None]*px; f=np.hypot(fx,fy); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rausch(lo,hi):                                       # Bandrauschen, Wellenlänge lo..hi in m, Streuung 1
    a=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*np.exp(-(f*lo)**2)*(1-np.exp(-(f*hi)**2)))); return a/a.std()
weich=lambda a,s:cv2.GaussianBlur(np.pad(a,32,mode='wrap').astype(np.float32),(0,0),s)[32:-32,32:-32]
g0,g1,g2,g3=rausch(.004,.012),rausch(.012,.04),rausch(.05,.16),rausch(.25,.9); glatt=.35+.65*sm(-.9,.9,rausch(.12,.4)); H=(.00045*g0+.0009*g1)*glatt+.0040*g2+.006*g3; A=1+(.08*g0+.09*g1)*glatt+.10*g2+.07*g3
Y,X=np.mgrid[0:N,0:N]/px
# trockene Risse: Zellen mit verbogenen Rändern, nur stellenweise
P=(np.stack(np.meshgrid(np.arange(13),np.arange(13)),-1).reshape(-1,2)+rng.uniform(.12,.88,(169,2)))*L/13; wx,wy=X+.008*g2+.0012*g1,Y+.008*np.roll(g2,300,0)+.0012*np.roll(g1,200,1); d1=np.full((N,N),9.); d2=d1.copy()
for p in P:
    dx=(wx-p[0]+L/2)%L-L/2; dy=(wy-p[1]+L/2)%L-L/2; d=np.hypot(dx,dy); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); d1=np.where(m,d,d1)
wo=sm(-.35,.35,g3); riss=sm(.015,.003,(d2-d1)*(1.+.25*g1.clip(-1,1)))*wo; H-=.012*weich(riss,.8); H+=.009*sm(0,.06,d2-d1)*wo; A*=1-.62*riss
# Spuren: Stiefel, flach eingedrückt mit Wulst
for x,y,w,s in((.55,.6,.5,1),(1.02,1.05,.62,-1),(2.2,1.9,2.3,1),(2.55,2.5,2.1,-1),(.9,2.45,4.1,1),(2.35,.55,5.4,-1)):
    dx=(X-x+L/2)%L-L/2; dy=(Y-y+L/2)%L-L/2; u=dx*np.cos(w)+dy*np.sin(w); v=(-dx*np.sin(w)+dy*np.cos(w))*s; b=.047+.010*np.sin(u*17+.6); q=np.maximum(np.abs(u)/.142,0)**4+(np.abs(v+.012*np.cos(u*14))/b)**2; ab=sm(1.12,.82,q+.10*g1.clip(-1.5,1.5)); absatz=sm(.012,.0,np.abs(u+.055))
    H-=.015*ab*(1-.6*absatz); H+=.004*np.exp(-((q-1.45)/.38)**2); A*=1-.20*ab
# Steinchen: kantig, halb eingesunken
St=np.zeros((N,N)); As=np.zeros((N,N)); M=np.zeros((N,N)); hs=np.zeros((N,N))
for i in range(2300):
    r=float(np.clip(rng.lognormal(np.log(.0085),.62),.0045,.045)); x,y=rng.uniform(0,L,2); k=int(r*px*1.6)+3; cx,cy=int(x*px),int(y*px)
    if hs[cy%N,cx%N]==0 and g3[cy%N,cx%N]>.1 and rng.random()<.75: continue
    yy,xx=np.mgrid[-k:k+1,-k:k+1]/px; w=rng.uniform(0,6.28); u=xx*np.cos(w)+yy*np.sin(w); v=(-xx*np.sin(w)+yy*np.cos(w))/rng.uniform(.6,.95); n=rng.integers(5,8); e=np.max([u*np.cos(a)+v*np.sin(a) for a in np.sort(rng.uniform(0,6.28,n))]+[np.hypot(u,v)*.86],0)/r
    h=np.clip((1-e)*2.4,0,1)**.6*r*.62; h=np.minimum(h,r*rng.uniform(.32,.55)+.10*(u*rng.uniform(-1,1)+v*rng.uniform(-1,1))); j,l=(np.arange(-k,k+1)+cy)%N,(np.arange(-k,k+1)+cx)%N; I=np.ix_(j,l); m=(h>.0004)&(h>St[I]); St[I]=np.where(m,h,St[I]); As[I]=np.where(m,rng.uniform(.75,1.75),As[I]); M[I]=np.maximum(M[I],m)
m=weich(M,.6); schatt=weich(np.roll(M,(2,2),(0,1)),2.2)*(1-m); A=A*(1-.50*schatt); A=A*(1-m)+m*As*(1+.09*g0); H=H*(1-.7*m)+St
# Halme und Zweiglein
Z=np.zeros((N,N),np.uint8); T=np.zeros((N,N),np.uint8)
for i in range(70):
    x,y=rng.uniform(40,N-40,2); w=rng.uniform(0,6.28); l=rng.uniform(.03,.10)*px; b=rng.normal(0,.35); p=[(x+np.cos(w+b*t)*l*(t-.5),y+np.sin(w+b*t)*l*(t-.5)) for t in np.linspace(0,1,7)]; cv2.polylines(Z,[np.int32(np.array(p)*8)],False,int(rng.integers(120,255)),1 if i%4 else 2,cv2.LINE_AA,3)
z=Z/255.; H+=.0035*weich(z,.7); A=A*(1-.35*weich(np.roll(z,2,0),1.2))*(1-z)+z*rng.choice([.55,1.7])
A/=A.mean(); d=lambda a,ax:(np.roll(a,-1,ax)-np.roll(a,1,ax))*px/2; gx,gy=d(H,1),d(H,0); ao=np.clip(1+(H-weich(H,7))*38,.55,1.25); A=np.clip(A*ao,0,2)
o=np.stack([np.clip(.5-gx*.55,0,1),np.clip(.5-gy*.55,0,1),np.clip(A/2,0,1)],-1); cv2.imwrite(sys.argv[1]+'/erde_d.webp',(o[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); l=np.array([-.62,-.42,.62]); l/=np.linalg.norm(l); s=np.clip((n@l),0,1)*1.35+.25; v=(np.clip(A[...,None]*s[...,None]*np.array([.055,.075,.10])*1.1,0,1)**(1/2.2)*255).astype(np.uint8); cv2.imwrite('/tmp/erde.jpg',np.hstack([v,v])[:1024])
print('Neigung',np.abs(gx).mean(),np.percentile(np.abs(gx),99))
