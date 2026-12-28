import struct,json,sys
A=sys.argv[1];b=open(A+'.glb','rb').read();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);d=json.load(open(A+'.json'));L=[j['meshes'][k['mesh']] for k in j['nodes'] if 'mesh' in k]
d['tris']=[m['extras']['dreiecke'] for m in L];d['verts']=[j['accessors'][m['primitives'][0]['attributes']['POSITION']]['count'] for m in L];json.dump(d,open(A+'.json','w'),indent=1);print(d['tris'])
