from PIL import Image; import numpy as np
D='/mnt/project-files/footmen/bilder/v3/material/'
T=Image.new('RGB',(1600,400))
for i,n in enumerate(('stahl','leder','wolltuch-grau','schlacke-eisen')):
    im=Image.open(D+n+'.png').convert('RGB'); print(n,im.size); im=im.resize((1024,1024),3); im.save(f'mat/{n}.png'); T.paste(im.resize((400,400)),(i*400,0))
T.save('tiles.jpg')
a=np.asarray(Image.open('sheet.png').convert('RGB'))
for n,(x0,y0,x1,y1) in dict(cuirass=(270,200,320,320),cuirassback=(925,190,1010,320),pauldron=(350,200,390,270),skirt=(320,420,355,620),blue=(228,400,252,650),cloak=(1440,300,1560,700),leather=(150,720,195,800),glove=(420,370,445,420),belt=(275,338,320,352),band=(258,420,272,650),hair=(230,30,300,50),skin=(245,95,280,120),blade=(1234,300,1252,600),grip=(1236,115,1248,190),dirt=(225,760,300,775),sleeve=(345,290,365,310),trim=(262,200,265,320)).items():
    c=a[y0:y1,x0:x1].reshape(-1,3); l=c.mean(1); print(n,np.median(c,0).astype(int),'p10',c[l<=np.percentile(l,10)].mean(0).astype(int),'p90',c[l>=np.percentile(l,90)].mean(0).astype(int))
