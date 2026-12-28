"""python ortho.py <q> [clay] : figure in the pose of the sheet, orthographic front, side and back at the sheet's own scale and place -> ../ortho.jpg (sheet on top), ../ortho_sil.png (red: only sheet, green: only ours) and how much of the outline matches"""
import sys,os,time,math,bpy,numpy as np,rend,arm,ek; from ek import *; from PIL import Image; from scipy import ndimage as ND
SPP=int(os.environ.get('SPP','16')); S=float(os.environ.get('S','1.5')); KS=arm.KS
SHEET=os.environ.get('SHEET','/root/w/ab/blatt.png'); AX=[('f',0,258.3,(20,492)),('s',90,618.6,(520,740)),('b',180,1024.2,(765,1240))] if os.environ.get('FIG')=='wache' else [('f',0,258.,(20,492)),('s',90,617.9,(520,735)),('b',180,998.,(765,1240))] if os.environ.get('FIG')=='hal' else [('f',0,256.,(20,492)),('s',90,621.-3/.97,(520,735)),('b',180,1002.,(765,1240))] if os.environ.get('FIG')=='ritter' else [('f',0,255.,(20,492)),('s',90,621.-3/.97,(520,735)),('b',180,998.,(765,1232))]
def blatt(q):
    if os.environ.get('FIG')=='wache': import wache; return wache.voll(q,blatt=True)
    if os.environ.get('FIG')=='hal': import hal; return hal.voll(q,blatt=True)
    if os.environ.get('FIG')!='ritter': return arm.voll(q,blatt=True)
    import rit; P=rit.make(q); b=rit.cfg(); b.project(P); b.relief(P); arm.fertig(P); return P
def build(q):
    P=blatt(q); T=np.array([.037,.103,.30])   # muted slate blue of the sheet
    for p in P: t=p.team[:,None]; p.col=p.col*(1-t+t*T); p.team=p.team*0
    if 'clay' in sys.argv:
        for p in P: p.col=np.full_like(p.col,.30); p.metal=0*p.metal; p.rough=np.full(len(p.v),.75); p.mat='clay'
    return P
if __name__=='__main__':
    P=build(float(sys.argv[1])); bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); next(n for n in bpy.data.materials['fig'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.2; s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.30
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; s.render.film_transparent=True; s.render.engine='CYCLES'; s.cycles.samples=SPP; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    L=[]
    for x,y,z,e,sz in((-1.,1.2,2.4,95,1.8),(1.6,.6,1.6,28,2.)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); L.append((o,x,y,z))
    from mathutils import Vector,Matrix
    sh=np.asarray(Image.open(SHEET).convert('RGB').resize((1672,941),Image.LANCZOS)); bg=np.median(sh[:10].reshape(-1,3),0); W=int(1240*S); H=int(941*S); out=np.zeros((H,W,3),np.uint8)+bg.astype(np.uint8); mask=np.zeros((H,W),bool)
    for n,yaw,xc,(x0,x1) in AX:
        a=math.radians(yaw); d=Vector((math.cos(a),math.sin(a),0)); r=Vector((-math.sin(a),math.cos(a),0)); w_=x1-x0; cx=((x0+x1)/2-xc)*KS; cz=(908-470.5)*KS; T=r*cx+Vector((0,0,cz)); cam.location=T+d*6; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x=round(w_*S); s.render.resolution_y=H; cam.data.sensor_fit='HORIZONTAL'; cam.data.ortho_scale=w_*KS
        for o,x,y,z in L: o.location=r*x+d*(1.8*y+.8)+Vector((0,0,z)); o.rotation_euler=(o.location-Vector((0,0,1.1))).to_track_quat('Z','Y').to_euler()
        s.render.filepath=f'/root/w/or_{n}.png'; bpy.ops.render.render(write_still=True); i=np.asarray(Image.open(f'/root/w/or_{n}.png').convert('RGBA')).astype(float); al=i[...,3:]/255; X=int(x0*S); out[:,X:X+i.shape[1]]=(i[...,:3]*al+bg*(1-al)).astype(np.uint8); mask[:,X:X+i.shape[1]]=al[...,0]>.5
    top=Image.fromarray(sh).crop((0,0,1240,941)).resize((W,H),Image.LANCZOS); m=Image.new('RGB',(W,2*H)); m.paste(top,(0,0)); m.paste(Image.fromarray(out),(0,H)); m.save('/root/w/ortho.jpg',quality=91)
    t=np.asarray(top).astype(float); a=ND.binary_opening(ND.binary_fill_holes(ND.binary_closing(np.abs(t-bg).max(2)>14,iterations=2)),iterations=3); g=mask; a[int(905*S):]=0; g[int(905*S):]=0; Image.fromarray(np.dstack([(a&~g)*255+(a&g)*90,(g&~a)*255+(a&g)*90,(a&g)*90]).astype(np.uint8)).save('/root/w/ortho_sil.png')
    for n,yaw,xc,(x0,x1) in AX: q=slice(int(x0*S),int(x1*S)); A_,G=a[:,q],g[:,q]; print(n,'overlap %.3f missing %.3f too much %.3f'%((A_&G).sum()/(A_|G).sum(),(A_&~G).sum()/A_.sum(),(G&~A_).sum()/A_.sum()))
