"""python kopfvergleich.py out.jpg spiel-oder-kopf.glb : head alone beside the sheet, same scale, height and soft light: front, side, back, with a grid every 10 sheet pixels"""
import re; s = open('/home/claude/y/blattpose.py').read() if __import__('os').path.exists('/home/claude/y/blattpose.py') else open(__file__.replace('kopfvergleich', 'blattpose')).read()
exec(s[:s.index("c = bpy.data.objects.new('c'")])
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s_ = bpy.context.scene; s_.collection.objects.link(c); s_.camera = c; c.data.type = 'ORTHO'; F = 5
s_.render.engine = 'CYCLES'; s_.cycles.samples = 32; s_.cycles.use_denoising = True; s_.cycles.max_bounces = 3; s_.view_settings.view_transform = 'Standard'
S = Image.open('/mnt/project-files/footmen/bilder/v3/menschen-yrsa-modellblatt.png').convert('RGB'); from PIL import ImageDraw
W, H = 130, 150; X = Image.new('RGB', (W*F*3+20, H*F*2+10)); y0 = 15
for i, (a, cx, off) in enumerate(((0, 262, 0.), (math.pi/2, 616, 0.), (math.pi, 967, 0.))):
    ls = [lamp(a-.5, .95, 210, 1.6, (1, .95, .88)), lamp(a+.9, .35, 50, 3, (.85, .92, 1)), lamp(a+2.6, .7, 60, 1.5, (.9, .95, 1))]
    c.data.ortho_scale = max(W, H)*K; s_.render.resolution_x, s_.render.resolution_y = W*F, H*F; z = (910-(y0+H/2))*K
    c.location = (5*math.sin(a), -5*math.cos(a), z); c.rotation_euler = (math.pi/2, 0, a); s_.render.filepath = f'{out}{i}.png'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(l) for l in ls]
    r = Image.open(s_.render.filepath).convert('RGBA'); g = Image.new('RGB', r.size, (101, 101, 101)); g.paste(r, (0, 0), r); q = S.crop((cx-W//2, y0, cx+W//2, y0+H)).resize((W*F, H*F), 3)
    for im in (q, g):
        d = ImageDraw.Draw(im)
        for v in range(0, H, 10): d.line((0, v*F, 8 if v % 50 else 18, v*F), fill=(255, 220, 0)); d.line((v*F, 0, v*F, 8 if v % 50 else 18), fill=(255, 220, 0))
    X.paste(q, (i*(W*F+10), 0)); X.paste(g, (i*(W*F+10), H*F+10))
X.save(out, quality=94)
