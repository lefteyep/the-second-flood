import pickle,numpy as np,os,struct,json
from base import *
O=pickle.load(open('/root/w/ox.pkl','rb')); D='/mnt/project-files/footmen/modelle/moschusochse/sattel'; os.makedirs(D,exist_ok=True)
def rows(o,v,f,off): o.write(''.join('v %.4f %.4f %.4f\n'%tuple(p) for p in v)+''.join('f %d %d %d\n'%tuple(q+1+off) for q in f))
import bpy; import look
for scale,name in ((1,'reitochse'),(4/3,'heldinochse')):
    with open(f'{D}/{name}.obj','w') as h:
        off=0; h.write('# metres, Z up, facing +X, left = +Y\n')
        for n in ('blanket','saddle','cantle'):
            p=[x for x in O['parts'] if x['n']==n][0]; look.clear(); m=look.ob(look.me_(n,p['v'],p['f'])); d=m.modifiers.new('d','DECIMATE'); d.ratio=min(1,4000/len(p['f'])); bpy.context.view_layer.objects.active=m; bpy.ops.object.modifier_apply(modifier='d'); me=m.data; v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); f=np.array([list(q.vertices) for q in me.polygons]); h.write('o '+n+'\n'); rows(h,v.reshape(-1,3)*scale,f,off); off+=len(v)//3
    json.dump(dict(sattel=(O['seat']*scale).round(3).tolist(),note='point under the pelvis, on top of the seat'),open(f'{D}/{name}.json','w')); print(name,O['seat']*scale)
s=[x for x in O['parts'] if x['n']=='saddle'][0]['v']; m=np.abs(s[:,0]+.08)<.03; print('seat width at the thighs',np.ptp(s[m,1])); b=[x for x in O['parts'] if x['n']=='blanket'][0]['v']; 
for z in (1.6,1.5,1.4,1.3,1.2): m=(np.abs(b[:,0]+.08)<.02)&(np.abs(b[:,2]-z)<.02); print(z,np.ptp(b[m,1]) if m.any() else None)
