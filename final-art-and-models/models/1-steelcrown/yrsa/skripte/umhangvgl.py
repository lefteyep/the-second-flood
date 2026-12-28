"""painting, before and after in the game -> bilder/runde9-umhang.jpg"""
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26); X=Image.new('RGB',(1930,1130),(35,35,38)); d=ImageDraw.Draw(X)
G=Image.open('/mnt/project-files/footmen/test/bilder/s19-vergleich-gemaelde.jpg').crop((205,330,905,630)); G=G.resize((960,411),3)
X.paste(G,(0,45)); d.text((10,8),'Painting',font=f,fill=(235,235,235)); d.text((980,8),'New, in a crowd',font=f,fill=(235,235,235)); X.paste(Image.open('u20/menge1.jpg').convert('RGB').crop((560,290,1280,598)).resize((960,411),3),(970,45))
for i,(k,t) in enumerate((('u20alt','Before'),('u20','New'))):
    d.text((i*970+10,464),t,font=f,fill=(235,235,235))
    for j,n in enumerate(('lauf1','duell1')): X.paste(Image.open(f'{k}/{n}.jpg').crop((650,280,1250,1010) if 0 else (640,270,1240,900)).resize((475,499),3),(i*970+j*485,500))
X=X.crop((0,0,1930,1005)); X.save('/mnt/project-files/footmen/modelle/yrsa/bilder/runde9-umhang.jpg',quality=92)
