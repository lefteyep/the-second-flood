"""Material, Licht, Kamera und Pruefbilder (Blender/Cycles) fuer die Untoten."""
import bpy, numpy as np, math, os, mathutils
def hexc(h): h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)+(1,)
# name: grund, zweitton, rau, metall, Fleckgroesse, Relief(mm), Relief-Feinheit, Kantenfarbe, Kantenstaerke, Schmutzfarbe, Schmutz, weiteres
MATS={
 'bone':   dict(a='#C4B898',b='#96825F',rough=.55,metal=0,f=14,bump=.5,bf=150,edge='#E2D9BE',ew=.45,dirt='#2E2418',dw=.95,sss=.04),
 'bonedark':dict(a='#8D7F64',b='#5F5139',rough=.6,metal=0,f=14,bump=.5,bf=140,edge='#B9AE93',ew=.4,dirt='#1D1710',dw=.95),
 'iron':   dict(a='#5C606B',b='#393C45',rough=.42,metal=.9,f=16,bump=.35,bf=90,edge='#A4A9B0',ew=.85,dirt='#17130F',dw=.8,rust=.25),
 'scale':  dict(a='#80848D',b='#4D5059',rough=.40,metal=.92,f=9,bump=.3,bf=110,edge='#B9BDC2',ew=.9,dirt='#14110E',dw=.9,rust=.22,rnd=.35),
 'silver': dict(a='#B4B5B2',b='#62646A',rough=.33,metal=1,f=20,bump=.25,bf=120,edge='#E4DFCF',ew=.85,dirt='#15130F',dw=.95),
 'steel':  dict(a='#8A8E93',b='#55585D',rough=.33,metal=1,f=18,bump=.3,bf=100,edge='#D8DBDD',ew=.8,dirt='#1A1511',dw=.7,rust=.35),
 'wood':   dict(a='#46392F',b='#29211C',rough=.68,metal=0,f=10,bump=.5,bf=70,edge='#7D6B57',ew=.6,dirt='#0E0B09',dw=.9,aniso=1),
 'paint':  dict(a='#58445F',b='#3A2E40',rough=.6,metal=0,f=12,bump=.4,bf=70,edge='#83705D',ew=.9,dirt='#120E12',dw=.85,chip='#40342B',team=1),
 'cloth':  dict(a='#4F4058',b='#2F2636',stain=.75,rough=.88,metal=0,f=7,bump=.35,bf=420,edge='#8B7594',ew=.35,dirt='#171019',dw=.6,sheen=.35,team=1),
 'shroud': dict(a='#8F877A',b='#5B5348',stain=.7,rough=.9,metal=0,f=7,bump=.4,bf=420,edge='#B5AD9E',ew=.35,dirt='#1E1914',dw=.7,sheen=.3),
 'under':  dict(a='#2C2726',b='#191615',rough=.85,metal=0,f=20,bump=.4,bf=300,edge='#4A423E',ew=.3,dirt='#080707',dw=.6),
 'leather':dict(a='#4A372A',b='#2A1F18',rough=.55,metal=0,f=24,bump=.5,bf=220,edge='#80634B',ew=.7,dirt='#0F0B08',dw=.85),
 'wax':    dict(a='#D9D0B6',b='#B8AB8A',rough=.38,metal=0,f=18,bump=.12,bf=60,edge='#EFE8D2',ew=.3,dirt='#6B5C42',dw=.5,sss=.35),
 'seal':   dict(a='#5A2136',b='#3A1424',rough=.35,metal=0,f=30,bump=.15,bf=80,edge='#8A4158',ew=.6,dirt='#16070D',dw=.6,sss=.1),
 'parch':  dict(a='#B7A684',b='#8C7A59',rough=.8,metal=0,f=30,bump=.2,bf=200,edge='#D8CBAA',ew=.4,dirt='#3B2E1C',dw=.7),
 'slate':  dict(a='#4A4D56',b='#2C2E35',rough=.7,metal=0,f=6,bump=.8,bf=60,edge='#83868E',ew=.75,dirt='#131316',dw=.85),
 'skin':   dict(a='#9C978C',b='#77716A',rough=.5,metal=0,f=12,bump=.25,bf=260,edge='#B8B2A5',ew=.25,dirt='#3A302C',dw=.7,sss=.12),
 'hair':   dict(a='#8D8A85',b='#5A5753',rough=.5,metal=0,f=30,bump=.3,bf=200,edge='#B9B6B0',ew=.4,dirt='#1D1B19',dw=.8),
 'flame':  dict(emit='#C4D6D0',es=22),
 'glow':   dict(emit='#C4D6D0',es=5),
}
def material(name,H=1.9,team=None):
    d=MATS[name];m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;N.clear()
    def nd(k,**kw):
        n=N.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(n,a,b)
        return n
    out=nd('OutputMaterial')
    if 'emit' in d:
        e=nd('Emission');e.inputs[0].default_value=hexc(d['emit']);e.inputs[1].default_value=d['es'];L.new(e.outputs[0],out.inputs[0]);return m
    def math_(op,a,b=None,c=None,clamp=False):
        n=nd('Math',operation=op,use_clamp=clamp)
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    def ramp(x,a,b): n=nd('MapRange',interpolation_type='SMOOTHSTEP');L.new(x,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=nd('MixRGB',blend_type=mode)
        for i,x in enumerate((f,a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            elif isinstance(x,tuple): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    co=nd('TexCoord').outputs['Object'];geo=nd('NewGeometry')
    def noise(f,det=5,r=.55,v=co):
        n=nd('TexNoise');L.new(v,n.inputs['Vector']);n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=r;return n.outputs[0]
    a,b=d['a'],d['b']
    if team and d.get('team'): a,b=team,None
    A=hexc(a);B=hexc(b) if b else tuple(x*.45 for x in A[:3])+(1,)
    big=noise(d['f']);fine=noise(d['bf'],4)
    c=mix(ramp(big,.32,.68),A,B)
    if d.get('rnd'):
        r=math_('MULTIPLY_ADD',geo.outputs['Random Per Island'],d['rnd']*2,1-d['rnd']);n=nd('CombineColor');[L.new(r,n.inputs[i]) for i in range(3)];c=mix(1.,c,n.outputs[0],'MULTIPLY')
    if d.get('chip'): c=mix(ramp(math_('ADD',noise(16,8,.7),math_('MULTIPLY',geo.outputs['Pointiness'],.25)),.665,.70),c,hexc(d['chip']))
    if d.get('rust'): c=mix(math_('MULTIPLY',ramp(noise(11,8,.68),.54,.7),d['rust']*2.2,clamp=True),c,hexc('#4B3020'))
    ao=nd('AmbientOcclusion',samples=3,only_local=False);ao.inputs['Distance'].default_value=.035
    cav=math_('SUBTRACT',1,ramp(ao.outputs['AO'],.25,.95));cav=math_('MULTIPLY',cav,math_('MULTIPLY_ADD',fine,.8,.55),clamp=True)
    c=mix(math_('MULTIPLY',cav,d['dw'],clamp=True),c,hexc(d['dirt']))
    ed=ramp(math_('MULTIPLY_ADD',big,.05,geo.outputs['Pointiness']),.545,.60);c=mix(math_('MULTIPLY',ed,d['ew']),c,hexc(d['edge']))
    if d.get('stain'):   # Erdflecken, unten mehr
        pz=nd('SeparateXYZ');L.new(co,pz.inputs[0]);st=math_('MULTIPLY_ADD',pz.outputs[2],-.16/H*1.9,noise(5,9,.68));c=mix(math_('MULTIPLY',ramp(st,.30,.47),d['stain'],clamp=True),c,hexc('#2A241F'))
    # hell oben, dunkel und schlammig unten
    z=nd('SeparateXYZ');L.new(geo.outputs['Position'],z.inputs[0]);zz=z.outputs[2]
    g=nd('MapRange');L.new(zz,g.inputs[0]);g.inputs[1].default_value=0;g.inputs[2].default_value=H*.85;g.inputs[3].default_value=.50;g.inputs[4].default_value=1.12
    n=nd('CombineColor');[L.new(g.outputs[0],n.inputs[i]) for i in range(3)];c=mix(1.,c,n.outputs[0],'MULTIPLY')
    mud=math_('SUBTRACT',1,ramp(math_('MULTIPLY_ADD',big,-.35,zz),-.12,.12*H/1.9));c=mix(math_('MULTIPLY',mud,.6),c,hexc('#3A3128'))
    p=nd('BsdfPrincipled');L.new(c,p.inputs['Base Color']);I=p.inputs
    ro=math_('MULTIPLY_ADD',fine,.28,d['rough']-.14);ro=math_('MULTIPLY_ADD',cav,.3,ro);ro=math_('MULTIPLY_ADD',ed,-.1*d['ew'],ro,clamp=True);L.new(ro,I['Roughness'])
    if d['metal']: L.new(math_('MULTIPLY',math_('MULTIPLY_ADD',cav,-.6,1),d['metal']),I['Metallic'])
    if d.get('sss'): I['Subsurface Weight'].default_value=d['sss'];I['Subsurface Radius'].default_value=(.012,.008,.005)
    if d.get('sheen'): I['Sheen Weight'].default_value=d['sheen'];I['Sheen Roughness'].default_value=.4
    v=co
    if d.get('aniso'): mp=nd('Mapping');L.new(co,mp.inputs[0]);mp.inputs['Scale'].default_value=(1,1,.08);v=mp.outputs[0]
    bp=nd('Bump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=d['bump']*.001;L.new(noise(d['bf'],5,.6,v),bp.inputs['Height']);L.new(bp.outputs[0],I['Normal'])
    L.new(p.outputs[0],out.inputs[0]);return m
def obj(name,m,mat,bone=''):
    v,f=m;me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());n=len(f)
    me.loops.add(n*3);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32))
    me.update(calc_edges=True);me.shade_smooth();me.materials.append(mat);o=bpy.data.objects.new(name,me);o['bone']=bone;bpy.context.scene.collection.objects.link(o);return o
def scene(parts,H=1.9,team=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);ms={}
    for n,mat,bone,m in parts:
        if mat not in ms: ms[mat]=material(mat,H,team)
        obj(n,m,ms[mat],bone)
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5
    sc.render.use_persistent_data=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.45
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.36,.40,.46,1);b.inputs[1].default_value=.55
    k=H/1.9*2.2;pr=[(.01,0),(7,0)]+[(7+3*math.sin(x*math.pi/20),3-3*math.cos(x*math.pi/20)) for x in range(1,11)]+[(10,14)];n=96;a=np.arange(n)*2*np.pi/n   # Hohlkehle
    v=np.concatenate([np.stack([r*k*np.cos(a),r*k*np.sin(a),0*a+z*k],-1) for r,z in pr]).astype(np.float32);f=[]
    for j in range(len(pr)-1):
        for i in range(n): A,B,C,D=j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i;f+=[(A,B,C),(A,C,D)]
    gm=bpy.data.materials.new('g');gm.use_nodes=True;p=gm.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(.36,.40,.46,1);p.inputs['Emission Strength'].default_value=.13;p.inputs['Base Color'].default_value=(.15,.15,.155,1);p.inputs['Roughness'].default_value=.95
    o=obj('boden',(v,np.array(f,np.int32)),gm);o.visible_shadow=False
