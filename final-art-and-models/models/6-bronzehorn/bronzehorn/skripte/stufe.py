import sys,json,struct
f,k,o=sys.argv[1:]; b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); k=int(k); L=[x for x in j['nodes'] if x.get('name','').startswith('LOD')]
m={x['name']:x['mesh'] for x in L}; [x.update(mesh=m['LOD%d'%k]) for x in L]
J=json.dumps(j).encode(); J+=b' '*(-len(J)%4); r=b[20+n:]; open(o,'wb').write(struct.pack('<III',0x46546C67,2,20+len(J)+len(r))+struct.pack('<II',len(J),0x4E4F534A)+J+r)
