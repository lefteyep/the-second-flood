# Kleine Bildhauer-Bibliothek: Symbole aus 3D-Formen (Cycles), danach malerisch nachbearbeitet.
# Zeichenfläche 0..100 (y nach unten, wie SVG).
import bpy, addon_utils, math, re, numpy as np, os, random
from scipy import ndimage as ni
from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
SC=bpy.context.scene; SC.render.engine='CYCLES'; SC.cycles.device='CPU'; SC.cycles.samples=40; SC.cycles.use_denoising=True
SC.render.threads_mode='FIXED'; SC.render.threads=2
SC.render.resolution_x=SC.render.resolution_y=288; SC.render.film_transparent=True
SC.view_settings.view_transform='Standard'
SC.render.image_settings.file_format='OPEN_EXR' if False else 'PNG'; SC.render.image_settings.color_mode='RGBA'; SC.render.image_settings.color_depth='16'
def xy(p): return ((p[0]-50)/50,(50-p[1])/50)
def hexc(h): 
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [((v+.055)/1.055)**2.4 if v>.04 else v/12.92 for v in c]
_m={}
def mat(col,metal=0.,rough=.5,emit=0.,noise=.35,bump=.25,scale=6.,alpha=1.,col2=None):
    key=(col,metal,rough,emit,noise,bump,scale,alpha,col2)
    if key in _m: return _m[key]
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF'] if 'Principled BSDF' in N else N.new('ShaderNodeBsdfPrincipled')
    c=hexc(col)
    if emit:
        N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=.55+emit*.2
        lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'
        c2=hexc(col2) if col2 else [v+(1-v)*.14 for v in c]
        mx.inputs[6].default_value=(*c2,1); mx.inputs[7].default_value=(*c,1); L.new(lw.outputs['Facing'],mx.inputs[0]); L.new(mx.outputs[2],e.inputs[0])
        if alpha<1:
            t=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); ms.inputs[0].default_value=alpha; L.new(t.outputs[0],ms.inputs[1]); L.new(e.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],o.inputs[0])
        else: L.new(e.outputs[0],o.inputs[0])
        _m[key]=m; return m
    b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=5; L.new(tc.outputs['Object'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68
    d=hexc(col2) if col2 else [v*(1-noise) for v in c]; u=[min(1,v*(1+noise*.6)) for v in c]
    r.color_ramp.elements[0].color=(*d,1); r.color_ramp.elements[1].color=(*u,1)
    L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    _m[key]=m; return m
steel=lambda:mat('#bcc4d0',.88,.34,noise=.22); dsteel=lambda:mat('#7e8794',.8,.4); iron=lambda:mat('#6e6863',.7,.5,scale=9,bump=.6)
gold=lambda:mat('#eebb58',.85,.3); bronze=lambda:mat('#b9823f',.8,.4); bone=lambda:mat('#ddd0a8',0,.5,col2='#a08455'); leather=lambda:mat('#6b4125',0,.55,bump=.5)
wood=lambda:mat('#7a5230',0,.6,bump=.6,scale=9); cloth=lambda c:mat(c,0,.75,bump=.2); hide=lambda:mat('#6f8a3a',0,.45,bump=.8,scale=9); stone=lambda:mat('#8b8c90',0,.75,bump=.9,scale=8); dstone=lambda:mat('#4b4a4c',0,.8,bump=1,scale=7)
glow=lambda c,s=3.,a=1.,c2=None:mat(c,emit=s,alpha=a,col2=c2)
def parse(d,n=14):
    subs=[]; cur=None; pts=[]
    for cmd,args in re.findall(r'([MLCQZ])([^MLCQZ]*)',d):
        v=[float(q) for q in re.findall(r'-?[\d.]+',args)]
        if cmd=='M': pts=[(v[0],v[1])]; subs.append(pts); v=v[2:]; cmd='L'
        if cmd=='L': pts+= [(v[i],v[i+1]) for i in range(0,len(v),2)]
        if cmd=='C':
            for i in range(0,len(v),6):
                p0=pts[-1]; a,b,c=(v[i],v[i+1]),(v[i+2],v[i+3]),(v[i+4],v[i+5])
                for k in range(1,n+1):
                    t=k/n; q=1-t; pts.append(tuple(q**3*p0[j]+3*q*q*t*a[j]+3*q*t*t*b[j]+t**3*c[j] for j in (0,1)))
        if cmd=='Q':
            for i in range(0,len(v),4):
                p0=pts[-1]; a,c=(v[i],v[i+1]),(v[i+2],v[i+3])
                for k in range(1,n+1):
                    t=k/n; q=1-t; pts.append(tuple(q*q*p0[j]+2*q*t*a[j]+t*t*c[j] for j in (0,1)))
    return subs
def place(o,m,z=0,rot=0,at=(50,50),s=1,tilt=(0,0),mir=False):
    if o.data and hasattr(o.data,'materials'): o.data.materials.append(m)
    x,y=xy(at); o.location=(x,y,z); o.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(-rot)); o.scale=(-s if mir else s,s,s); SC.collection.objects.link(o); return o
def P(d,m,z=0,depth=.05,bevel=.035,rot=0,at=(50,50),s=1,mir=False,tilt=(0,0),res=2):
    """Gefüllte Form mit Fase. at = wohin der Punkt 50,50 rückt"""
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=depth; c.bevel_depth=bevel; c.bevel_resolution=res; c.offset=-bevel
    for sub in (parse(d) if isinstance(d,str) else d):
        if math.dist(sub[0],sub[-1])<.3: sub=sub[:-1]
        sp=c.splines.new('POLY'); sp.points.add(len(sub)-1); sp.use_cyclic_u=True
        for i,p in enumerate(sub): sp.points[i].co=(*xy(p),0,1)
    return place(bpy.data.objects.new('o',c),m,z,rot,at,s,tilt,mir)
def path(d,n=28):
    pts=parse(d,14)[0] if isinstance(d,str) else d
    seg=np.cumsum([0]+[math.dist(a,b) for a,b in zip(pts,pts[1:])]); t=np.linspace(0,seg[-1],n); a=np.array(pts); return np.stack([np.interp(t,seg,a[:,0]),np.interp(t,seg,a[:,1])],1)
def T(d,m,r=(3,3),z=0,n=28,zf=None,**k):
    """Schlauch mit veränderlichem Radius r (Liste, in Flächeneinheiten)"""
    p=path(d,n); rr=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r)/50
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=5; c.use_fill_caps=True; sp=c.splines.new('POLY'); sp.points.add(n-1)
    for i in range(n): sp.points[i].co=(*xy(p[i]),zf(i/(n-1)) if zf else 0,1); sp.points[i].radius=rr[i]
    return place(bpy.data.objects.new('o',c),m,z,**k)
