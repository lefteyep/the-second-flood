"""Farbe direkt auf dem feinen Netz einbacken (gleiche UV wie das leichte Netz)"""
import sys,os,time,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo,scene,bpy,numpy as np; from geo import mesh
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; scene.BAKE=True; scene.kit(); low,high=pickle.load(open('/root/w/out/kit/kit.pkl','rb')); KT='/root/w/out/kit/'
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=5; sc.cycles.use_denoising=False
for g,mats,px in(('stein',['Werkstein'],4096),('fels',['Fels'],4096),('metall',['Eisen','Messing'],1024)):
    t=time.time(); im=bpy.data.images.new(g,px,px,alpha=False); im.colorspace_settings.name='sRGB'
    for k,mn in enumerate(mats):
        parts=[];U=[];x=0
        for n in high:
            if high[n][3]!=g or scene.RAW[n][1]!=mn: continue
            p,f,uv,_=high[n]; r=np.ptp(p,axis=0).max(); x+=r/2+2; q=p.copy(); q[:,0]+=x; x+=r/2+2; parts.append((q,f)); U.append(uv)
        m,c,sh=scene.COL[mn]; on=[q for q in m.t.nodes if q.type=='OUTPUT_MATERIAL'][0]; m.t.links.new(m.n('Emission',{0:c}).outputs[0],on.inputs[0]); tn=m.t.nodes.new('ShaderNodeTexImage'); tn.image=im; m.t.nodes.active=tn
        o=bpy.data.objects.new('h',mesh('h',*geo.join(parts),np.concatenate(U).reshape(-1,2),m.m)); sc.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type='EMIT',margin=6,use_clear=k==0); bpy.data.objects.remove(o)
    im.filepath_raw=KT+f'T_{g}_C.png'; im.file_format='PNG'; im.save(); print(g,round(time.time()-t,1),flush=True)
