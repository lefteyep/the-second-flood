import sys; from PIL import Image
o,*rows=sys.argv[1:]; R=[]
for r in rows:
    I=[Image.open('/root/anim/tier/s_hyena/%s.jpg'%x) for x in r.split(',')]; m=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I))); x=0
    for i in I: m.paste(i,(x,0)); x+=i.width
    R.append(m)
W=max(i.width for i in R); m=Image.new('RGB',(W,sum(i.height for i in R))); y=0
for i in R: m.paste(i,(0,y)); y+=i.height
m.save(o)
