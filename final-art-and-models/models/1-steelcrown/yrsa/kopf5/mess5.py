import numpy as np; from PIL import Image; import sys
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); 
for n,(x,y,r) in dict(forehead=(300,240,22),cheekL=(205,410,18),cheekR=(420,420,18),nose=(318,400,14),chin=(315,580,14),lips=(315,515,8),brow=(240,315,6),hairtop=(400,110,30),hairtemple=(500,250,18),side1=(660+300,160,50),side2=(660+440,280,40),sideCheek=(660+190,430,25),back1=(1320+320,200,60),back2=(1320+470,520,30)).items():
    q=a[y-r:y+r,x-r:x+r].reshape(-1,3); p=a[760+y-r:760+y+r,x-r:x+r].reshape(-1,3); print(f'{n:10}',q.mean(0).round().astype(int),q.std(0).mean().round(),'|',p.mean(0).round().astype(int),p.std(0).mean().round())
