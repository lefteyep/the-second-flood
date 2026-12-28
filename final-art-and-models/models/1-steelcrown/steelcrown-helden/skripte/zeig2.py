"""labelled result pictures: front, side, back and head beside the painted sheets, plus the figure in the game"""
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/footmen/modelle/steelcrown-helden/bilder/'; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); BG=(24,24,26); T=56
def lab(m,L):
    d=ImageDraw.Draw(m); [d.text(p,t,font=F,fill=(235,232,225)) for p,t in L]
for k,s,n in(('tam','s1','tamrin'),('orv','s2','orvell')):
    a=Image.open(f'blatt_{k}.png').convert('RGB'); w,h=a.width,a.height//2; hd=Image.open(f'kbild_{k}.png').convert('RGB'); hh=hd.height//2; CW=2240; hw=CW*h//hh
    m=Image.new('RGB',(w+20+hw,2*(h+T)),BG); L=[]
    cw=w//3; hb=int(cw*.235)
    for r in(0,1):
        b=a.getpixel((6,r*h+6)); c0=cw+cw//2; [a.paste(a.crop((cw+cw//2-hb-40 if s_<0 else c0+hb,r*h,cw+cw//2-hb if s_<0 else c0+hb+40,(r+1)*h)).resize((1,1)).resize((cw//2-hb,h)) if 0 else Image.new("RGB",(cw//2-hb,h),b),((cw if s_<0 else c0+hb),r*h)) for s_ in(-1,1)] if r==1 else [a.paste((113,113,113),(cw,0,cw+cw//2-hb,h)),a.paste((113,113,113),(c0+hb,0,2*cw,h))]
    for r,t in enumerate(('Painting','3D model')):
        y=r*(h+T); m.paste(a.crop((0,r*h,w,(r+1)*h)),(0,y+T)); m.paste(hd.crop((0,r*hh,CW,(r+1)*hh)).resize((hw,h),3),(w+20,y+T)); L+=[((16,y+10),t),((w+36,y+10),t)]
    lab(m,L); m.save(D+n+'-vergleich.jpg',quality=92); print(m.size)
    g=[Image.open(f'/root/{s}/{q}.jpg').convert('RGB') for q in('ga','gb','gc')]; g=[g[0].crop((560,60,1460,1060)),g[1].crop((510,40,1410,1040)),g[2].crop((510,40,1410,1040))]; m=Image.new('RGB',(3*900+40,1000+T),BG); [m.paste(x,(i*920,T)) for i,x in enumerate(g)]
    lab(m,[((16,10),'3D model in the game, normal camera'),((936,10),'Zoomed in'),((1856,10),'From behind')]); m.save(D+n+'-game.jpg',quality=92)
