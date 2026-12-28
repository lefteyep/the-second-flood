import sys,pickle,bpy,rend; bpy.ops.wm.read_factory_settings(use_empty=True)
P=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'teile.pkl','rb')); rend.build(P,team=(.004,.135,.135)); rend.studio()
for n,y,e in(('v',0,4),('s',90,4),('h',180,4),('o',0,42)): rend.shot(f'out/r_{n}.jpg',y,1.25,4.4 if n!='o' else 4.9,e,(1000,640),tgt=(0,0))
from PIL import Image
S=Image.new('RGB',(2000,1280)); [S.paste(Image.open(f'out/r_{n}.jpg'),((i%2)*1000,(i//2)*640)) for i,n in enumerate('vsho')]; S.save('out/vier.jpg',quality=90)
