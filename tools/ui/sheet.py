import sys,glob; from PIL import Image,ImageDraw
fs=sorted(sum([glob.glob('/root/fw/game/assets/ui/icons/'+a+'*.webp') for a in (sys.argv[2:] or [''])],[])); c=8; s=200; W=Image.new('RGB',(c*s,(len(fs)+c-1)//c*(s+16)),(24,28,38)); d=ImageDraw.Draw(W)
for i,f in enumerate(fs): im=Image.open(f).convert('RGBA').resize((s-8,s-8)); p=(i%c*s+4,i//c*(s+16)); W.paste(im,p,im); d.text((p[0],p[1]+s-8),f.split('/')[-1][:-5],fill=(220,220,220))
W.save(sys.argv[1])
