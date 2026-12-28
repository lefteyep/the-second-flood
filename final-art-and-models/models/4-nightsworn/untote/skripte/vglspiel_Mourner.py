"""python skripte/vglspiel_Mourner.py [Ziel.jpg] : oben gemaltes Blatt, unten die fertige Spielfigur (~/un27, 27 Gelenke, Ruhehaltung) mit violetter Teamfarbe, gleicher Massstab"""
import sys,os,struct,math,numpy as np,bpy
ar=sys.argv[1:]
from PIL import Image,ImageDraw,ImageFont,ImageOps
from mathutils import Vector
b=open(os.path.expanduser('~/un27/Mourner.fig'),'rb').read();n,k=struct.unpack_from('<II',b,16);o=24;P=np.frombuffer(b,'<f4',n*3,o).reshape(-1,3)*(.01,-.01,.01);o+=n*36;F=np.frombuffer(b,'<i4',k*3,o).reshape(-1,3);o+=k*12;U=np.frombuffer(b,'<f4',k*6,o).reshape(-1,2)
T=lambda c:os.path.expanduser(f'~/un27/T_Mourner_{c}.png')
C=np.asarray(Image.open(T('C'))).astype(np.float32)/255;l=np.where(C[...,:3]<=.04045,C[...,:3]/12.92,((C[...,:3]+.055)/1.055)**2.4);t=C[...,3:];l=l*(1-t)+l*t*np.array([.80,.22,.86],np.float32);l=np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-8)**(1/2.4)-.055);Image.fromarray((l.clip(0,1)*255).astype(np.uint8)).save('/tmp/vc.png')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.render.resolution_x=sc.render.resolution_y=1882;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.30,.32,1);sc.render.film_transparent=True
me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],F.tolist());me.uv_layers.new().data.foreach_set('uv',(U*(1,-1)+(0,1)).astype(np.float32).ravel());me.shade_smooth();ob=bpy.data.objects.new('m',me);sc.collection.objects.link(ob);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.75
a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load('/tmp/vc.png');nt.links.new(a.outputs[0],bs.inputs['Base Color'])
im=np.asarray(Image.open(T('N')).convert('RGB')).copy();im[...,1]=255-im[...,1];Image.fromarray(im).save('/tmp/vn.png');a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load('/tmp/vn.png');a.image.colorspace_settings.name='Non-Color';nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(a.outputs[0],nm.inputs[1]);nt.links.new(nm.outputs[0],bs.inputs['Normal']);me.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';so=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));so.data.energy=2.6;so.data.angle=.3;sc.collection.objects.link(so)
H=941;K=340.;zm=(905-H/2)/K;W=(440,400,450,440);S=Image.open('/root/un/blatt/Mourner.png').convert('RGB');A=Image.new('RGB',(sum(W),2*H+120),(116,116,116));d=ImageDraw.Draw(A);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
for i,(az,el,c,fl) in enumerate(((0,0,228,0),(-90,0,640,1),(180,0,1050,0),(-18,50,1452,0))):
    r=lambda az,el:Vector((math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
    v=r(az,el);z=zm if not el else 1.25;cam.location=Vector((0,0,z))+v*8;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=H/K if not el else 3.0;so.rotation_euler=(-r(az-35,max(el,0)+38)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath='/tmp/v.png';bpy.ops.render.render(write_still=True);R=Image.open('/tmp/v.png').resize((H,H),3);X=sum(W[:i]);w=W[i];a=max(c-w//2,0);A.paste(S.crop((a,0,min(c+w//2,1672),H)),(X+a-(c-w//2),60))
    if fl: R=ImageOps.mirror(R);x0=470+(c-580)-w//2
    elif az==180: x0=470+(c-1029)-w//2
    else: x0=470-w//2
    q=R.crop((x0,0,x0+w,H));A.paste(q,(X,H+120),q)
for y,t in((10,'Painting'),(H+70,'3D model')): d.text((20,y),t,font=f,fill=(240,240,240))
A.save(ar[0] if ar else '/tmp/paulo.jpg',quality=92)
