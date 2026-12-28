"""python3 blaetter.py file.glb outfolder name [clip t] : evenly lit sheet (front, back, left, right) of the finished game figure for painting over, with mask and cameras.
White surroundings, no sun, no gloss, no metal, 1672 x 941, grey 128. The cameras (json) allow the painting to be projected back."""
import sys,os,json,numpy as np,bpy
from PIL import Image
import glbsicht as g
f,out,name=sys.argv[1:4]; clip=sys.argv[4] if len(sys.argv)>4 else 'idle'; t=float(sys.argv[5]) if len(sys.argv)>5 else .1; os.makedirs(out,exist_ok=True)
W,H,GAP=1672,941,14; Q=int(os.environ.get('Q','2')); G=g.G(f); s,c,l=g.scene(int(os.environ.get('SPP','24'))); bpy.data.objects.remove(l); w=s.world; w.node_tree.nodes.clear(); b=w.node_tree.nodes.new('ShaderNodeBackground'); o=w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],o.inputs[0]); b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.15
m=g.mat(G,[.17,.009,.009]); nt=m.node_tree; bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
for k,v in(('Roughness',1.),('Metallic',0.),('Specular IOR Level',0.)):
    for q in list(bs.inputs[k].links): nt.links.remove(q)
    bs.inputs[k].default_value=v
ob,P=g.put(G,m,0,clip,t); P=P[P[:,2]>-.3]; V=[('vorn',(1,0)),('hinten',(-1,0)),('links',(0,1)),('rechts',(0,-1))]; from mathutils import Vector,Matrix
D=[]
for lb,(x,y) in V: d=np.array([x,y,0.]); r=np.array([-y,x,0.]); u=np.array([0,0,1.]); a=P@r; D.append((lb,r,u,d,a.min(),a.max(),P[:,2].min(),P[:,2].max()))
S=min((W-GAP*5)/sum(q[5]-q[4] for q in D),(H-2*GAP)/(D[0][7]-D[0][6])); im=Image.new('RGB',(W*Q,H*Q),(128,)*3); ma=Image.new('L',(W*Q,H*Q),0); x=(W-S*sum(q[5]-q[4] for q in D)-GAP*3)/2; K=[]
for lb,r,u,d,a0,a1,b0,b1 in D:
    w_,h_=int(np.ceil((a1-a0)*S))+4,int(np.ceil((b1-b0)*S))+4; ca,cb=(a0+a1)/2,(b0+b1)/2; X=int(round(x-2)); Y=(H-h_)//2; s.render.resolution_x,s.render.resolution_y=w_*Q,h_*Q; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w_/S; c.data.clip_end=60; c.location=Vector(r*ca+u*cb+d*20); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler(); s.render.filepath=f'/tmp/bl{os.getpid()}.png'; bpy.ops.render.render(write_still=True)
    q=Image.open(s.render.filepath).convert('RGBA'); im.paste(q.convert('RGB'),(X*Q,Y*Q),q.getchannel('A')); ma.paste(q.getchannel('A').point(lambda v:255 if v>127 else 0),(X*Q,Y*Q)); K.append(dict(name=lb,rechts=r.tolist(),hoch=u.tolist(),blick=d.tolist(),px_je_m=S,mitte_px=[X+w_/2,Y+h_/2],mitte_m=[float(ca),float(cb)],kasten=[X,Y,X+w_,Y+h_])); x+=(a1-a0)*S+GAP
im.save(f'{out}/{name}-gross.png'); im.resize((W,H),Image.LANCZOS).save(f'{out}/{name}.png'); ma.resize((W,H),Image.BOX).point(lambda v:255 if v>127 else 0).save(f'{out}/{name}-maske.png'); json.dump(dict(datei=os.path.basename(f),bewegung=clip,zeit=t,achsen='x nach vorn, y nach links, z nach oben, Meter im Spiel',ansichten=K),open(f'{out}/{name}-kameras.json','w'),indent=1); print(name,'scale %.1f px/m'%S)
