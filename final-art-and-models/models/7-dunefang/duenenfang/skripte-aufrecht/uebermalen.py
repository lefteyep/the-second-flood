"""python3 uebermalen.py base Name outdir : sheets for painting over the finished 3D figure.
Rest pose, no perspective, even light: <out>/1-front-back.png, 2-sides.png, 3-head.png (1536 x 1024 each) and views.json, which uebermalen_zurueck.py needs to put the paint back."""
import sys,json,os,bpy,numpy as np; from mathutils import Vector; from PIL import Image
base,name,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True); W,H=768,1024
import importlib; mod_=importlib.import_module(dict(hyk='game_hy',salz='game_salz',wolf='game_wolf',werf='game_werf',rufer='game_rufer')[base])
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f'glb/{base}_voll.glb'); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; arm.data.pose_position='REST'; me=next(o for o in bpy.data.objects if o.name=='LOD0')
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=o is not me
for m in bpy.data.materials:      # ochre where the team mask is, as on the painted sheets
    if not m.use_nodes: continue
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    for q in list(b.inputs['Alpha'].links): nt.links.remove(q)
    b.inputs['Alpha'].default_value=1; b.inputs['Specular IOR Level'].default_value=.25; l=b.inputs['Base Color'].links
    for k in('Metallic',): [nt.links.remove(q) for q in list(b.inputs[k].links)]; b.inputs[k].default_value=0
    if l: so=l[0].from_socket; mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; tx=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and 'base' in n.image.name); nt.links.new(tx.outputs['Alpha'],mx.inputs[0]); nt.links.new(so,mx.inputs[1]); mx.inputs[2].default_value=(2.0,.85,.07,1); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
if os.environ.get('TEX'):      # look at a new colour texture without building the file again
    for m in bpy.data.materials:
        for n_ in(m.node_tree.nodes if m.use_nodes else ()):
            if n_.type=='TEX_IMAGE' and n_.image and 'base' in n_.image.name: n_.image=bpy.data.images.load(os.environ['TEX']); n_.image.alpha_mode='CHANNEL_PACKED'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; g=w.node_tree.nodes['Background']; g.inputs[0].default_value=(1,1,1,1); g.inputs[1].default_value=1.0
dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); n=len(ev.data.vertices); P=np.empty(n*3,'f4'); ev.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)@np.array(me.matrix_world.to_3x3()).T+np.array(me.matrix_world.translation)
hb=np.array(mod_.R.head['head'],float); hb=hb/100 if np.abs(hb).max()>20 else hb; lo,hi=P.min(0),P.max(0)
c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); s.collection.objects.link(k); s.camera=k; c.type='ORTHO'; c.sensor_fit='VERTICAL'
s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.film_transparent=True; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'; V=[]
G2B=lambda v:np.array([v[1],-v[0],v[2]])      # game axes (x forward, y left) to the imported file
def view(yaw,head):
    a=np.radians(yaw); D=np.array([np.cos(a),np.sin(a),0]); R=np.array([-np.sin(a),np.cos(a),0])
    if head: h=.86*(1.3 if base=='salz' else 1.); ce=np.array([hb[0]+(.06 if yaw else 0),hb[1],hb[2]+.03])
    else: zt=min(hi[2],hb[2]+(.62 if base=='salz' else .48)); h=(zt-lo[2])*1.05; ce=np.array([hb[0]-.22,0,(zt+lo[2])/2])      # body as large as possible, a long weapon may leave the picture
    k.location=Vector(G2B(ce+D*12)); k.rotation_euler=(-Vector(G2B(D))).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=h; f=f'/tmp/u{os.getpid()}.png'; s.render.filepath=f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGBA'),dict(yaw=yaw,centre=ce.tolist(),height=float(h))
for sheet,vs in(('1-front-back',((0,0),(180,0))),('2-sides',((90,0),(-90,0))),('3-head',((0,1),(60,1)))):
    o=Image.new('RGB',(2*W,H),(142,142,142))
    for i,(y,h) in enumerate(vs): im,d=view(y,h); o.paste(im,(i*W,0),im); V.append(dict(sheet=sheet,x=i*W,**d))
    o.save(f'{out}/{sheet}.png')
json.dump(dict(name=name,size=[W,H],views=V),open(f'{out}/views.json','w'),indent=1); print('ok',name,lo.round(2),hi.round(2))
