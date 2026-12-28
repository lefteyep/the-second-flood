"""python paulo.py <Figur> <Blatt.png> : out/<Figur>_paulo.jpg, oben Gemaelde (Painting), unten Spielmodell mit fertigen Bildern (3D model), gleiche Reihenfolge vorn, Seite, hinten."""
import sys,os
sys.argv=[sys.argv[0],sys.argv[1],'halt',*sys.argv[2:]]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from spiel import *
import math,mathutils
from PIL import Image,ImageDraw,ImageFont
v,f,W,uv,fl=pickle.load(open(f'{B}/cache/{name}_spiel.pkl','rb'));os.environ.setdefault('FARBE','#583459')
kit.start(name);alt=studio.shot;LI=studio.light;studio.shot=lambda p,a,H_,F,s:None;studio.strip=lambda *a,**k:None;vergleich(v,f,uv,());studio.shot=alt
# Leuchten wie im Spiel statt zwoelffach; durchscheinende Geister wie in spiel-patch (Rauheit 0 = Geist, O.B = Dichte, weicher Rand ueber den Blickwinkel)
nt=bpy.data.materials['s'].node_tree;Q=lambda k:nt.nodes.new('ShaderNode'+k);K=nt.links.new;pb=nt.nodes['Principled BSDF']
for x in nt.nodes:
    if x.type=='MATH' and abs(x.inputs[1].default_value-12)<1e-3: x.inputs[1].default_value=float(os.environ.get('GLUT','3.6'))
def ma(op,a,b): x=Q('Math');x.operation=op;x.use_clamp=op!='POWER';[K(q_,x.inputs[i]) if hasattr(q_,'links') else setattr(x.inputs[i],'default_value',q_) for i,q_ in enumerate((a,b))];return x.outputs[0]
if os.environ.get('GEIST','1')=='1':
    ro=pb.inputs['Roughness'].links[0].from_socket;me=pb.inputs['Metallic'].links[0].from_socket;gs=ma('LESS_THAN',ro,.03);lw=Q('LayerWeight');lw.inputs[0].default_value=.5
    nv=ma('SUBTRACT',1.,lw.outputs['Facing']);al=ma('MULTIPLY',ma('MULTIPLY',ma('POWER',nv,1.4),.80),me);inv=ma('SUBTRACT',1.,gs);K(ma('ADD',inv,ma('MULTIPLY',gs,al)),pb.inputs['Alpha']);K(ma('MULTIPLY',me,inv),pb.inputs['Metallic']);K(ma('MAXIMUM',ro,ma('MULTIPLY',gs,.9)),pb.inputs['Roughness'])
sc=bpy.context.scene;bpy.data.objects.remove(bpy.data.objects['boden']);sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=float(os.environ.get('HELL','-.25'));b_=sc.world.node_tree.nodes['Background'];b_.inputs[0].default_value=(1,1,1,1);b_.inputs[1].default_value=.75;sc.render.image_settings.color_mode='RGBA'
import mathutils
for n_,(a,e,t,sp_) in enumerate([(-20,10,(.5,-.35,2.0),1.05),(20,8,(.2,0,1.75),1.1)] if name=='Necromancer' else [(8,6,(.1,.05,2.15),1.5),(125,12,(-.1,0,2.2),1.5)]):
    studio.light=(lambda L:lambda y,H_:(L(y,H_),[setattr(o.data,'energy',o.data.energy*.45) for o in bpy.data.objects if o.type=='LIGHT']))(LI) if n_==0 else studio.light;p=f'/tmp/{name}_n{n_}.png';alt(p,None,H,(800,800),14,target=t,span=sp_,lens=200,az=a,el=e)
o=Image.new('RGBA',(1600,800),(105,105,108,255));[o.alpha_composite(Image.open(f'/tmp/{name}_n{k}.png').convert('RGBA'),(800*k,0)) for k in(0,1)];o.convert('RGB').save(f'{B}/out/{name}_nah.png')
