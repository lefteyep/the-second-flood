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
r=[];X=900;sp=max(np.ptp(v[:,2])*1.06,np.ptp(v[:,0]),np.ptp(v[:,1]))
for a in(0,90,180):
    p=f'/tmp/{name}_p{a}.png';studio.light=(lambda L:lambda y,H_:(L(y,H_),[setattr(o.data,'energy',o.data.energy*.45) for o in bpy.data.objects if o.type=='LIGHT']))(LI);alt(p,None,H,(X,X),24,target=(float((v[:,0].max()+v[:,0].min())/2),float((v[:,1].max()+v[:,1].min())/2),float(v[:,2].max()/2)),span=sp*1.04,lens=400,az=a,el=0);r.append(Image.open(p).convert('RGBA'))
bl=Image.open(sys.argv[3]).convert('RGB');A=np.asarray(bl).astype(int);bg=np.median(A[:60].reshape(-1,3),0).astype(int);m=(np.abs(A-bg).max(2)>26);sp_=m.sum(0)>3;k=[];i=0
while i<len(sp_):
    if sp_[i]:
        j=i
        while j<len(sp_) and sp_[j:j+9].any(): j+=1
        if j-i>70: k.append((i,j))
        i=j
    i+=1
k=k[:3] if len(k)>2 else [tuple(int(q) for q in t.split('-')) for t in os.environ['SPALTEN'].split(',')];ys=np.nonzero(m[:,k[0][0]:k[0][1]].any(1))[0];y0,y1=ys[0],ys[-1];h=720;q=h/(y1-y0);print(k,y0,y1)
u=[]
for im in r:
    bb=im.getbbox();u.append(im.crop(bb))
hm=u[0].height;WI=1700;o=Image.new('RGB',(WI,2*(h+110)),tuple(int(c) for c in bg));d=ImageDraw.Draw(o);F_=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
for n_,(ti,L) in enumerate((('Painting',[bl.crop((a,max(0,y0-6),b,min(bl.height,y1+6))) for a,b in k]),('3D model',u))):
    qq=q if n_==0 else h/hm;L=[im.resize((int(im.width*qq),int(im.height*qq)),3) for im in L];g=(WI-sum(i.width for i in L))//4;x=g;Y=n_*(h+110)+80
    for im in L: o.paste(im,(x,Y+h-im.height if n_ else Y),im if im.mode=='RGBA' else None);x+=im.width+g
    d.text((30,n_*(h+110)+22),ti,font=F_,fill=(245,245,245))
o.save(f'{B}/out/{name}_paulo.jpg',quality=92)
