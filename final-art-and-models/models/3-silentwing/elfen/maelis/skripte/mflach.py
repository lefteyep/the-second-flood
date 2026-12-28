"""python mflach.py folder sheet(1|2|3) [q] : evenly lit orthographic sheets of Maelis for painting over, with masks and cameras (after flach.py of the Footman).
1 whole figure front/back/left/right, 2 the same without cape, long hair, braids and wide sleeves, 3 whole figure from 45 degrees above, 4 staff."""
import sys, json, os, numpy as np, bpy, maelis, rend
from mathutils import Vector, Matrix
from PIL import Image
from ek import nrm
W, H, BG = 1672, 941, 128
if __name__ == '__main__': OUT, B, Q = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else .35; os.makedirs(OUT, exist_ok=True)
A = lambda *a: np.array(a, float)
AUSSEN = ('cape', 'hairloose', 'wide', 'braid')
def ingroup(p, g):
    n, w = p.name, str(getattr(p, 'wf', ''))
    if p.name in ('head', 'hand', 'hair') or n in ('eye',): return False
    if n in ('staff', 'light') or str(p.bone).startswith('item'): return g == 'stab' and n != 'light'
    return g == 'alles' or (g == 'innen' and not any(k in n or k in w for k in AUSSEN))
def scene(L):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in L: p.team = 0*p.team; p.metal = 0*p.metal; p.rough = 0*p.rough+1; p.glow = 0*p.glow
    rend.build(L); s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = 1.15
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value = 0
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.engine = 'CYCLES'; s.cycles.samples = 32; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.use_persistent_data = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; return s, c
def sheet_(views, name, gap=14):
    dims = []
    for lb, L, d, up in views:
        d = nrm(A(*d)); r = nrm(np.cross(A(*up), d)); u = np.cross(d, r); V = np.concatenate([p.v for p in L]); a, b = V@r, V@u; dims.append((r, u, d, a.min(), a.max(), b.min(), b.max()))
    S = min((W-gap*(len(views)+1))/sum(q[4]-q[3] for q in dims), (H-2*gap)/max(q[6]-q[5] for q in dims)); im = Image.new('RGB', (W, H), (BG,)*3); ma = Image.new('L', (W, H), 0); x = (W-S*sum(q[4]-q[3] for q in dims)-gap*(len(views)-1))/2; cams = []; last = None
    for (lb, L, _, _), (r, u, d, a0, a1, b0, b1) in zip(views, dims):
        if last is not L: s, c = scene(L); last = L
        w, h = int(np.ceil((a1-a0)*S))+4, int(np.ceil((b1-b0)*S))+4; ca, cb = (a0+a1)/2, (b0+b1)/2; X = int(round(x-2)); Y = (H-h)//2; s.render.resolution_x, s.render.resolution_y = w, h; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = w/S; c.location = Vector(r*ca+u*cb+d*6); c.rotation_euler = Matrix((r, u, d)).transposed().to_euler(); f = f'/tmp/_fl{B}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True)
        t = Image.open(f).convert('RGBA'); im.paste(t.convert('RGB'), (X, Y), t.getchannel('A')); ma.paste(t.getchannel('A').point(lambda v: 255 if v > 127 else 0), (X, Y)); cams.append(dict(name=lb, gruppe=GR, rechts=list(r), hoch=list(u), blick=list(d), px_je_m=S, mitte_px=[X+w/2, Y+h/2], mitte_m=[ca, cb], kasten=[X, Y, X+w, Y+h])); x += (a1-a0)*S+gap
    im.save(f'{OUT}/{name}.png'); ma.save(f'{OUT}/{name}-maske.png'); json.dump(cams, open(f'{OUT}/{name}-kameras.json', 'w'), indent=1); print(name, 'px per sheet pixel', round(S*maelis.K, 2))
if __name__ == '__main__':
    Z = (0, 0, 1); q_ = 2**-.5; P = maelis.make(Q, None, 'offen', head=False, weapon=(A(0, -4., 1.2), (0, 0, 1))); GR = {'1': 'alles', '2': 'innen', '3': 'alles', '4': 'stab'}[B]; b = [p.copy() for p in P if ingroup(p, GR)]
    if B in '12': sheet_([('vorn', b, (1, 0, 0), Z), ('hinten', b, (-1, 0, 0), Z), ('links', b, (0, 1, 0), Z), ('rechts', b, (0, -1, 0), Z)], {'1': 'blatt1-ganze-figur', '2': 'blatt2-ohne-umhang'}[B])
    if B == '3': sheet_([('schraeg-vorn', b, (q_, 0, q_), Z), ('schraeg-hinten', b, (-q_, 0, q_), Z), ('schraeg-links', b, (0, q_, q_), Z), ('schraeg-rechts', b, (0, -q_, q_), Z)], 'blatt3-schraeg-von-oben')
    if B == '4': Y = (0, -1, 0); sheet_([('stab-vorn', b, (1, 0, 0), Z), ('stab-hinten', b, (-1, 0, 0), Z), ('stab-links', b, (0, 1, 0), Z), ('stab-rechts', b, (0, -1, 0), Z)], 'blatt4-stab')