def B(d,m,w=(5,5,0),h=.09,z=0,n=30,flat=.0,**k):
    """Klinge entlang eines Pfades mit Grat; w = halbe Breite (oder (links,rechts)-Paare)"""
    p=path(d,n); tn=np.gradient(p,axis=0); tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-9; nr=np.stack([-tn[:,1],tn[:,0]],1)
    W=np.array([q if isinstance(q,tuple) else (q,q) for q in w],float); t=np.linspace(0,1,n); u=np.linspace(0,1,len(w)); wl,wr=np.interp(t,u,W[:,0]),np.interp(t,u,W[:,1])
    V=[];F=[]
    for i in range(n):
        hh=h*min(1,(wl[i]+wr[i])/max(1e-6,(W.sum(1).max()))*1.4)
        a=xy(p[i]+nr[i]*wl[i]); b=xy(p[i]-nr[i]*wr[i]); cc=xy(p[i]+nr[i]*(wl[i]-wr[i])*.15)
        V+=[(*a,0),(*cc,hh),(*b,0),(*cc,-hh)]
    for i in range(n-1):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); me.validate(); me.update()
    return place(bpy.data.objects.new('o',me),m,z,**k)
def _prim(fn,m,smooth=True,**k):
    fn(); o=bpy.context.object; SC.collection.objects.unlink(o) if o.name in SC.collection.objects else None
    for p in o.data.polygons: p.use_smooth=smooth
    return place(o,m,**k)
