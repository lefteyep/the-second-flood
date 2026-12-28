# python3 einbau_pfuetzen.py <arena-modul.js>   Pfützen auf Scheibe und Brücken: dunkler, glatter, nasser Boden, der Himmel und Feuer spiegelt (Masken disc_p, arm_p)
import sys
p=sys.argv[1]; s=open(p).read()
if 'pfMap' in s: raise SystemExit('schon eingebaut')
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit(f'{s.count(a)} Treffer statt 1: {a}')
    s=s.replace(a,b)
r("${o.lava ? 'uniform sampler2D lMap;' : ''}","${o.lava ? 'uniform sampler2D lMap;' : ''} ${o.nass ? 'uniform sampler2D pfMap; float pf, pw; vec3 pN;' : ''}")
r("        ${FOG}`);\n","""        ${o.nass ? 'if(pf>.01){ vec3 V_=normalize(cameraPosition-vW), R_=reflect(-V_,pN); float F_=.05+.95*pow(1.-max(dot(V_,pN),0.),5.); vec2 h_=(vW.xz+R_.xz/max(R_.y,.3)*5.)*.42; h_+=.6*vec2(vn(vec3(h_*1.3,uT*.02)),vn(vec3(h_.yx*1.3+9.,uT*.02))); float w_=fb(vec3(h_,uT*.015)); gl_FragColor.rgb+=mix(mix(vec3(.05,.09,.16),vec3(.30,.44,.66),smoothstep(.30,.50,w_)),vec3(1.45,1.25,1.02),smoothstep(.55,.72,w_))*min(1.,F_*3.2)*pf; }' : ''}
        ${FOG}`);
    if (o.nass) { s.uniforms.pfMap = { value: o.nass }; // Wasser: Wolken am gespiegelten Himmel wandern mit der Kamera, Sonne und Feuer glänzen über die normale Lichtrechnung auf der glatten Fläche
      f = f.replace('#include <color_fragment>', '#include <color_fragment>\\\\n pw=texture2D(pfMap,vMapUv).g; pf=smoothstep(.49,.60,pw); pw=smoothstep(.0,.46,pw); pN=vec3(0.,1.,0.);')
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\\\\n#define NASS_\\\\n')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\\\\n if(pf>.01){ pN=normalize(vec3((vn(vec3(vW.xz*2.6,uT*.55))-.5)*.075,1.,(vn(vec3(vW.zx*2.6+7.,uT*.55))-.5)*.075)); normal=normalize(mix(normal,normalize((viewMatrix*vec4(pN,0.)).xyz),pf)); }')
        .replace('#include <lights_physical_fragment>', 'roughnessFactor=mix(mix(roughnessFactor,.42,pw),.07,pf); metalnessFactor*=1.-pf;\\\\n#include <lights_physical_fragment>'); }
""".replace('\\\\n','\\n').replace(".replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\\n#define NASS_\\n')\n        ",""))
r("'arm_c', 'arm_n', ...new","'arm_c', 'arm_n', 'disc_p', 'arm_p', ...new")
r("n === 'disc' ? { glow: T.gl_disc, emi: T.disc_e } : { glow: T['gl_' + a],","n === 'disc' ? { glow: T.gl_disc, emi: T.disc_e, nass: T.disc_p } : { glow: T['gl_' + a], ...(n === 'arm' ? { nass: T.arm_p } : {}),")
open(p,'w').write(s); print('eingebaut')
