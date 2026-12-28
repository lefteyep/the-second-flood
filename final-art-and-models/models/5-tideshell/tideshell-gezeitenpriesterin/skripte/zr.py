import sys,pickle,bpy,rend; bpy.ops.wm.read_factory_settings(use_empty=True)
P=pickle.load(open('teile.pkl','rb')); rend.build(P,team=(.004,.09,.065)); rend.studio()
for n,y,e in(('v',0,2),('s',90,2),('h',180,2),('o',0,50)): rend.shot(f'out/r_{n}.jpg',y,1.05,2.3,e,(700,1100),tgt=(0,0))
from PIL import Image
S=Image.new('RGB',(2800,1100)); [S.paste(Image.open(f'out/r_{n}.jpg'),(i*700,0)) for i,n in enumerate('vsho')]; S.save('out/vier.jpg',quality=90)
