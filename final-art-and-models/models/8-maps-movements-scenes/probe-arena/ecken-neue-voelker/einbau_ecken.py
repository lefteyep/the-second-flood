# python3 einbau_ecken.py <arena-modul.js>   Ecken von Tideshell, Bronzehorn und Dunefang: eigene Böden, Pflanzen, Kleinteile, Wahrzeichen
import sys,os
p=sys.argv[1]; s=open(p).read(); H=os.path.dirname(os.path.abspath(__file__))
if 'Ecken von Tideshell' in s: raise SystemExit('schon eingebaut')
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit(f'{s.count(a)} Treffer statt 1: {a[:90]}')
    s=s.replace(a,b)
r("const VORLAEUFIG = { see: 1, bronzehorn: 1, duene: 1 };","const VORLAEUFIG = {};")
r("see: [1.0, 1.10, 1.16, 1], bronzehorn: [1.02, .98, .90, 1], duene: [1.62, 1.22, .80, 1]","see: [1.42, 1.40, 1.30, 1], bronzehorn: [.60, .60, .62, 1], duene: [2.15, 1.36, .70, 1]")
r("const stoff = (grp, n, i) => ","const stoff = (grp, n, i) => /^(Laubbaum|Tanne)/.test(n) && /see|bronzehorn/.test(ecken[TEAM[i]]) || /^Tanne/.test(n) && ecken[TEAM[i]] === 'duene' ? null : ") # dort stehen Riesenkorallen und Basaltsäulen
r("(/^(menschen|orcs|elfen|untote)$/.test(v) ? [`land_${v}_m`] : [])","[`land_${v}_m`, ...(v === 'see' ? ['land_see_p'] : [])]")
r("...(n === 'arm' ? { nass: T.arm_p } : {})","...(T[n + '_p'] ? { nass: T[n + '_p'] } : {})")
r("const n = WAHRZEICHEN[ecken[t]]; if (!n) return; const g = baue(n);","const n = WAHRZEICHEN[ecken[t]], g = n ? baue(n) : new THREE.Group();")
r("STEIN = { orcs: [.40, .27, .20], untote: [.40, .42, .47], elfen: [.44, .43, .36] }","STEIN = { orcs: [.40, .27, .20], untote: [.40, .42, .47], elfen: [.44, .43, .36], see: [.66, .64, .58], bronzehorn: [.205, .215, .235], duene: [.66, .47, .28] }")
r("HOLZ = { orcs: [.13, .085, .06], untote: [.17, .16, .17], elfen: [.27, .20, .14] }","HOLZ = { orcs: [.13, .085, .06], untote: [.17, .16, .17], elfen: [.27, .20, .14], see: [.30, .265, .225], bronzehorn: [.22, .145, .09], duene: [.25, .175, .115] }")
# Gezeitenbecken: R im Maskenbild = Abstand zum Ufer (.5 = Wasserlinie, 3,2 m Spanne). Nasser Saum, Tiefe, Lichtnetz, Schaum in Bahnen (Art des Schaums nach wasser/bild.js Stand 6)
r("pf=smoothstep(.49,.60,pw); pw=smoothstep(.0,.46,pw); pN=vec3(0.,1.,0.);')","""pf=smoothstep(.49,.60,pw); pw=smoothstep(.0,.46,pw); pN=vec3(0.,1.,0.);' + (o.flach ? `
      pfo=0.; if(pw>.02){ float sd=(texture2D(pfMap,vMapUv).r-.5)*3.2; if(sd>-1.2){ vec2 q=vW.xz; float n1=vn(vec3(q*1.15,uT*.10)), n2=vn(vec3(q*3.7+n1*2.,uT*.22)); float at=.10*sin(uT*.55+n1*5.); sd+=(n1-.5)*.34+(n2-.5)*.12+at;
        float nass=smoothstep(-.62,-.05,sd+(n2-.5)*.2); pf=smoothstep(-.015,.045,sd); pw=max(pw*.4,nass); diffuseColor.rgb*=mix(1.,.50,nass*(1.-pf));
        float tf=smoothstep(.05,1.45,sd); vec2 k1=q*1.9+vec2(uT*.13,uT*.09)+n1*.9, k2=q*2.6-vec2(uT*.10,-uT*.12)+n1*.7; float ca=pow(1.-abs(vn(vec3(k1,uT*.21))-.5)*2.,7.)*pow(1.-abs(vn(vec3(k2,uT*.17+5.))-.5)*2.,3.);
        diffuseColor.rgb=mix(diffuseColor.rgb,mix(diffuseColor.rgb*vec3(.62,.86,.84)*(1.+2.4*ca*(1.-tf*.6)),vec3(.010,.034,.038)+diffuseColor.rgb*vec3(.10,.20,.20),tf*.86),pf);
        vec2 fq=q*vec2(1.,1.)+vec2(vn(vec3(q*.8,uT*.05)),vn(vec3(q.yx*.8+4.,uT*.05)))*1.8; float f1=vn(vec3(fq*4.3,uT*.10)), f2=vn(vec3(fq*10.7+3.,uT*.16)), netz=1.-abs(vn(vec3(fq*2.4+9.,uT*.06))-.5)*2.;
        float saum=smoothstep(-.02,.03,sd)*smoothstep(.40+.4*n2,.02,sd), linie=smoothstep(.10,.03,abs(sd-.05))*smoothstep(.34,.52,f1+.15), bahn=smoothstep(.80,.97,netz)*smoothstep(.50,.72,vn(vec3(q*.42+2.,uT*.03)));
        pfo=clamp(max(linie*.55,max(saum*.75,bahn*.30)*smoothstep(.50,.72,f1*.55+f2*.45+saum*.10)),0.,1.)*pf; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.50,.52,.47)*(.75+.35*f2),pfo); } else { pf=0.; } }` : ''))""")
