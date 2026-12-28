import bpy, numpy as np, math
def build(parts, team=(.02,.09,.32)):
    """All parts -> one mesh with colour attributes."""
    vs=[];fs=[];o=0
    q3=[];q4=[]
    for p in parts:
        (q3 if p.f.shape[1]==3 else q4).append(p.f+o); o+=len(p.v)
    v=np.concatenate([p.v for p in parts]); f3=np.concatenate(q3) if q3 else np.zeros((0,3),int); f4=np.concatenate(q4) if q4 else np.zeros((0,4),int)
    dg=f4[:,2]==f4[:,3]; f3=np.r_[f3,f4[dg][:,:3]]; f4=f4[~dg]
    me=bpy.data.meshes.new('fig'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel())
    li=np.r_[f3.ravel(),f4.ravel()].astype('i'); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li)
    st=np.r_[np.arange(len(f3))*3,len(f3)*3+np.arange(len(f4))*4].astype('i'); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start',st)
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(st),bool))
    C=np.concatenate([p.col for p in parts]); t=np.concatenate([p.team for p in parts])[:,None]
    C=C*(1-t)+t*(np.asarray(team)*(.35+.65*C.mean(1,keepdims=True)/.27))
    if any(hasattr(p,'nn') for p in parts):
        me.normals_split_custom_set_from_vertices(np.concatenate([p.nn if hasattr(p,'nn') else p.normals() for p in parts]).astype('f'))
    a=me.attributes.new('C','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(C))].astype('f').ravel())
    M=np.stack([np.concatenate([getattr(p,k) for p in parts]) for k in ('rough','metal','glow')],1)
    a=me.attributes.new('M','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[M,np.ones(len(C))].astype('f').ravel())
    o=bpy.data.objects.new('fig',me); bpy.context.scene.collection.objects.link(o)
    m=bpy.data.materials.new('fig'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links.new
    c=nt.nodes.new('ShaderNodeAttribute'); c.attribute_name='C'; k=nt.nodes.new('ShaderNodeAttribute'); k.attribute_name='M'; s=nt.nodes.new('ShaderNodeSeparateColor')
    L(k.outputs['Color'],s.inputs[0]); L(c.outputs['Color'],b.inputs['Base Color']); L(s.outputs[0],b.inputs['Roughness']); L(s.outputs[1],b.inputs['Metallic'])
    L(c.outputs['Color'],b.inputs['Emission Color']); L(s.outputs[2],b.inputs['Emission Strength'])
    if any(hasattr(p,'nn') for p in parts):
        H=np.concatenate([p.nn if hasattr(p,'nn') else 0*p.v for p in parts]).astype('f'); a=me.attributes.new('NN','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',H.ravel()); h=nt.nodes.new('ShaderNodeAttribute'); h.attribute_name='NN'; ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(h.outputs['Vector'],ln.inputs[0]); g=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; vi=[i for i in mx.inputs if i.type=='VECTOR']; sc=nt.nodes.new('ShaderNodeMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=.6; L(ln.outputs['Value'],sc.inputs[0]); L(sc.outputs[0],mx.inputs[0]); L(g.outputs['Normal'],vi[0]); L(h.outputs['Vector'],vi[1]); L([o for o in mx.outputs if o.type=='VECTOR'][0],b.inputs['Normal']); out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); L(c.outputs['Color'],tr.inputs[0]); ms=nt.nodes.new('ShaderNodeMixShader'); s2=nt.nodes.new('ShaderNodeMath'); s2.operation='MULTIPLY'; s2.inputs[1].default_value=.42; L(ln.outputs['Value'],s2.inputs[0]); L(s2.outputs[0],ms.inputs[0]); L(b.outputs[0],ms.inputs[1]); L(tr.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0])
    m.cycles.emission_sampling='NONE'; me.materials.append(m); print('verts',len(v),'faces',len(st)); return o
def sky(w):
    # soft studio: bright above, dark band at the horizon, warm floor light; camera sees plain grey
    nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Generated'],s.inputs[0]); m=N('ShaderNodeMapRange'); m.inputs[1].default_value=-1; L(s.outputs[2],m.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.16,.13,.10,1); e[1].position=1; e[1].color=(1.05,1.08,1.14,1)
    for p,c in ((.47,(.10,.095,.09,1)),(.53,(.16,.17,.19,1)),(.70,(.48,.50,.54,1))): x=e.new(p); x.color=c
    L(m.outputs[0],r.inputs[0]); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixRGB'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(r.outputs[0],mx.inputs[1]); mx.inputs[2].default_value=(.17,.17,.175,1); L(mx.outputs[0],w.node_tree.nodes['Background'].inputs[0])
def studio(bg=.13):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.36,.40,.46,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55; sky(w)
    n=96; pr=[(.0001,0),(22,0)]+[(22+3*math.sin(x*math.pi/20),3-3*math.cos(x*math.pi/20)) for x in range(1,11)]+[(25,30)]
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in pr for i in range(n)]; Fc=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]
    me=bpy.data.meshes.new('fl'); me.from_pydata(V,[],Fc); me.polygons.foreach_set('use_smooth',[True]*len(Fc)); fl=bpy.data.objects.new('fl',me); s.collection.objects.link(fl); fl.visible_shadow=False
    m=bpy.data.materials.new('fl'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(bg,bg,bg*1.03,1); b.inputs['Roughness'].default_value=.9; me.materials.append(m)
def fixn(l):
    nt=l.node_tree
    if nt and not nt.links:
        nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputLight'); nt.links.new(e.outputs[0],o.inputs[0])
def light(yaw):
    """Key/fill/rim that follow the camera yaw (degrees, 0 = camera on +X)."""
    from mathutils import Vector
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    def area(az,el,dist,size,e,col):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; fixn(l); o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o)
        a=math.radians(yaw+az); el=math.radians(el); T=Vector((0,0,1.1)); p=T+Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*dist; o.location=p; o.rotation_euler=(T-p).to_track_quat('-Z','Y').to_euler()
    area(-42,42,5,1.6,300,(1,.84,.66)); area(55,15,5,3,42,(.70,.82,1)); area(155,38,5,1.2,230,(.80,.88,1)); area(-150,25,5,1.2,110,(1,.80,.6))
def shot(path,yaw,z=1.1,h=2.6,el=4,res=(900,1350),spp=int(__import__('os').environ.get('SPP','24')),tgt=(0,0)):
    from mathutils import Vector
    s=bpy.context.scene; light(yaw); c=bpy.data.objects.get('cam')
    if not c: c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c
    c.data.lens=85; c.data.sensor_fit='VERTICAL'; c.data.sensor_height=24; d=h/2/math.tan(math.atan(12/85)); a=math.radians(yaw); e=math.radians(el); T=Vector((tgt[0],tgt[1],z))
    c.location=T+Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*d; c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
    import os; k_=float(os.environ.get('RS','1')); res=(int(res[0]*k_),int(res[1]*k_)); s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.04; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0
    s.render.resolution_x,s.render.resolution_y=res; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=92; s.render.filepath=path; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('shot',path[-8:],round(time.time()-t,1),flush=True)
