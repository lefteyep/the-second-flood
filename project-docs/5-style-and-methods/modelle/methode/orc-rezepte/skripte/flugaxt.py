"""flugaxt.py: the flying axe, cut from the axe thrower's real hand axe (painted_w8.pkl) -> fliegende-axt.json
pos = triangle corners in metres (handle along z, head +z, blade in x/z, balance at 0), col = r,g,b linear + metal per corner"""
import bpy,pickle,json,sys,numpy as np; from scipy.spatial import cKDTree
OUT=sys.argv[1]; P=pickle.load(open('/root/w/painted_w8.pkl','rb')); P=[p for p in P if str(p.bone)=='itemR' and p.name in('axtkopf','stiel','wrap')]
turn=lambda v:np.stack([-v[:,2],v[:,1],v[:,0]],1); TRI={'axtkopf':900,'stiel':300,'wrap':290}; RHO={'axtkopf':7.8,'stiel':.7,'wrap':.9}
bpy.ops.wm.read_factory_settings(use_empty=True); T=[]; C=[]; S=np.zeros(3); G=0.
for p in P:
    v=turn(p.v.astype(float)); t=v[p.f]; o=v.mean(0); vol=np.einsum('ij,ij->i',t[:,0]-o,np.cross(t[:,1]-o,t[:,2]-o))/6; G+=RHO[p.name]*vol.sum(); S+=RHO[p.name]*((t.sum(1)+o)/4*vol[:,None]).sum(0); print(p.name,'volume cm3',round(vol.sum()*1e6))
    me=bpy.data.meshes.new(p.name); me.from_pydata(v.tolist(),[],p.f.tolist()); ob=bpy.data.objects.new(p.name,me); bpy.context.collection.objects.link(ob)
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=TRI[p.name]/len(p.f); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    lv=np.array([x.co for x in e.vertices]); v0=lv.copy()
    if p.name=='stiel': w_=turn(next(x for x in P if x.name=='wrap').v); ax=np.median(v[:,:2],0); m=(lv[:,2]>w_[:,2].min()+.01)&(lv[:,2]<w_[:,2].max()-.01); lv[m,:2]=ax+(lv[m,:2]-ax)*.8      # stays under the leather
    lt=np.array([x.vertices for x in e.loop_triangles]); col=np.asarray(p.col,float)
    if p.name=='wrap': l=col.mean(1,keepdims=True); col=np.array([.055,.030,.018])*np.clip(l/np.median(l),.4,2)      # no team colour in the shader: dark leather
    met=np.full((len(col),1),1. if p.name=='axtkopf' else 0.)
    q=(lv[lt]*.8+lv[lt].mean(1,keepdims=True)*.2).reshape(-1,3); d,i=cKDTree(v).query(q,60,workers=4); w=np.exp(-(d/.006)**2)+1e-6; c=(col[i]*w[...,None]).sum(1)/w.sum(1)[:,None]; c=np.minimum(c,.30)      # bright edge, but never white
    T.append(lv[lt].reshape(-1,3)); C.append(np.c_[c,met[i[:,0]]]); print(p.name,len(lt),'mean colour',c.mean(0).round(3),'off by mm',round(cKDTree(v).query(v0)[0].max()*1000,1))
pos=np.concatenate(T)-S/G; col=np.concatenate(C); assert np.isfinite(pos).all() and np.isfinite(col).all() and len(pos)==len(col)
json.dump({'pos':[round(float(x),4) for x in pos.ravel()],'col':[round(float(x),3) for x in col.ravel()]},open(OUT,'w'),separators=(',',':')); print('triangles',len(pos)//3,'size',np.ptp(pos,0).round(3),'min',pos.min(0).round(3),'max',pos.max(0).round(3))
