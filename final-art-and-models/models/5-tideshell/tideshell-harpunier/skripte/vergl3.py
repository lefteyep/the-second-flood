from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); W=1900
def rows(R,out):
    h=sum(i.height+48 for _,i in R); m=Image.new('RGB',(W,h),(24,26,28)); d=ImageDraw.Draw(m); y=0
    for t,i in R: d.text((20,y+7),t,font=f,fill=(235,230,215)); m.paste(i,(0,y+48)); y+=48+i.height
    m.save(out,quality=90); print(out,m.size)
def fit(L,H,bg):
    m=Image.new('RGB',(W,H),bg); n=len(L)
    for k,i in enumerate(L): i=i.resize((round(i.width*H/i.height),H),3); m.paste(i,(int(W*(k+.5)/n-i.width/2),0))
    return m
op=lambda p:Image.open(p).convert('RGB'); w=lambda i:i.resize((W,round(i.height*W/i.width)),3)
G=w(op('../g5.png').crop((150,170,1850,620)))
def views(h,B,gap): # blank stray neighbours: B=(x0,y0,x1,y1,[white-out rects])
    o=[]
    for x0,y0,x1,y1,bad in B:
        c=h.crop((x0,y0,x1,y1)); g=h.getpixel((5,5))
        for r in bad: c.paste(g,r)
        o.append(c)
    return o
h=op('../bl_h/vorlage-harpunier-final-b.png'); a=fit(views(h,[(8,40,320,830,[(296,600,312,790)]),(306,40,560,830,[(0,0,8,420)]),(612,40,892,830,[])],0),820,h.getpixel((5,5)))
rows([('Painting: harpoon shooter',a),('3D model',w(op('../ch.png').crop((0,20,1902,800)))),('3D model in the game',G)],'../v_h.jpg')
h=op('../paket_k/vorlage-scherenkaempfer.png'); a=fit(views(h,[(8,8,636,436,[]),(646,8,1140,436,[]),(20,452,612,902,[(566,253,592,450)])],0),430,h.getpixel((5,5)))
rows([('Painting: claw fighter',a),('3D model',w(op('../ck.png'))),('3D model in the game',G)],'../v_k.jpg')
h=op('../sheet2.png'); a=fit(views(h,[(20,110,412,880,[]),(385,110,640,880,[(0,0,16,770)]),(630,110,990,880,[])],0),820,h.getpixel((5,5)))
rows([('Painting: soldier',a),('3D model',w(op('../s1.png').crop((0,20,1902,800)))),('3D model in the game',G)],'../v_s.jpg')
