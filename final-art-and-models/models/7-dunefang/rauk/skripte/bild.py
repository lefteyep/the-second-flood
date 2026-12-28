"""picture for Paulo: sheet | front | side | game camera"""
import sys,rauk,sicht; from PIL import Image
i=int(sys.argv[1]); v=['f','q','g','h'][i]; s,c=sicht.scene(rauk.load()); d,cen,w,h,_=sicht.VW[v]
if v=='g': cen=(60,0,300); w,h=560,680
im=sicht.shot(s,c,d,cen,w,h,{'h':4.5}.get(v,1.5),f'/tmp/p{i}.png'); o=Image.new('RGB',im.size,(112,110,109)); o.paste(im,(0,0),im); o.save(f'/tmp/p{i}.jpg',quality=93)
