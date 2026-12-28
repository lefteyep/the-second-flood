"""Painting neben 3D model, gleiche Groesse, senkrechte Kamera, weiches Blattlicht"""
import pickle,bpy,rend,math,numpy as np; from mathutils import Vector,Matrix; from PIL import Image,ImageDraw,ImageFont
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(pickle.load(open('alles_g.pkl','rb')),team=(.004,.135,.100)); rend.studio(); s=bpy.context.scene
bpy.data.objects['fl'].hide_render=True; q=2**-.5; Sh=Image.open('sheet.png').convert('RGB'); k=1/.0053; out=[]; g=ImageFont.load_default(26)
for n,box,d,off,yaw in(('Front',(55,0,790,470),(1,0,0),(420,440),0),('Side',(755,0,1605,470),(0,1,0),(1277,440),90),('Back',(60,430,750,941),(-1,0,0),(405,915),180),('From above',(860,440,1560,941),(q,0,q),(1220,None),0)):
    d=np.array(d); r=np.cross([0,0,1.],d); r/=np.linalg.norm(r); u=np.cross(d,r); x0,y0,x1,y1=box; y0-=55; w,h=x1-x0,y1-y0; ca=((x0+x1)/2-off[0])/k; cb=(off[1]-(y0+y1)/2)/k if off[1] else (770-(y0+y1)/2)/k+.62*q-.42
    rend.light(yaw); c=bpy.data.objects.get('c2') or bpy.data.objects.new('c2',bpy.data.cameras.new('c2'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    s.camera=c; c.data.type='ORTHO'; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w/k; c.location=Vector(r*ca+u*cb+d*8); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.35; s.render.film_transparent=True; s.render.resolution_x,s.render.resolution_y=w,h; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath='/tmp/v.png'; bpy.ops.render.render(write_still=True)
    a=Image.open('/tmp/v.png'); m=Image.new('RGB',(w,h),(112,112,112)); m.paste(a.convert('RGB'),(0,0),a.getchannel('A')); p=Image.new('RGB',(2*w+12,h+36),(24,24,24)); p.paste((112,112,112),(0,36,w,h+36)); p.paste(Sh.crop(box),(0,91)); p.paste(m,(w+12,36)); D=ImageDraw.Draw(p); D.text((8,4),'Painting, '+n.lower(),font=g,fill='white'); D.text((w+20,4),'3D model, '+n.lower(),font=g,fill='white'); out.append(p)
W=max(p.width for p in out); S=Image.new('RGB',(W,sum(p.height+8 for p in out)),(24,24,24)); y=0
for p in out: S.paste(p,((W-p.width)//2,y)); y+=p.height+8
S.save('out/vergleich_g.jpg',quality=91)
