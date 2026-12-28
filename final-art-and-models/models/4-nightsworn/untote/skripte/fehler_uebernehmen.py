"""python fehler_uebernehmen.py <von.glb> <nach.glb>: fehlerMm der Stufen uebertragen.
Die leichten Stufen setzen Haut unter Teamstoff absichtlich bis 35 mm nach innen (unter_tuch). Man sieht das nicht, fehlermm.mjs zaehlt es aber mit,
und das Spiel zeichnet dann unnoetig oft die schwerste Stufe. Darum an einer Fassung ohne Versenken messen (OHNE_UNTER=1 import_figs.py ... --out /tmp/ohne) und hier uebernehmen."""
import sys,json,struct
def lies(f): b=open(f,'rb').read();n=struct.unpack_from('<I',b,12)[0];return b,n,json.loads(b[20:20+n])
_,_,a=lies(sys.argv[1]);b,n,j=lies(sys.argv[2]);w={k['name']:k['extras']['fehlerMm'] for k in a['nodes'] if 'fehlerMm' in k.get('extras',{})};u=0
for k in j['nodes']:
    if k.get('name') in w and 'mesh' in k: k['extras']={**k.get('extras',{}),'fehlerMm':w[k['name']],'dreiecke':j['accessors'][j['meshes'][k['mesh']]['primitives'][0]['indices']]['count']//3};u+=1
t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();t+=b' '*(-len(t)%4);o=bytearray(b[:20]+t+b[20+n:]);struct.pack_into('<I',o,12,len(t));struct.pack_into('<I',o,8,len(o));open(sys.argv[2],'wb').write(o);print(sys.argv[2].split('/')[-1],u,'Stufen',w)
