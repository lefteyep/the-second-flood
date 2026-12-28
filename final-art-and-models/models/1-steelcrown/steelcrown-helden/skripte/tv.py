"""python tv.py <fig> <q> <views> [only=a,b] [clay] : ortho check pictures o_<v>.png. Env S px per cm, SPP"""
import sys,os,math,time,importlib,numpy as np,bpy,rend; from mathutils import Vector
def setup(P,clay=False,team=(.017,.028,.055)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in P:
        t=p.team[:,None]; l=(p.col@np.array([.2126,.7152,.0722]))[:,None]/.125
        p.col=p.col*(1-t)+t*np.array(team)*np.clip(l,.2,3); p.team=0*p.team
        if clay: p.col=np.full_like(p.col,.32); p.metal=0*p.metal; p.rough=np.full(len(p.v),.75); p.glow=0*p.glow
    o=rend.build(P); s=bpy.context.scene; next(n for n in bpy.data.materials['fig'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.3
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.42; s.render.engine='CYCLES'; s.cycles.samples=int(os.environ.get('SPP','14')); s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.use_persistent_data=True; return o
#        yaw el  centre(d or f , z)  size(w,h) cm
V={'f':(0,0,0,99,120,208),'s':(90,0,0,99,120,208),'b':(180,0,0,99,120,208),'r':(-90,0,0,99,120,208),'q':(38,8,0,99,130,208),'g':(-25,50,0,95,170,190),'bq':(150,20,0,99,130,208),'hf':(0,0,0,178,42,46),'hs':(90,0,0,178,42,46),'hq':(40,5,0,178,42,46),'cf':(0,0,0,145,84,90),'cs':(90,0,0,145,84,90),'cb':(180,0,0,145,84,90),'cq':(45,20,0,145,90,90)}
def shot(v,S,name=None):
    yaw,el,cx,cz,w,h=V[v]; s=bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
    a,e=math.radians(yaw),math.radians(el); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); r=Vector((-math.sin(a),math.cos(a),0)); T=Vector((-.012,0,cz/100))+r*(cx/100); c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w/100; c.location=T+d*8; c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); f=Vector((math.cos(a),math.sin(a),0))
    for x,y,z,E,sz in((-1.7,2.4,2.9,115,1.6),(1.9,2.,1.7,38,2.2),(.9,-2.2,3.,70,1.)):
        l=bpy.data.lights.new('l','AREA'); l.energy=E; l.size=sz; rend.fixn(l); o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=r*x+f*y+Vector((0,0,z)); o.rotation_euler=(o.location-Vector((0,0,1.2))).to_track_quat('Z','Y').to_euler()
    s.render.resolution_x=int(w*S); s.render.resolution_y=int(h*S); s.render.filepath=name or f'/root/w/o_{v}.png'; bpy.ops.render.render(write_still=True)
def sheet(vs,out,bg=(118,118,118),H=1000):
    from PIL import Image
    L=[]
    for v in vs: i=Image.open(f'/root/w/o_{v}.png').convert('RGBA'); b=Image.new('RGBA',i.size,bg+(255,)); b.alpha_composite(i); b=b.convert('RGB'); L.append(b.resize((round(b.width*H/b.height),H),3))
    m=Image.new('RGB',(sum(i.width for i in L),H)); x=0
    for i in L: m.paste(i,(x,0)); x+=i.width
    m.save(out)
if __name__=='__main__':
    F=importlib.import_module(sys.argv[1]); t=time.time(); on=[a[5:].split(',') for a in sys.argv if a[:5]=='only=']; P=F.make(float(sys.argv[2]),on[0] if on else None); bad=[p.name for p in P if not np.isfinite(p.v).all()]; print('made',round(time.time()-t,1),len(P),'points',sum(len(p.v) for p in P),'bad',bad)
    setup(P,'clay' in sys.argv); vs=sys.argv[3].split(',')
    for v in vs: t=time.time(); shot(v,float(os.environ.get('S','5'))); print(v,round(time.time()-t,1),flush=True)
    sheet(vs,'/root/w/o.png')
