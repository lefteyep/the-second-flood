"""python3 y_haarbild.py level out : front, side, back beside the sheet"""
import sys; import y6_schau as S; from scene import *; from mathutils import Vector
lv=sys.argv[1]; out=sys.argv[2]; clay='clay' in sys.argv
s=S.lade(lv,'haar6/kopf6b'); m=bpy.data.materials['k']; OFF=S.OFF
for n in m.node_tree.nodes:
    if n.type=='TEX_IMAGE': cs=n.image.colorspace_settings.name; fn=os.path.basename(n.image.filepath); n.image=bpy.data.images.load('/root/w/haar6/'+fn); n.image.colorspace_settings.name=cs
mh=m.copy(); b2=mh.node_tree.nodes['Principled BSDF']; b2.inputs['Subsurface Weight'].default_value=0; b2.inputs['Specular IOR Level'].default_value=.35
for a in('haar','zopf'):
    r=np.load(f'haar6/{a}_{lv}.npz'); q=lambda p:np.c_[p[:,0],-p[:,2],p[:,1]]; o=mesh(a,q((r['P']-OFF)*100),np.c_[r['F'],-np.ones(len(r['F']),int)],np.concatenate([r['UV'],np.zeros((len(r['F']),1,2))],1),mats=[mh]); o=o if hasattr(o,'data') else bpy.data.objects[a]
    try: o.data.normals_split_custom_set_from_vertices(q(r['N']))
    except Exception as e: print(e)
if clay:
    c=simple('ton',(.6,.6,.6),.8)
    for o in bpy.data.objects:
        if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(c)
s.view_settings.view_transform='Standard'; world((.2,.2,.205),1.0); area((-60,-85,60),(0,0,0),70,70000,(1,.95,.90)); area((75,-60,30),(0,0,0),70,45000,(.95,.96,1)); area((80,90,70),(0,0,0),60,45000); area((-70,90,50),(0,0,0),60,30000)
c=bpy.data.cameras.new('g'); o=bpy.data.objects.new('g',c); s.collection.objects.link(o); s.camera=o; c.lens_unit='FOV'; c.angle=np.radians(8); c.clip_end=1e4; s.render.resolution_x=s.render.resolution_y=800 if 'gut' in sys.argv else 640; s.render.resolution_percentage=100; A=[]
W=600*.0427   # 600 px of the sheet
for d,t in(((0,-1,0),(0,0,0)),((-1,0,0),(0,-.5,0)) if 0 else ((1,0,0),(0,-.5,0)),((0,1,0),(0,0,0)),((.6,-.75,.25),(0,0,0))):
    d=Vector(d).normalized(); t=Vector(t)+Vector((0,0,2.42-(330-356)*.0427-1.1)); o.location=t+d*(W/2/np.tan(np.radians(4))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',40 if 'gut' in sys.argv else 12); A.append(cv2.resize(cv2.imread('t.png')[:,:,:3],(800,800)))
sh=cv2.imread('/root/y/yrsa-koepfe-b.png'); zc=2.42-(330-356)*.0427-1.1; cy=356-(zc-2.42)/.0427; q=lambda cx:cv2.resize(cv2.copyMakeBorder(sh,100,100,100,100,cv2.BORDER_REPLICATE)[int(cy-200):int(cy+400),int(cx-200):int(cx+400)],(800,800),interpolation=cv2.INTER_CUBIC)
sx=567+(12.6-.5)/.0427; cv2.imwrite(out,np.vstack([np.hstack([q(305),q(sx),q(1385),np.full((800,800,3),110,np.uint8)]),np.hstack(A)]))

if 'nah' in sys.argv:
    s.render.resolution_x=s.render.resolution_y=640
    for i,(d,t_,w) in enumerate((((.25,-1,.15),(1.5,-8,8.5),9),((1,-.15,.05),(6,0,1),13))):
        d=Vector(d).normalized(); t_=Vector(t_); o.location=t_+d*(w/2/np.tan(np.radians(4))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',12); cv2.imwrite(f'nah{i}.png',cv2.imread('t.png')[:,:,:3])
    cv2.imwrite('nah.jpg',np.hstack([cv2.imread('nah0.png'),cv2.imread('nah1.png')]))