def light(yaw,H):
    """Licht wandert mit der Kamera, gleiche Werte wie bei den Elfen"""
    k=H/1.9
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    for az,el,size,e,col in((-42,42,1.6,340,(1,.86,.70)),(55,15,3,60,(.70,.82,1)),(155,38,1.2,260,(.80,.88,1)),(-150,25,1.2,130,(1,.80,.6))):
        l=bpy.data.lights.new('l','AREA');l.energy=e*k*k;l.size=size*k;l.color=col;nt=l.node_tree
        if nt and not nt.links: nt.nodes.clear();E=nt.nodes.new('ShaderNodeEmission');O=nt.nodes.new('ShaderNodeOutputLight');nt.links.new(E.outputs[0],O.inputs[0])
        o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);a=math.radians(yaw+az);el=math.radians(el);T=mathutils.Vector((0,0,.58*H))
        o.location=T+mathutils.Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*5*k;o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler()
VIEWS={'vorn':(0,6),'dreiviertel':(-32,10),'links':(90,6),'rechts':(-90,6),'hinten':(180,8),'hinten34':(142,14),'spiel':(-25,57)}
def shot(path,view,H=1.9,res=(900,1200),spp=48,target=None,span=None,lens=85,az=None,el=None):
    sc=bpy.context.scene
    if view: az,el=VIEWS[view]
    light(az,H);target=target or (0,0,H*.5);span=span or H*1.18;a,e=math.radians(az),math.radians(el)
    cam=bpy.data.objects.get('cam')
    if not cam: cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
    cam.data.lens=lens;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;dist=span*lens/36;d=mathutils.Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
    cam.location=mathutils.Vector(target)+d*dist;cam.rotation_euler=d.to_track_quat('Z','Y').to_euler();cam.data.clip_end=200
    sc.render.resolution_x,sc.render.resolution_y=res;sc.cycles.samples=spp;sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=15;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
def strip(paths,out,q=92):
    from PIL import Image
    im=[Image.open(p).convert('RGB') for p in paths];h=min(i.height for i in im);im=[i.resize((i.width*h//i.height,h)) for i in im];r=Image.new('RGB',(sum(i.width for i in im),h));x=0
    for i in im: r.paste(i,(x,0));x+=i.width
    r.save(out,quality=q)
