"""python3 glbsicht.py tam|orv yaw el cz width out : finest level of the packed figure in rest pose, one-sided as the game draws it"""
import sys,bpy,tv,numpy as np
k=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'/root/w/ex_{k}/roh.glb'); M=[o for o in bpy.data.objects if o.type=='MESH']; M.sort(key=lambda o:-len(o.data.polygons)); print([(o.name,len(o.data.polygons)) for o in M][:4])
for o in M[1:]: bpy.data.objects.remove(o)
if len(sys.argv)>7:
    import bank; a=bank.mats(k,*sys.argv[7].split(':')); o=M[0]; import srig; N=srig.names(k); g=[N.index(x.name) if x.name in N else -1 for x in o.vertex_groups]; n=len(o.data.vertices); o.modifiers.clear(); mw=np.array(o.matrix_world); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; W=np.zeros((n,len(N)))
    for q in o.data.vertices:
        for e in q.groups: W[q.index,g[e.group]]+=e.weight
    f=np.stack([-v[:,1],v[:,0],v[:,2]],1); T=np.einsum('nb,bij->nij',W/W.sum(1,keepdims=True),a); f=np.einsum('nij,nj->ni',T[...,:3],f)+T[...,3]; v=np.stack([f[:,1],-f[:,0],f[:,2]],1); o.parent=None; o.matrix_world=np.eye(4).tolist(); o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
for m in bpy.data.materials:
    nt=m.node_tree; g=nt.nodes.new('ShaderNodeNewGeometry'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; s=out.inputs[0].links[0].from_socket; nt.links.new(g.outputs['Backfacing'],x.inputs[0]); nt.links.new(s,x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],out.inputs[0])
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=False; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[1].default_value=6.; s.render.film_transparent=False
y,e,cz,w=map(float,sys.argv[2:6]); tv.V['q']=(y,e,0,cz,w,w); tv.shot('q',900/w,sys.argv[6])
