"""Dreieckszahlen der Stufen nach geist_netz.mjs in die .json schreiben"""
import sys,json,struct
A=sys.argv[1];b=open(A+'.glb','rb').read();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);d=json.load(open(A+'.json'));L=[j['meshes'][k['mesh']] for k in j['nodes'] if 'mesh' in k and k['name']!='GEIST'];d['tris']=[m['extras']['dreiecke'] for m in L];d.pop('geist',None);json.dump(d,open(A+'.json','w'),indent=1)
