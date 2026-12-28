"""Volles Modell mit echtem Relief als .glb: python3 -W ignore voll.py <1|2|3|ruine> <Abstand der Punkte in m> <Ziel.glb>"""
import sys, numpy as np, bpy
import rend, ao
st, ziel, aus = sys.argv[1], float(sys.argv[2]), sys.argv[3]
m, _ = rend.alles(st); H = np.load('out/atlas.npz')['H'].astype(np.float32); d = m.fein(H, ziel); del H; print(st, 'Dreiecke', len(d['F'])*2, 'Punkte', len(d['P']))
g = m.spiel(); from scipy.spatial import cKDTree
a = ao.schatten(g['P'], g['N'], g); w, i = cKDTree(g['P']).query(d['P'], 3, workers=2); w = 1/(w+.02); a = (a[i]*w).sum(1)/w.sum(1)      # Eckenschatten vom Spielnetz
bpy.ops.wm.read_factory_settings(use_empty=True); P = d['P']; F = d['F']; me = bpy.data.meshes.new('Nightsworn'); V = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).astype(np.float32)
me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
U = d['U']/rend.N; U[:, 1] = 1-U[:, 1]; me.uv_layers.new(name='uv').data.foreach_set('uv', U[F.ravel()].astype(np.float32).ravel()); c = np.ones((len(V), 4), np.float32); c[:, :3] = (d['T']*a)[:, None]; me.color_attributes.new('ton', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel())
o = bpy.data.objects.new('Nightsworn', me); bpy.context.scene.collection.objects.link(o); mat = bpy.data.materials.new('nightsworn'); mat.use_nodes = True; nt = mat.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(rend.os.path.abspath('out/atlas_c.png')); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; me.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=aus, export_format='GLB', export_draco_mesh_compression_enable=True, export_draco_position_quantization=16, export_draco_texcoord_quantization=14, export_image_format='JPEG', export_jpeg_quality=92, export_vertex_color='ACTIVE')
