"""python blaetter.py <Figur> <Zielordner> [123] : gleichmaessig beleuchtete Blaetter der Skulptur zum Uebermalen, mit Masken und Kameras (Form wie methode/malerei-zurueck/flach.py).
Blatt 1 Koerper gerade, 2 Schild und Waffe, 3 Koerper 45 Grad von oben."""
import sys,os,pickle,json,importlib,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio
from mathutils import Matrix,Vector
from PIL import Image
name,OUT=sys.argv[1:3];ONLY=sys.argv[3] if len(sys.argv)>3 else '123';os.makedirs(OUT,exist_ok=True);D=os.environ.get('DETAIL','1.8');B=os.path.expanduser('~/un');W,H,BG=1672,941,128
m=importlib.import_module('fig_'+name);studio.MATS.update(getattr(m,'MATS',{}));P=list(pickle.load(open(f'{B}/cache/{name}_{D}.pkl','rb')).values());import skelett;P=skelett.mass(m,P)
item=lambda b:lambda p:p[2]==b
sh=[p for p in P if p[2]=='itemL'];sw=[p for p in P if p[2]=='itemR'];body=[p for p in P if p[2] not in('itemL','itemR')]
studio.scene(P,m.H);sc=bpy.context.scene;bpy.data.objects.remove(bpy.data.objects['boden'])
b=sc.world.node_tree.nodes['Background'];b.inputs[0].default_value=(1,1,1,1);b.inputs[1].default_value=1.15
for mt in bpy.data.materials:
    if not mt.node_tree: continue
    for n in mt.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            for k in('Metallic','Specular IOR Level','Sheen Weight','Subsurface Weight'):
                for l in list(n.inputs[k].links): mt.node_tree.links.remove(l)
                n.inputs[k].default_value=0
sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.cycles.samples=24;sc.cycles.max_bounces=2;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;c.data.type='ORTHO';nrm=lambda v:v/np.linalg.norm(v)
def blatt(views,nm,gap=14):
    dims=[]
    for lb,L,d,up in views:
        d=nrm(np.array(d,float));r=nrm(np.cross(np.array(up,float),d));u=np.cross(d,r);V=np.concatenate([p[3][0] for p in L]);a,q=V@r,V@u;dims.append((r,u,d,a.min(),a.max(),q.min(),q.max()))
    S=min((W-gap*(len(views)+1))/sum(q[4]-q[3] for q in dims),(H-2*gap)/max(q[6]-q[5] for q in dims));im=Image.new('RGB',(W,H),(BG,)*3);ma=Image.new('L',(W,H),0);x=(W-S*sum(q[4]-q[3] for q in dims)-gap*(len(views)-1))/2;cams=[]
    for (lb,L,_,_),(r,u,d,a0,a1,b0,b1) in zip(views,dims):
        ns={p[0] for p in L}
        for o in bpy.data.objects:
            if o.type=='MESH': o.hide_render=o.name not in ns
        w,h=int(np.ceil((a1-a0)*S))+4,int(np.ceil((b1-b0)*S))+4;ca,cb=(a0+a1)/2,(b0+b1)/2;X=int(round(x-2));Y=(H-h)//2;sc.render.resolution_x,sc.render.resolution_y=w,h;c.data.sensor_fit='HORIZONTAL';c.data.ortho_scale=w/S;c.location=Vector(r*ca+u*cb+d*6);c.rotation_euler=Matrix((r,u,d)).transposed().to_euler();f=f'/tmp/_bl{os.getpid()}.png';sc.render.filepath=f;bpy.ops.render.render(write_still=True)
        t=Image.open(f).convert('RGBA');im.paste(t.convert('RGB'),(X,Y),t.getchannel('A'));ma.paste(t.getchannel('A').point(lambda v:255 if v>127 else 0),(X,Y));cams.append(dict(name=lb,rechts=list(r),hoch=list(u),blick=list(d),px_je_m=S,mitte_px=[X+w/2,Y+h/2],mitte_m=[float(ca),float(cb)],kasten=[X,Y,X+w,Y+h]));x+=(a1-a0)*S+gap
    im.save(f'{OUT}/{nm}.png');ma.save(f'{OUT}/{nm}-maske.png');json.dump(cams,open(f'{OUT}/{nm}-kameras.json','w'),indent=1);print(nm,'Massstab',round(S,1),flush=True)
Z=(0,0,1);q_=2**-.5
if '1' in ONLY: blatt([('vorn',body,(1,0,0),Z),('hinten',body,(-1,0,0),Z),('links',body,(0,1,0),Z),('rechts',body,(0,-1,0),Z)],'blatt1-koerper')
if '2' in ONLY and not hasattr(m,'SWR'): L_=sh+sw;blatt([('ding-vorn',L_,(1,0,0),Z),('ding-hinten',L_,(-1,0,0),Z),('ding-links',L_,(0,1,0),Z),('ding-rechts',L_,(0,-1,0),Z)],'blatt2-waffen',24)
if '2' in ONLY and hasattr(m,'SWR'): n=getattr(m,'SCHILDN',(q_,q_,0));k=m.SWR;blatt([('schild-vorn',sh,n,Z),('schild-innen',sh,tuple(-np.array(n)),Z),('schwert-a',sw,k[:,2],-k[:,1]),('schwert-b',sw,-k[:,2],-k[:,1])],'blatt2-schild-schwert',24)
if '3' in ONLY: blatt([('schraeg-vorn',body,(q_,0,q_),Z),('schraeg-hinten',body,(-q_,0,q_),Z),('schraeg-links',body,(0,q_,q_),Z),('schraeg-rechts',body,(0,-q_,q_),Z)],'blatt3-schraeg-von-oben')
