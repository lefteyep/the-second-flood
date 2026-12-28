"""python skripte/kopfprobe.py [Ziel.jpg] [ganz] : Selkas Kopf (oder ganze Figur) aus ~/un27 in den weitesten Haltungen der Bewegungsdatei"""
import sys,os,json,numpy as np,bpy
sys.path.insert(0,os.path.expanduser('~/un/skripte'));sys.argv,ar=sys.argv[:1],sys.argv[1:]
from PIL import Image,ImageDraw
import struct
b=open(os.path.expanduser('~/un27/Mourner.fig'),'rb').read();n,k=struct.unpack_from('<II',b,16);o=24;P,J,W=(np.frombuffer(b,'<f4',n*3,o+i*n*12).reshape(-1,3) for i in range(3));o+=n*36;F=np.frombuffer(b,'<i4',k*3,o).reshape(-1,3);o+=k*12;U=np.frombuffer(b,'<f4',k*6,o).reshape(-1,2)
J=J.astype(int);P=P*(.01,-.01,.01);G=np.stack([P[:,1],P[:,2],P[:,0]],1);D='/mnt/project-files/footmen/modelle/bewegungen/untote/fertig/Mourner'
if os.environ.get('BANK'): D=os.environ['BANK']
C={c['name']:c for c in json.load(open(D+'.json'))['clips']};A=np.fromfile(D+'.bin','<f4').reshape(-1,27,3,4);R=np.einsum('nji,njk->nik',A[:,4,:,:3],A[:,5,:,:3]);an=np.degrees(np.arctan2(R[:,2,1],R[:,1,1]))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x=sc.render.resolution_y=480;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.4,1)
me=bpy.data.meshes.new('m');me.from_pydata(np.zeros((n,3)).tolist(),[],F.tolist());me.uv_layers.new().data.foreach_set('uv',(U*(1,-1)+(0,1)).astype(np.float32).ravel());me.shade_smooth();ob=bpy.data.objects.new('m',me);sc.collection.objects.link(ob);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.expanduser('~/un27/T_Mourner_C.png'));t.image.alpha_mode='CHANNEL_PACKED';bs=nt.nodes['Principled BSDF'];nt.links.new(t.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8;me.materials.append(m)
s=bpy.data.lights.new('s','SUN');s.energy=2.5;so=bpy.data.objects.new('s',s);so.rotation_euler=(.8,.3,.9);sc.collection.objects.link(so);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';ganz='ganz' in ar;cam.data.ortho_scale=3.4 if ganz else .75
from mathutils import Vector
B=[]
for c in ('idle','attack5','cast','ult','panic','swept','block1','death'):
    q=C[c];s0=q['start'];i=s0+int(np.argmax(an[s0:s0+q['frames']]));M=A[i];w_=W/W.sum(1,keepdims=True);X=sum(w_[:,[a]]*(np.einsum('nij,nj->ni',M[J[:,a],:,:3],G)+M[J[:,a],:,3]) for a in range(3));V=np.stack([X[:,2],X[:,0],X[:,1]],1);me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.update()
    hr=M[4][:,:3];vorn=hr@np.array([0,0,1.]);vorn=np.array([vorn[2],vorn[0],vorn[1]]);z=V[(J[:,0]==4)&(W[:,0]>.9)].mean(0) if not ganz else np.array([V[:,0].mean(),V[:,1].mean(),1.25])
    d=vorn*(1,1,.0) if c!='death' else np.array([.4,0,1.]);d=d/np.linalg.norm(d);d=d*.85+np.array([0,.0,.42]);d/=np.linalg.norm(d);x=np.cross((0,0,1),d);d=d*.94+x/np.linalg.norm(x)*.34;d/=np.linalg.norm(d);cam.location=Vector(z+d*5);cam.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath='/tmp/kp.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/kp.png').convert('RGB');ImageDraw.Draw(im).text((8,8),f'{c} +{an[i]:.0f}',fill=(255,255,0));B.append(im)
o=Image.new('RGB',(1920,960));[o.paste(x,((i%4)*480,(i//4)*480)) for i,x in enumerate(B)];o.save(ar[0] if ar else '/tmp/kopfprobe.jpg',quality=90)
