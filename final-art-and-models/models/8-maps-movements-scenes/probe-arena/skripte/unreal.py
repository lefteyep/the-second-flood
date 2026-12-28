"""Unreal-Paket: feine Netze als GLB (fuer Nanite), Texturen als PNG, Aufstellung als JSON in Unreal-Achsen (cm, links)"""
import sys,os,json,pickle,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,cv2,geo,scene; from geo import mesh; from mathutils import Matrix,Euler
Z='/root/w/unreal/'; os.makedirs(Z+'texturen',exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; scene.banner_tex(); K=scene.kit(); low,high=pickle.load(open('/root/w/out/kit/kit.pkl','rb')); mats={}
def mat(n): 
    if n not in mats: mats[n]=bpy.data.materials.new('M_'+n)
    return mats[n]
def exp(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=Z+name+'.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=False,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    for o in obs: bpy.data.objects.remove(o)
obs=[]
for n,me in K.items():
    if n in high: p,f,uv,g=high[n]; me=mesh('SM_'+n,p,f,uv.reshape(-1,2),mat(g))
    else: me.name='SM_'+n; g='laub' if n.startswith(('Laub','Tanne','Busch','Gras')) and not n.endswith('_Holz') else 'holz' if n.endswith('_Holz') else n.lower(); me.materials.clear(); me.materials.append(mat(g))
    o=bpy.data.objects.new('SM_'+n,me); sc.collection.objects.link(o); obs.append(o)
exp('bausatz',obs)
for n in('disc','arm','land'): me=scene.groundmesh(n,mat('boden_'+n)); me.name='SM_Boden_'+n; o=bpy.data.objects.new(me.name,me); sc.collection.objects.link(o); exp('boden_'+n,[o])
# Blender (rechts, m, z oben) -> Unreal (links, cm): y spiegeln. Drehung als Quaternion.
R={}; WR=Matrix.Rotation(scene.WR,4,'Z')
def add(n,m,g): l,q,s=m.decompose(); R.setdefault(g,{}).setdefault('SM_'+n,[]).append([round(v,4) for v in(l.x*100,-l.y*100,l.z*100,-q.x,q.y,-q.z,q.w,s.x,s.y,s.z)])
for n,x,y,z,rx,ry,rz,a,b,c,g in scene.layout():
    m=Matrix.LocRotScale((x,y,z),Euler((rx,ry,rz)),(a,b,c))
    for k in(range(4) if g=='land' else(0,)): add(n,Matrix.Rotation(k*np.pi/2,4,'Z')@WR@m,'dreh' if g=='dreh' else 'fest')
add('Boden_disc',WR,'dreh')
for a in scene.ARMS: add('Boden_arm',WR@Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,0,-.03)),'dreh')
for k in range(4): q=Matrix.Rotation(k*np.pi/2,4,'Z')@WR; add('Boden_land',q,'fest'); add('Boden_arm',q@Matrix.Translation((30.2,0,.03)),'fest')
json.dump(R,open(Z+'aufstellung.json','w'),separators=(',',':'))
for f in os.listdir(scene.OUT):
    if f.endswith('.png') and f.startswith('T_'): shutil.copy(scene.OUT+f,Z+'texturen/'+f)
for g in('stein','fels'): shutil.copy(f'/root/w/out/kit/T_{g}_CK.png',Z+f'texturen/T_{g}_C.png')
shutil.copy('/root/w/out/kit/T_metall_C.png',Z+'texturen/T_metall_C.png')
print({g:sum(len(v) for v in d.values()) for g,d in R.items()},'Netze',len(K)+3)