def Sph(at,r,m,z=0,sc=(1,1,1),**k):
    o=_prim(lambda:bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r/50),m,at=at,z=z,**k); o.scale=sc; return o
def Tor(at,r,t,m,z=0,**k): return _prim(lambda:bpy.ops.mesh.primitive_torus_add(major_radius=r/50,minor_radius=t/50,major_segments=72,minor_segments=14),m,at=at,z=z,**k)
def Ico(at,r,m,z=0,sc=(1,1,1),sub=1,**k):
    o=_prim(lambda:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r/50),m,smooth=False,at=at,z=z,**k); o.scale=sc; return o
def ring_pts(cx,cy,r,a0,a1,n=40): return [(cx+r*math.cos(math.radians(a)),cy-r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def swoosh(cx,cy,r,a0,a1,m,w=(0,5,0),z=0,h=.03,**k): return B(ring_pts(cx,cy,r,a0,a1),m,w,h,z,n=44,**k)
def wing(m,cx=55,cy=55,n=7,a0=78,a1=-60,l0=46,l1=22,w=5.5,z=0,mir=False,m2=None,curl=14,arm=(17,20)):
    """Schwinge: Federn haengen an einem Arm, der vom Koerper nach aussen oben laeuft"""
    X=lambda p:(100-p[0],p[1]) if mir else (p[0],p[1])
    base=lambda t:(cx+arm[0]*(1-t)**.8,cy-arm[1]*math.sin((1-t)*1.4))
    for i in range(n):
        t=i/(n-1); a=math.radians(a0+(a1-a0)*t); L=l0+(l1-l0)*t; bx,by=base(t); a2=a+math.radians(curl)
        p=[X((bx,by)),X((bx+L*.55*math.cos(a),by-L*.55*math.sin(a))),X((bx+L*math.cos(a2),by-L*math.sin(a2)))]
        B(f'M{p[0][0]} {p[0][1]}Q{p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]}',m,(2.5,w*.9,w,w*.75,0),.06,z+.025*(n-i))
    for i in range(n-1):
        t=(i+.5)/(n-1); a=math.radians(a0+(a1-a0)*t); L=(l0+(l1-l0)*t)*.42; bx,by=base(t); q=X((bx,by)); e=X((bx+L*math.cos(a),by-L*math.sin(a)))
        B([q,((q[0]+e[0])/2,(q[1]+e[1])/2),e],m2 or m,(3,w*.85,w*.7,0),.07,z+.025*n+.08+.01*(n-i))
    p=[X(base(t)) for t in np.linspace(1,0,12)]; T(p,m2 or m,(4,3.6,2.8),z+.025*n+.12,n=12)
def light(kind,loc,e,c,size=2):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=size; o=bpy.data.objects.new('l',l); o.location=loc; SC.collection.objects.link(o)
    from mathutils import Vector
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def setup(rim):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    c=bpy.data.cameras.new('c'); c.lens=85; o=bpy.data.objects.new('c',c); o.location=(0,-.55,5.25); o.rotation_euler=(math.radians(6),0,0); SC.collection.objects.link(o); SC.camera=o
    light('key',(-2.2,2.8,3.2),300,(1,.92,.8),1.6); light('rim',(2.8,-1.0,1.4),170,rim,1.2); light('fill',(.3,-.6,5),55,(.85,.9,1),3); light('top',(.6,3.2,-.6),90,(.8,.88,1),1.5)
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); SC.world=w; w.use_nodes=True; N=w.node_tree.nodes; N.clear()
    out=N.new('ShaderNodeOutputWorld'); bg=N.new('ShaderNodeBackground'); r=N.new('ShaderNodeValToRGB'); s=N.new('ShaderNodeSeparateXYZ'); g=N.new('ShaderNodeTexCoord'); L=w.node_tree.links
    mp=N.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; L.new(g.outputs['Generated'],s.inputs[0]); L.new(s.outputs[1],mp.inputs[0]); L.new(mp.outputs[0],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0]); L.new(bg.outputs[0],out.inputs[0]); bg.inputs[1].default_value=1.35
    e=r.color_ramp.elements; e[0].color=(.03,.025,.03,1); e[1].color=(.85,.9,1,1); e[0].position=.3; q=e.new(.55); q.color=(.12,.13,.17,1); q=e.new(.72); q.color=(.5,.55,.65,1)
