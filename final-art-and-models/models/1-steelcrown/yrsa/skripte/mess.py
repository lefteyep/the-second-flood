# mess.py bp.jpg : mean colours of same places on sheet and figure
import sys, numpy as np; from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); s=4/3; o=int((470*2+20)*2/3)
P=dict(brust=(225,190,300,320),schulter=(95,200,170,290),rock=(145,430,205,600),tuch=(218,420,240,600),tuchsaum=(215,690,250,740),stiefel=(150,740,195,850),handschuh=(55,370,90,410),gesicht=(235,75,285,125),haar=(232,28,290,48),zopf=(215,170,232,260),guertel=(200,335,240,350))
for k,(x0,y0,x1,y1) in P.items():
    f=lambda d:a[int((y0-5)*s):int((y1-5)*s),int((x0-20)*s)+d:int((x1-20)*s)+d]
    u,v=f(0),f(o); print(f'{k:10} Blatt {u.mean((0,1)).round()} sd {u.mean(2).std():.0f}   Figur {v.mean((0,1)).round()} sd {v.mean(2).std():.0f}')
