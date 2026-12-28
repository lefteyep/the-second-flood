# python3 einbau_erde.py <arena-modul.js>   blanke Erde aus der Nähe scharf: setzt die Feinkachel erde_d und die Masken land_*_m in den Bodenstoff ein
import sys
p=sys.argv[1]; s=open(p).read()
if 'edMap' in s: raise SystemExit('schon eingebaut')
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit(f'{s.count(a)} Treffer statt 1: {a}')
    s=s.replace(a,b)
r("${o.lava ? 'uniform sampler2D lMap;' : ''}\\n${NOISE}`)","${o.lava ? 'uniform sampler2D lMap;' : ''} ${o.erde ? 'uniform sampler2D mMap,edMap; float eM; vec3 eD;' : ''}\\n${NOISE}`)")
r("    if (o.ton) f = f.replace(","""    if (o.erde) { s.uniforms.mMap = { value: o.erde[0] }; s.uniforms.edMap = { value: o.erde[1] }; // blanke Erde: nahtlose Feinkachel (3 m) mit Körnern, Steinchen, Rissen, Spuren; bleibt aus der Nähe scharf
      f = f.replace('#include <color_fragment>', '#include <color_fragment>\\n eD=texture2D(edMap,vW.xz*.3333).rgb; eM=texture2D(mMap,vMapUv).r; eM=smoothstep(.12,.55,eM+(eD.b-.5)*.45*step(.02,eM)); diffuseColor.rgb*=mix(1.,.12+1.76*eD.b,eM);')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\\n normal=normalize(normal+(viewMatrix*vec4(eD.r-.5,0.,eD.g-.5,0.)).xyz*1.15*eM);'); }
    if (o.ton) f = f.replace(""")
if "VORLAEUFIG[v] ? 'land_menschen_n'" in s: # ab quellstand-14: die drei neuen Völker haben noch keine Erdmaske
    r("VORLAEUFIG[v] ? 'land_menschen_n' : `land_${v}_n`]))","VORLAEUFIG[v] ? 'land_menschen_n' : `land_${v}_n`, ...(VORLAEUFIG[v] ? [] : [`land_${v}_m`])])), 'erde_d'")
else:
    r("flatMap(v => [`land_${v}_c`, `land_${v}_n`]))","flatMap(v => [`land_${v}_c`, `land_${v}_n`, `land_${v}_m`])), 'erde_d'")
r("/^bronze|^quader|^kante|^fels_d/","/^bronze|^quader|^kante|^fels_d|^erde_d/")
r("...(T[n + '_e'] ? { lava: T[n + '_e'] } : {}) });","...(T[n + '_e'] ? { lava: T[n + '_e'] } : {}), ...(T[n + '_m'] ? { erde: [T[n + '_m'], T.erde_d] } : {}) });")
open(p,'w').write(s); print('eingebaut')
