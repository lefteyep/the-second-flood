from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26); o=lambda p:Image.open(p).convert('RGB')
def tafel(out,sp,labels):
    w=[max(x.width for x in s) for s in zip(*sp)]; h=sp[0][0].height; W=sum(w)+10*(len(w)-1); im=Image.new('RGB',(W,(h+44)*len(sp)),(24,24,26)); d=ImageDraw.Draw(im)
    for i,r in enumerate(sp):
        d.text((14,i*(h+44)+7),labels[i],font=f,fill=(235,230,220)); x=0
        for j,q in enumerate(r): im.paste(q,(x,i*(h+44)+44)); x+=w[j]+10
    im.save(out,quality=92); print(out,im.size)
z=lambda p,b,h:(lambda c:c.resize((round(c.width*h/c.height),h),Image.LANCZOS))(o(p).crop(b)); n='heldin-auf-ochse.png'; r='bernsteinruferin.png'; L=['Vorher','Nachher','Gemälde']
tafel('bl/mantel-vorher-nachher.jpg',[[z(p+r,(930,480,1290,930),620),z(p+r,(480,480,900,930),620)] for p in('alt7/','bl/neu/')],L)
g=o('bl/heldin-auf-ochse-gemalt-b.png').resize((1672,941)); g.save('/tmp/g.png')
tafel('bl/maehne-vorher-nachher.jpg',[[z(p,(20,390,300,640),520),z(p,(610,390,900,640),520)] for p in('alt7/'+n,'bl/neu/'+n,'/tmp/g.png')],L)
S='/root/q28/shots/'; tafel('bl/maehne-im-spiel.jpg',[[z(S+'reihe3/9.jpg',(1130,60,1500,640),900),z(S+'neu10/9.jpg',(1130,60,1500,640),900)]],['Im Spiel: links vorher, rechts nachher'])
