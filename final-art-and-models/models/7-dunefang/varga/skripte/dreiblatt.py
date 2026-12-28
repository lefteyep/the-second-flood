# painting | before | now, four rows; python3 dreiblatt.py OUT
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
s=cv2.imread('/root/v/ref/sheet.png'); a=cv2.imread('/root/v/v5/probe-3.2.jpg'); b=cv2.imread('/root/v/v5/a8-3.2.jpg'); oa=cv2.imread('/root/v/q29/shots/o9/a.jpg'); na=cv2.imread('/root/v/q29/shots/n9/a.jpg')
W=640; f=1.045
def cut(im,cx,cy,w,h):
    H=int(W*h/w); x,y=int(cx-w/2),int(cy-h/2); x=max(0,min(x,im.shape[1]-int(w))); y=max(0,min(y,im.shape[0]-int(h)))
    return cv2.resize(im[y:y+int(h),x:x+int(w)],(W,H),interpolation=cv2.INTER_CUBIC)
S=lambda cx,cy,w,h:cut(s,cx*f,cy*f,w*f,h*f)
rows=[('Whole upper body',S(240,175,340,238),cut(a,855,620,740,518),cut(b,855,620,740,518)),
('Eyes and snout',S(222,130,110,77),cut(a,765,625,230,161),cut(b,765,625,230,161)),
('Arm',S(765,205,170,102),cut(a,1090,640,280,168),cut(b,1090,640,280,168)),
('Banner and net from behind',S(265,660,520,416),cut(oa,600,320,480,384),cut(na,600,320,480,384))]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24); out=[]
h=Image.new('RGB',(W*3+16,46),(24,24,26)); d=ImageDraw.Draw(h)
for i,t in enumerate(('Painting','Before','Now')): d.text((i*(W+8)+14,8),t,font=F,fill=(235,225,205))
out.append(np.array(h)[...,::-1])
for t,*c in rows:
    c=[cv2.resize(x,(W,c[1].shape[0])) for x in c]
    g=np.full((c[0].shape[0],8,3),24,'u1'); r=np.hstack([c[0],g,c[1],g,c[2]]); l=Image.new('RGB',(r.shape[1],38),(24,24,26)); ImageDraw.Draw(l).text((14,5),t,font=F.font_variant(size=20),fill=(170,165,155)); out+=[np.array(l)[...,::-1],r]
cv2.imwrite(sys.argv[1],np.vstack(out),[1,92])
