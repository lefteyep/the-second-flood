import sys,json,struct,numpy as np; from PIL import Image,ImageDraw
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def ac(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(B,{5126:'<f4',5125:'<u4'}[a['componentType']],a['count']*{'VEC3':3,'SCALAR':1}[a['type']],v['byteOffset'])
k=len(j['meshes']); im=Image.new('L',(600*k,560),255); d=ImageDraw.Draw(im)
for q in range(k):
    p=j['meshes'][q]['primitives'][0]; V=ac(p['attributes']['POSITION']).reshape(-1,3); F=ac(p['indices']).reshape(-1,3); a=.7; x=V[:,0]*np.cos(a)+V[:,2]*np.sin(a); z=-V[:,0]*np.sin(a)+V[:,2]*np.cos(a); y=V[:,1]*.8+z*-.6; T=np.c_[270+q*600+x*180,370-y*180][F]
    for t in T: d.polygon([tuple(r) for r in t],fill=0)
im.save('/root/w/sch.png'); a=np.asarray(im)<128; print([round((a[:,600*i:600*i+600]^a[:,:600]).sum()/a[:,:600].sum(),3) for i in range(k)])