def kuwahara(a,r=2):
    s=2*r+1; best=None; bv=None
    for dy,dx in ((0,0),(0,r),(r,0),(r,r)):
        sh=lambda q:np.roll(np.roll(q,dy-r//2-r//2,0),dx-r//2-r//2,1)
        m=np.stack([ni.uniform_filter(a[...,c],r+1) for c in range(3)],-1); l=a.mean(-1); v=ni.uniform_filter(l*l,r+1)-ni.uniform_filter(l,r+1)**2
        m,v=sh(m),sh(v)
        if best is None: best,bv=m,v
        else: k=v<bv; best=np.where(k[...,None],m,best); bv=np.where(k,v,bv)
    return best
def h2(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16)/255 for i in (0,2,4)])
def finish(name,bg0,bg1,out,seed=1,halo=.5,transparent=False,size=128,q=88):
    SC.render.filepath='/tmp/icon_%d.png'%os.getpid(); bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(SC.render.filepath,check_existing=False); n=288; A=np.array(im.pixels[:],np.float32).reshape(n,n,4)[::-1]; bpy.data.images.remove(im)
    al=A[...,3:4]; rgb=A[...,:3]
    rgb=np.where(al>0,rgb/np.maximum(al,1e-3),0) if False else rgb
    y,x=np.mgrid[0:n,0:n]/n; rng=np.random.default_rng(seed)
    nz=ni.zoom(rng.normal(size=(9,9)),n/9,order=3)[:n,:n]*.5+ni.zoom(rng.normal(size=(22,22)),n/22+.01,order=3)[:n,:n]*.3
    d=np.clip(np.hypot(x-.46,y-.42)*1.5+nz*.10,0,1)[...,None]; d=d*d*(3-2*d)
    bg=h2(bg0)*(1-d)+h2(bg1)*d
    # Farbschein der leuchtenden Teile
    br=np.clip(rgb-.72,0,None)*al; sat=(rgb.max(-1)-rgb.min(-1))[...,None]; br=br*(0.35+sat)+rgb*al*np.clip(sat-.45,0,1)*.6*(rgb.max(-1,keepdims=True)>.75)
    bl=lambda s:np.stack([ni.gaussian_filter(br[...,c],s) for c in range(3)],-1)
    sh=ni.gaussian_filter(al[...,0],9); sh=np.roll(np.roll(sh,8,0),5,1)[...,None]
    if transparent:
        a=kuwahara(np.where(al>.01,rgb/np.maximum(al,.01),0)); g=a.mean(-1,keepdims=True); a=g+(a-g)*.8; o=np.concatenate([np.clip(a*1.02,0,1),al],-1)
        Image.fromarray((o*255).astype(np.uint8),'RGBA').resize((size,size),Image.LANCZOS).save(f'{out}/{name}.webp',quality=q,method=6); return
    o=bg*(1-.55*sh*(1-halo*.4)); o=o+bl(22)*1.5*halo; o=o*(1-al)+rgb*al; o=o+(bl(3)*.55+bl(9)*.7)*halo
    o=np.clip(o,0,1.15); o=.65*kuwahara(o)+.35*o; o=.75*o+.25*(o+1.2*(o-np.stack([ni.gaussian_filter(o[...,c],1.6) for c in range(3)],-1))*1.6)
    v=np.clip(1.16-.75*np.hypot(x-.5,y-.5)**2*1.9,0,1.1)[...,None]; o=np.clip(o*v,0,1); o=o+(o*o*(3-2*o)-o)*.2
    g=o.mean(-1,keepdims=True); o=g+(o-g)*.84; o=np.where(o>.7,.7+(o-.7)*.72,o)
    Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).resize((size,size),Image.LANCZOS).save(f'{out}/{name}.webp',quality=q,method=6)
