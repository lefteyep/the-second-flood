import sys,pickle,bpy,rend,math; bpy.ops.wm.read_factory_settings(use_empty=True)
from PIL import Image,ImageDraw,ImageFont
P=pickle.load(open('gemalt.pkl','rb')); rend.build(P,team=(.003,.105,.09)); rend.studio(); B=Image.open('blatt.png').convert('RGB')
for n,y,e in(('v',0,2),('s',90,2),('h',180,2)): rend.shot(f'out/m_{n}.jpg',y,1.065,2.2,e,(700,840),tgt=(0,0))
rend.shot('out/m_k.jpg',22,1.62,.62,3,(760,760)); rend.shot('out/m_o.jpg',20,1.05,2.3,50,(760,760))
S=Image.new('RGB',(3000,2000)); f=ImageFont.load_default(44); d=ImageDraw.Draw(S)
for i,(n,x) in enumerate((('v',224),('s',585),('h',937))): w=196; q=B.crop((x-w,8,x+w,922)); S.paste(q.resize((857*392//914*1,857)).resize((int(1000*392/914),1000)),(i*1000,0)); a=Image.open(f'out/m_{n}.jpg'); S.paste(a.convert('RGB').resize((833,1000)).crop((130,0,700,1000)),(i*1000+429,0))
S.paste(Image.open('out/m_k.jpg').resize((1000,1000)),(0,1000)); S.paste(Image.open('out/m_o.jpg').resize((1000,1000)),(1000,1000)); S.paste(B.crop((130,110,350,330)).resize((1000,1000)),(2000,1000)); d.text((20,20),'Painting',font=f,fill='white'); d.text((560,20),'3D model',font=f,fill='white'); d.text((20,1010),'3D model',font=f,fill='white'); d.text((1020,1010),'3D model, from the game angle',font=f,fill='white'); d.text((2020,1010),'Painting',font=f,fill='white'); S.save('out/vergleich.jpg',quality=90)