r("float pf, pw; vec3 pN;'","float pf, pw, pfo=0.; vec3 pN;'")
r("(vn(vec3(vW.xz*2.6,uT*.55))-.5)*.075,1.,(vn(vec3(vW.zx*2.6+7.,uT*.55))-.5)*.075))","(vn(vec3(vW.xz*2.6,uT*.55))-.5)*WE,1.,(vn(vec3(vW.zx*2.6+7.,uT*.55))-.5)*WE)' + (o.flach ? '+vec3(vn(vec3(vW.xz*7.3,uT*1.1))-.5,0.,vn(vec3(vW.zx*7.3+3.,uT*1.1))-.5)*.10' : '') + ')")
s=s.replace("*WE,1.,","*' + (o.flach ? '.16' : '.075') + ',1.,").replace("-.5)*WE)' +","-.5)*' + (o.flach ? '.16' : '.075') + ')' +")
r("pw),.07,pf); metalnessFactor","pw),.07+.8*pfo,pf); metalnessFactor")
r("float w_=fb(vec3(h_,uT*.015)); gl_FragColor.rgb+=mix(mix(vec3(.05,.09,.16),vec3(.30,.44,.66),smoothstep(.30,.50,w_)),vec3(1.45,1.25,1.02),smoothstep(.55,.72,w_))*min(1.,F_*3.2)*pf; }","float w_=fb(vec3(h_' + (o.flach ? '*.45' : '') + ',uT*.015)); gl_FragColor.rgb+=' + (o.flach ? 'mix(mix(vec3(.035,.075,.10),vec3(.17,.28,.36),smoothstep(.22,.62,w_)),vec3(.62,.58,.50),smoothstep(.52,.86,w_))' : 'mix(mix(vec3(.05,.09,.16),vec3(.30,.44,.66),smoothstep(.30,.50,w_)),vec3(1.45,1.25,1.02),smoothstep(.55,.72,w_))') + '*min(1.,F_*3.2)*pf*(1.-pfo); }")
r("{ nass: T[n + '_p'] } : {})","{ nass: T[n + '_p'], flach: a === 'land' } : {})") # Gezeitenbecken: weichere, dunklere Spiegelung als die Pfützen
r("klotz = (a, b, c, f = .12) =>","klotz = (a, b, c, f = .12, glatt = 1) =>"); r("ka = Math.min(a, b, c) * .17","ka = Math.min(a, b, c) * .17 * glatt")
a="    for (const [x, y, R] of HIN) if (r() < .55) schutt(x, y, 6, R + 1.6);"
r(a,open(H+'/ecken_neu.js.txt').read()+a)
b="lands[TEAM.indexOf(t)].add(m); }); }\n// Klippe hinter dem Rand"
r(b,"""lands[TEAM.indexOf(t)].add(m);
    if (LICHT.length) { const h = new THREE.BufferGeometry(); for (const k of ['position', 'color']) { const n = LICHT.reduce((q, w) => q + w.attributes[k].array.length, 0), w = new Float32Array(n); let o = 0; for (const q of LICHT) { w.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } h.setAttribute(k, new THREE.BufferAttribute(w, 3)); } const l = new THREE.Mesh(h, MAT.eckenlicht ||= noT({ vertexColors: true })); l.name = 'Eckenlicht'; lands[TEAM.indexOf(t)].add(l); } }); }
// Klippe hinter dem Rand""")
# Poren und Algen der Korallen, Flechten und Querrisse im Basalt: rechnet das Material, erkennbar an der verschobenen Kachel (+64, +256)
r("MAT.beiwerk = patch(std({ vertexColors: true, map: T.kante_c, normalMap: T.kante_n, roughness: .9 }));","MAT.beiwerk = patch(std({ vertexColors: true, map: T.kante_c, normalMap: T.kante_n, roughness: .9 }), { natur: 1 });")
r("    if (o.nass) { s.uniforms.pfMap","""    if (o.natur) f = f.replace('#include <color_fragment>', `#include <color_fragment>
      if(vMapUv.y>200.){ float n_=fb(vW*1.9), m_=vn(vW*9.), o_=smoothstep(.1,.9,normalize(cross(dFdx(vW),dFdy(vW))).y); float fl=smoothstep(.56,.68,n_+m_*.10+o_*.08-.06); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.150,.155,.128),vec3(.200,.165,.060),smoothstep(.45,.62,vn(vW*2.7+5.)))*(.65+.6*m_),fl*.62); float r_=abs(fract(vW.y*.95+vn(vW*vec3(1.6,.0,1.6))*2.6)-.5); diffuseColor.rgb*=1.-.55*smoothstep(.030,.008,r_)*(1.-o_); }
      else if(vMapUv.y>50.){ vec2 q_=vMapUv*vec2(26.,17.), z_=floor(q_); float d_=9.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++){ vec2 c_=z_+vec2(i,j), e_=c_+.5+.36*(fract(sin(vec2(dot(mod(c_,97.),vec2(12.9,78.2)),dot(mod(c_,97.),vec2(39.3,11.1))))*437.5)-.5)*2.; d_=min(d_,distance(q_,e_)); } float n_=fb(vW*1.6); diffuseColor.rgb*=mix(.34,1.,smoothstep(.13,.27,d_))*(1.+.35*smoothstep(.40,.30,abs(d_-.36)*4.))*(.72+.5*vn(vW*5.)); float al=smoothstep(.55,.72,n_+.16*smoothstep(4.2,2.6,vW.y)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.060,.072,.030)*(.6+.9*vn(vW*13.)),al*.60); }`);
    if (o.nass) { s.uniforms.pfMap""")
open(p,'w').write(s); print('eingebaut')
