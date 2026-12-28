"""python blick.py wolf|hyaene|mastodon : sheet above, model below (side, front, back, game) + head"""
import sys, re; from PIL import Image; src=open('vergleich.py').read(); exec(src[:src.index("Z = [")].replace('F = ImageFont','F_ = ImageFont') if "F = ImageFont" in src else src)
B=dict(wolf=('22-goldwolf-real-2.png',[(5,650),(652,925),(955,1195),(1215,1659)]),hyaene=('21-hyaene-tier-real.png',[(5,684),(684,1010),(1035,1310),(1340,1774)]),mastodon=('28-kriegsmastodon-real.png',[(5,785),(808,1112),(1145,1410),(1405,1907)]))
def bild(n,H=560,labels=None):
    f,b=B[n]; o=Image.new('RGB',(2700,2*H+90),BG); x=20
    for s,k in zip(sheet(f,b),('side','front','back','game')):
        m=model(n,k); q=min(H/s.height,H/m.height); w=0
        for i,im in enumerate((s,m)): r=min(H/im.height,(980 if k=='side' else 760)/im.width); im=im.resize((int(im.width*r),int(im.height*r)),3); o.paste(im,(x,20+i*(H+30)+(H-im.height))); w=max(w,im.width)
        x+=w+50
    return o.crop((0,0,min(x,2700),2*H+90)) if x<=2700 else o
if __name__=='__main__': n=sys.argv[1]; bild(n).save(f'b_{n}.jpg',quality=90); a=Image.open(f'{n}_head.png'); c=Image.new('RGB',a.size,BG); c.paste(a,(0,0),a); c.save(f'c_{n}.jpg',quality=90)
