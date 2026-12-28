"""Cycles pictures of parts. scene(parts,...) parts: dict(v,f,C (n x 3 linear colour) or uv+img, rough, metal, sm)"""
import bpy,numpy as np,math
from mathutils import Vector,Matrix
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def me_(name,v,f,uv=None,nor=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,'f').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.uv.foreach_set('vector',np.asarray(uv,'f')[f.ravel()].ravel() if len(uv)==len(v) else np.asarray(uv,'f').ravel())
    if nor is not None: me.normals_split_custom_set_from_vertices(np.asarray(nor,'f'))
    return me
def ob(me): o=bpy.data.objects.new(me.name,me); bpy.context.collection.objects.link(o); return o
def attr(me,n,a): x=me.attributes.new(n,'FLOAT_COLOR','POINT'); a=np.asarray(a,'f'); a=np.c_[a,np.ones(len(a),'f')] if a.shape[1]==3 else a; x.data.foreach_set('color',a.ravel())
def mat(name,tex=None,vc=True,rough=.8,metal=0.,nor=None,orm=None,emit=0,nstr=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=.3; L=nt.links.new; c=None
    if vc: a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='C'; c=a.outputs[0]
    if vc: 
        e=nt.nodes.new('ShaderNodeAttribute'); e.attribute_name='M'; s=nt.nodes.new('ShaderNodeSeparateColor'); L(e.outputs[0],s.inputs[0]); L(s.outputs[0],b.inputs['Roughness']); L(s.outputs[1],b.inputs['Metallic']); g=s.outputs[2]
    if tex is not None:
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=tex
        if c is None: c=i.outputs[0]
        else: x=nt.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(c,x.inputs[1]); L(i.outputs[0],x.inputs[2]); c=x.outputs[0]
    L(c,b.inputs['Base Color'])
    if vc: L(c,b.inputs['Emission Color']); L(g,b.inputs['Emission Strength'])
    if nor is not None: i=nt.nodes.new('ShaderNodeTexImage'); i.image=nor; n=nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value=nstr; L(i.outputs[0],n.inputs[1]); L(n.outputs[0],b.inputs['Normal'])
    if orm is not None: i=nt.nodes.new('ShaderNodeTexImage'); i.image=orm; s=nt.nodes.new('ShaderNodeSeparateColor'); L(i.outputs[0],s.inputs[0]); L(s.outputs[1],b.inputs['Roughness']); L(s.outputs[2],b.inputs['Metallic'])
    return m
def image(name,a,srgb=True):
    a=np.asarray(a,'f'); h,w=a.shape[:2]; i=bpy.data.images.new(name,w,h,alpha=False,float_buffer=False); i.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; i.pixels.foreach_set(np.dstack([a[...,:3],np.ones((h,w),'f')])[::-1].ravel()); i.update(); i.pack(); return i
def light(bg=(.105,.105,.105),sun=3.2,fill=.9):
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; B=nt.nodes['Background']; B.inputs[0].default_value=(.75,.8,.9,1); B.inputs[1].default_value=fill; B2=nt.nodes.new('ShaderNodeBackground'); B2.inputs[0].default_value=(*bg,1); p=nt.nodes.new('ShaderNodeLightPath'); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(p.outputs[0],x.inputs[0]); nt.links.new(B.outputs[0],x.inputs[1]); nt.links.new(B2.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['World Output'].inputs[0])
    l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.12; l.color=(1,.95,.86); o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); return o
def shot(path,yaw,pitch,target,dist=12,height=2.6,res=(900,700),spp=32,ortho=True,sun=None):
    """yaw 0 = camera sees the animal from the front, 90 = its left side"""
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); a,e=math.radians(yaw),math.radians(pitch); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); t=Vector(target); o.location=t+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.type='ORTHO' if ortho else 'PERSP'; c.ortho_scale=height*max(1,res[0]/res[1]); c.angle=math.radians(30); c.clip_end=200
    sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='Standard'; sc.render.filepath=path
    if sun: s=Vector((math.cos(a+sun[0])*math.cos(sun[1]),math.sin(a+sun[0])*math.cos(sun[1]),math.sin(sun[1]))); q=[x for x in bpy.data.objects if x.type=='LIGHT'][0]; q.rotation_euler=s.to_track_quat('Z','Y').to_euler()
    sc.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG'; bpy.ops.render.render(write_still=True)
