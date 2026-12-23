// Arena als Baustein für das Spiel und die Probeseite: Aufbau, Licht, Dunst, Feuer, Schatten und Nachbearbeitung.
//
//   const arena = await ladeArena({ R: renderer, scene });          // R = THREE.WebGLRenderer
//   arena.groesse(canvas.width, canvas.height, kamera.fov);          // nach jeder Größenänderung, in echten Bildpunkten
//   arena.winkel(bogenmass);  arena.warnung(0..1);                    // Brücke drehen, Warnleuchten
//   arena.mulde(0..3, true, farbe, teamfarbe);                       // Mulde füllt sich mit Licht
//   const g = arena.baue('menschen_halle1');                         // Bauwerk als Gruppe, vorn = +z
//   arena.bild(dt, kamera, { x, z, d });                             // zeichnet die ganze Szene samt Figuren auf den Bildschirm
//
// x, z = Punkt am Boden, auf den die Kamera schaut, d = Abstand. Was auf der Scheibe mitdrehen soll, kommt in arena.dreh.
// Völker: 'menschen', 'orcs'. ecken = Volk je Team in der Reihenfolge Blau, Rot, Grün, Gelb.
// arena.schatten() rufen, wenn sich Figuren bewegt haben (reicht jedes zweite Bild). arena.nebel(material) gibt eigenen Stoffen den Dunst der Schlucht.
import * as THREE from 'three';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const ladeBinaer = async (n, basis = 'a/') => Uint8Array.from(atob((await (await fetch(`${basis}${n}.json`)).json())[0]), c => c.charCodeAt(0)).buffer;
export async function ladeArena({ R, scene, lite: LITE = false, ecken = ['menschen', 'menschen', 'menschen', 'menschen'], basis = 'a/', fortschritt = () => {} }) {
R.toneMapping = THREE.NoToneMapping; R.outputColorSpace = THREE.LinearSRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false;
const U = { t: { value: 0 }, warn: { value: 0 }, fx: { value: 1 }, px: { value: 1 }, an: { value: new THREE.Vector4(1, 1, 1, 1) } }, AN = { feuer: 1, funken: 1, sonne: 1 };
const col = h => new THREE.Color(h);
const TEAM = [0, 3, 2, 1]; // Viertel i gehört Team TEAM[i]: Blau NW, Rot NO, Grün SO, Gelb SW

// ---------- Nebel nach Höhe, gleiche Formel wie im Blender-Bild ----------
const NOISE = `
float h3(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fb(vec3 p){ return vn(p)*.5+vn(p*2.03+7.)*.28+vn(p*4.1+3.)*.15+vn(p*8.2)*.07; }`;
const FOGC = c => `vec3(${col(c).toArray().map(v => v.toFixed(4)).join()})`;
const FOG = `if(vW.y<1.5){ float w=fb(vW*.11+vec3(uT*.03,0.,uT*.02)); float f=smoothstep(-6.,-25.,vW.y+(w-.5)*8.); vec3 fc=mix(${FOGC('#546673')},${FOGC('#2b4a5a')},smoothstep(-10.,-26.,vW.y)); fc=mix(fc,${FOGC('#8ea3ad')},smoothstep(.5,.8,w)*.55); fc=mix(fc,${FOGC('#8b9ba0')}*(.75+.5*w),smoothstep(66.,96.,max(abs(vW.x),abs(vW.z)))*.85); f=max(f,smoothstep(80.,125.,max(abs(vW.x),abs(vW.z)))*.9); gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,f); }`;
const WEH = 'float bw=(1.-uv.y); vec4 bq=modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.); float bp=bq.x*1.3+bq.z*.9; transformed.y+=bw*bw*(.10+.09*sin(uT*1.9+bp-bw*3.5)+.035*sin(uT*4.3+bp*2.+uv.x*4.-bw*6.));'; 
function patch(m, o = {}) {
  m.onBeforeCompile = s => {
    s.uniforms.uT = U.t; s.uniforms.uWarn = U.warn; if (o.glow) s.uniforms.glowMap = { value: o.glow }; if (o.emi) s.uniforms.eMap = { value: o.emi };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uT;')
      .replace('#include <project_vertex>', `${o.wind ? 'vec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nfloat ph=wq.x*.35+wq.z*.4; transformed.xz+=vec2(sin(uT*1.3+ph),cos(uT*1.1+ph*1.3))*.022*min(position.y,4.);' : ''}
${o.fahne ? WEH : ''}\n#include <project_vertex>
        { vec4 q=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvW=(modelMatrix*q).xyz; }`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uT,uWarn; ${o.glow ? 'uniform sampler2D glowMap;' : ''} ${o.emi ? 'uniform sampler2D eMap;' : ''}\n${NOISE}`)
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>\n
        ${o.glow ? 'vec3 gw=texture2D(glowMap,vMapUv).rgb; gl_FragColor.rgb+=diffuseColor.rgb*gw*gw*1.5*(.93+.07*sin(uT*9.+vW.x));' : ''}
        ${o.emi ? 'vec3 e_=texture2D(eMap,vMapUv).rgb; gl_FragColor.rgb+=vec3(1.,.70,.32)*e_.r*uWarn*1.15;' : ''}
        ${FOG}`);
    if (o.emi) f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(mix(roughnessFactor,.62,texture2D(eMap,vMapUv).b),.46,texture2D(eMap,vMapUv).r);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n diffuseColor.rgb*=1.-.28*texture2D(eMap,vMapUv).r; metalnessFactor=.45*texture2D(eMap,vMapUv).r;');
    if (o.ton) f = f.replace('#include <color_fragment>', '#include <color_fragment>\n { float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=mix(vec3(lu),diffuseColor.rgb,.25)*vec3(1.75,1.08,.66); }');
    if (o.glut) f = f.replace('#include <color_fragment>', '#include <color_fragment>\n { float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=vec3(lu)*vec3(1.,.95,.92); }').replace('#include <opaque_fragment>', '#include <opaque_fragment>\n { float g=abs(fb(vW*1.3)-.5), h=smoothstep(.45,.62,fb(vW*.55+9.)); gl_FragColor.rgb+=vec3(3.6,.85,.12)*smoothstep(.028,.0,g)*h*(.75+.25*sin(uT*1.6+vW.x*2.)); }');
    if (o.kohle) f = f.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n { float k=fb(vW*4.2+vec3(0.,uT*.12,0.)), g=smoothstep(.36,.66,k); gl_FragColor.rgb+=mix(vec3(.30,.030,.004),vec3(2.7,.80,.13),g*g)*(.88+.12*sin(uT*2.1+vW.x*1.7+vW.z)); }');
    if (o.leaf) f = f.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;').replace('#include <color_fragment>', '#include <color_fragment>\n float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=mix(vec3(lu),diffuseColor.rgb,.78)*vec3(1.12,1.14,1.08);' + (o.reif ? `diffuseColor.rgb=mix(diffuseColor.rgb,(vec3(.045,.055,.048)+lu*vec3(1.35,1.46,1.36)),${o.reif.toFixed(2)});` : ''));
    if (o.korn) f = f.replace('#include <common>', '#include <common>\nvarying float vK;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize((viewMatrix*vec4(.0,1.,.25,0.)).xyz); vec3 nonPerturbedNormal=normal;').replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb*=mix(mix(vec3(.05,.07,.035),vec3(.17,.23,.10),vK*1.35),vec3(.27,.33,.22),smoothstep(.70,.76,vK));'), s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vK=uv.y;');
    s.fragmentShader = f;
  }; m.customProgramCacheKey = () => JSON.stringify(Object.keys(o)) + (o.reif || ''); return m;
}

// ---------- Laden mit echtem Fortschritt ----------
const TEX = ['disc_c', 'disc_n', 'disc_e', 'arm_c', 'arm_n', ...new Set(ecken.flatMap(v => [`land_${v}_c`, `land_${v}_n`])), 'stein_c', 'stein_n', 'fels_c', 'fels_n', 'metall_c', 'metall_n', 'bronze_c', 'bronze_n', 'laub', 'flamme', 'balken_c', 'balken_n', ...(ecken.includes('menschen') ? ['feder_c', 'feder_n'] : []), ...(ecken.includes('orcs') ? ['platte_c', 'platte_n', 'loch_c', 'loch_n', 'loch_e', 'strebe_c', 'strebe_n'] : []), 'banner', 'ao_disc', 'ao_arm', 'ao_land', 'gl_disc', 'gl_arm', 'gl_land'], T = {};
let done = 0; const tick = () => fortschritt(++done / (TEX.length + 2));
const SRGB = /_c$|laub|banner|loch_e/, tl = new THREE.TextureLoader();
const loadT = n => tl.loadAsync(`${basis}${n}.webp`).then(t => { t.colorSpace = SRGB.test(n) ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; T[n] = t; tick(); });
// Binärdaten liegen als Base64 in JSON, weil die Seite .bin und .glb nicht zuverlässig ausliefert
const [J, BUF] = await Promise.all([fetch(basis + 'daten.json').then(r => r.json()).then(r => (tick(), r)), ladeBinaer('netze', basis).then(r => (tick(), r)), ...TEX.map(loadT)]);

// ---------- Licht ----------
const MULDEN = [0, 1, 2, 3].map(() => ({ k: 0, soll: 0, farbe: new THREE.Color('#fff0cc'), team: new THREE.Color('#ffffff') }));
const NG = 16 * Math.PI / 180, NADEL = new THREE.Vector3(Math.sin(NG) * Math.SQRT1_2, Math.cos(NG), Math.sin(NG) * Math.SQRT1_2); // Richtung der Nadel auf der Scheibe
const SUN = new THREE.Vector3(-.66, .62, -.42).normalize(); // links hinten, 38 Grad hoch, wie in der Lichtprobe
const SUN0 = SUN.clone();
const sun = new THREE.DirectionalLight(new THREE.Color(1, .80, .57), 5.8); sun.castShadow = true; const SM = LITE ? 2048 : 4096; sun.shadow.mapSize.set(SM, SM); sun.shadow.radius = 2.2; sun.shadow.bias = -.0004; sun.shadow.normalBias = .035;
const sky = new THREE.HemisphereLight(new THREE.Color(.40, .54, .80), new THREE.Color(.20, .17, .13), 2.2), spring = new THREE.PointLight(new THREE.Color('#fff0cc'), 5, 9, 2); spring.position.set(0, 1.5, 0); scene.add(sun, sun.target, sky, spring);
{ const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: 1, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 d;void main(){vec3 n=normalize(d);vec3 c=mix(vec3(.13,.13,.13),vec3(.42,.52,.68),smoothstep(-.1,.7,n.y));c+=vec3(3.4,2.7,1.9)*pow(max(dot(n,vec3(${SUN.toArray().map(v => v.toFixed(3)).join()})),0.),18.);gl_FragColor=vec4(c,1.);}` })));
  const g = new THREE.PMREMGenerator(R); T.env = g.fromScene(s, .04).texture; }

// ---------- Werkstoffe ----------
const std = o => new THREE.MeshStandardMaterial({ roughness: .88, metalness: 0, ...o }), noT = o => patch(new THREE.MeshBasicMaterial(o));
const flame = (a, b) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, uniforms: { m: { value: T.flamme }, uT: U.t, a: { value: col(a) }, b: { value: col(b) } },
  vertexShader: 'varying vec2 v; varying float s; void main(){ v=uv; vec4 o=modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.); s=o.x*3.7+o.z*2.3; vec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),1.); vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); vec3 w=o.xyz+r*position.x*sc.x+vec3(0.,.86,-.5)*position.y*sc.y; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }',
  fragmentShader: `varying vec2 v; varying float s; uniform sampler2D m; uniform float uT; uniform vec3 a,b; void main(){ vec2 q=v; float y=v.y; q.x+=(sin(y*7.-uT*7.+s)*.05+sin(y*13.-uT*11.+s*2.)*.025)*y; q.y=y*(1.05+.12*sin(uT*8.+s)); float t=texture2D(m,clamp(q,.004,.996)).r; float k=t*(1.-smoothstep(.15,1.,y)); gl_FragColor=vec4(mix(a,b,smoothstep(.25,.95,k))*(k*3.4+1.),smoothstep(0.,.75,t)*(1.-smoothstep(.45,1.,y))); }` });
const MAT = {
  stein: patch(std({ map: T.stein_c, normalMap: T.stein_n })), fels: patch(std({ map: T.fels_c, normalMap: T.fels_n, roughness: .92 })),
  metall: patch(std({ color: '#aeb2b8', map: T.metall_c, normalMap: T.metall_n, roughness: .6, metalness: .7, envMap: T.env, envMapIntensity: .6 })), holz: patch(std({ color: '#4a3b2e' })), banner: patch(std({ map: T.banner, side: 2 }), { fahne: 1 }),
  laub: patch(std({ map: T.laub, vertexColors: true, side: 2, alphaTest: .42, roughness: 1 }), { leaf: 1, wind: 1 }), licht: noT({ color: new THREE.Color(4.2, 2.1, .6) }), feuerwarm: flame('#ff5a10', '#ffd46a'), feuerblau: flame('#ff8a2a', '#fff0cc'),
  bronze: patch(std({ color: '#ffffff', map: T.bronze_c, normalMap: T.bronze_n, roughness: .42, metalness: .85, envMap: T.env, envMapIntensity: 1.15 })),
  // Mulden am Rand: leer = dunkler Stein, erfüllt = Licht in der Farbe der Stunde mit schmalem Ring in der Teamfarbe
  mulde: new THREE.ShaderMaterial({ uniforms: { uT: U.t, licht: { value: MULDEN.map(() => new THREE.Vector4()) }, team: { value: MULDEN.map(() => new THREE.Color()) } }, vertexShader: 'varying vec3 p; flat varying int id; void main(){ p=position; id=gl_InstanceID; gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 p; flat varying int id; uniform float uT; uniform vec4 licht[4]; uniform vec3 team[4]; ${NOISE} void main(){ float r=length(p.xz), n=fb(vec3(p.xz*3.,float(id)*7.)); vec3 k=mix(vec3(.055,.048,.040),vec3(.10,.09,.078),n)*(1.-.55*smoothstep(.55,1.,r)); vec4 l=licht[id]; float w=fb(vec3(p.xz*1.6,uT*.25+float(id)*5.)); vec3 f=l.rgb*(1.3+1.5*w)*(1.15-.5*r); f=mix(f,team[id]*2.2,smoothstep(.80,.84,r)*smoothstep(.97,.93,r)); gl_FragColor=vec4(mix(k,f,l.a),1.); }` }),
  // Fast farbloses Wasser: Grund, Himmelsspiegelung, Spiegelbild und Schatten der Nadel werden gerechnet, nicht noch einmal gezeichnet
  wasser: new THREE.ShaderMaterial({ uniforms: { uT: U.t, sunD: { value: SUN }, achse: { value: NADEL } }, vertexShader: 'varying vec3 p,c; flat varying vec3 s; uniform vec3 sunD; void main(){ p=position; mat3 z=transpose(mat3(modelMatrix)); c=z*(cameraPosition-modelMatrix[3].xyz); s=z*sunD; gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 p,c; flat varying vec3 s; uniform float uT; uniform vec3 achse; ${NOISE}
    float welle(vec2 x){ return vn(vec3(x*.9+uT*.10,uT*.30))*.62+vn(vec3(x*2.3-uT*.13,uT*.45))*.28+vn(vec3(x*5.6,uT*.7))*.10; }
    float nadel(vec3 o,vec3 d,float w){ vec3 q=vec3(o.x,o.y-.18,o.z); float b=dot(d,achse), e=1.-b*b, a0=dot(q,d), a1=dot(q,achse), t=(b*a1-a0)/max(e,.001), h=clamp((a1-b*a0)/max(e,.001),0.,5.6); t=max(dot(achse*h-q,d),0.); float L=length(q+d*t-achse*h), r=mix(.36,.02,h/5.6); return smoothstep(r+w,r-w*.5,L)*step(.05,t+r); }
    void main(){ float r=length(p.xz); vec3 o=vec3(p.x,.27,p.z); vec2 e=vec2(.10,0.); vec2 g=vec2(welle(p.xz+e)-welle(p.xz-e),welle(p.xz+e.yx)-welle(p.xz-e.yx)); vec3 nn=normalize(vec3(-g.x*.55,1.,-g.y*.55)), v=normalize(c-o), rr=reflect(-v,nn);
    vec2 b=p.xz+g*.5; float gr=fb(vec3(b*1.6,1.)); vec3 k=mix(vec3(.050,.070,.060),vec3(.125,.145,.115),gr); k*=mix(.72,1.25,smoothstep(1.2,2.7,r)); k*=1.-.6*smoothstep(2.62,2.85,r); k*=1.-.45*nadel(o,s,.05);
    float ca=abs(fb(vec3(b*1.1,uT*.10))-.5); k+=vec3(1.,.93,.76)*smoothstep(.05,.0,ca)*.035;
    vec3 him=mix(vec3(.66,.60,.50),vec3(.34,.43,.50),smoothstep(.45,.95,rr.y)); him*=mix(.62,1.18,smoothstep(.38,.68,fb(vec3(rr.xz/max(rr.y,.3)*1.7,uT*.02)))); float fr=.05+.95*pow(1.-max(dot(nn,v),0.),5.); float sp=clamp(fr*2.6+.16+g.y*.5,0.,.75), ns=nadel(o,rr,.05); k=mix(k,mix(him,vec3(.035,.026,.018),ns),mix(sp,max(sp,.62),ns));
    k+=vec3(1.,.86,.62)*pow(max(dot(rr,s),0.),220.)*2.2*(1.-ns); gl_FragColor=vec4(k,1.); }` }),
};
for (const n of ['disc', 'arm', ...new Set(ecken.map(v => 'land_' + v))]) { const a = n.startsWith('land') ? 'land' : n; MAT['boden_' + n] = patch(std({ map: T[n + '_c'], normalMap: T[n + '_n'], aoMap: T['ao_' + a], aoMapIntensity: 1, roughness: .9 }), n === 'disc' ? { glow: T.gl_disc, emi: T.disc_e } : { glow: T['gl_' + a] }); }
MAT.boden_disc.envMap = T.env; MAT.boden_disc.envMapIntensity = .25;
MAT.laub.alphaToCoverage = true;
// Pflanzen im Ton der Stunde: am Morgen liegt Reif auf Gras und Büschen, auf Bäumen weniger
const REIF = { menschen: [.50, .35] };
for (const v of new Set(ecken)) if (REIF[v]) ['gras', 'baum'].forEach((n, i) => { const m = MAT[`laub_${v}_${n}`] = patch(std({ map: T.laub, vertexColors: true, side: 2, alphaTest: .42, roughness: 1 }), { leaf: 1, wind: 1, reif: REIF[v][i] }); m.alphaToCoverage = true; });
if (ecken.includes('orcs')) MAT.fels_orcs = patch(std({ map: T.fels_c, normalMap: T.fels_n, roughness: .95 }), { ton: 1 });
const stoff = (grp, n, i) => ecken[TEAM[i]] === 'orcs' && grp === 'laub' ? null : ecken[TEAM[i]] === 'orcs' && grp === 'fels' ? MAT.fels_orcs : (grp === 'laub' && MAT[`laub_${ecken[TEAM[i]]}_${/Gras|Busch/.test(n) ? 'gras' : 'baum'}`]) || MAT[grp];

// ---------- Aufstellen ----------
const V = (C, [o, n]) => new C(BUF, o, n), GEO = {};
for (const [k, q] of Object.entries(J.teile)) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(V(Float32Array, q.p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(V(Int8Array, q.n), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(V(Float32Array, q.uv), 2)); g.setIndex(new THREE.BufferAttribute(V(Uint32Array, q.i), 1)); if (q.c) { const c = Float32Array.from(V(Uint8Array, q.c), v => (v / 255 * 1.4)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); } GEO[k] = g; }
const root = new THREE.Group(), dreh = new THREE.Group(), fest = new THREE.Group(), lands = [0, 1, 2, 3].map(() => new THREE.Group()); root.rotation.y = Math.PI / 2; root.add(dreh, fest); scene.add(root); lands.forEach((g, i) => { g.rotation.y = i * Math.PI / 2; root.add(g); });
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, gears = [], M4 = new THREE.Matrix4();
for (const [k, v] of Object.entries(J.orte)) {
  const [g, n] = k.split('|'), ganz = V(Float32Array, v), grp = J.teile[n].g;
  // Viele Teile werden nach Ort in Felder geteilt, damit die Grafikkarte nur zeichnet, was im Bild liegt
  const felder = new Map(), schwer = ganz.length / 12 * GEO[n].index.count / 3 > 9000 && !n.startsWith('Zahnrad'), FG = 20;
  for (let i = 0; i < ganz.length; i += 12) { const q = schwer ? Math.floor(ganz[i + 3] / FG + .5) + ',' + Math.floor(ganz[i + 11] / FG + .5) : ''; if (!felder.has(q)) felder.set(q, []); felder.get(q).push(i); }
  for (const liste of felder.values()) {
  const c = liste.length, a = new Float32Array(c * 12); liste.forEach((q, i) => a.set(ganz.subarray(q, q + 12), i * 12)); const mk = () => {
    const m = new THREE.InstancedMesh(GEO[n], MAT[grp], c), F = /stein|fels|laub/.test(grp);
    for (let i = 0; i < c; i++) { const o = i * 12; M4.set(a[o], a[o + 1], a[o + 2], a[o + 3], a[o + 4], a[o + 5], a[o + 6], a[o + 7], a[o + 8], a[o + 9], a[o + 10], a[o + 11], 0, 0, 0, 1); m.setMatrixAt(i, M4); if (F) { const X = a[o + 3], Y = a[o + 11], big = Math.sin(X * .31 + Math.sin(Y * .23) * 2) * Math.sin(Y * .27 + Math.sin(X * .19) * 2), G_ = n.startsWith('Gras'), l = grp === 'laub' ? .80 + rnd() * .3 + (G_ ? big * .24 - .06 : 0) : .76 + rnd() * .4, w = (rnd() - .5) * (grp === 'laub' ? .14 : .07) + (G_ ? big * .07 : 0); m.setColorAt(i, new THREE.Color(l * (1 + w), l, l * (1 - w))); } }
    m.castShadow = !/feuer|licht|wasser|mulde/.test(grp) && !n.startsWith('Gras'); m.receiveShadow = true; m.computeBoundingSphere(); m.name = n; return m; };
  if (g === 'land') { const f = mk(); lands.forEach((L, i) => { const st = stoff(grp, n, i); if (!st) return; if (!i) { f.material = st; return L.add(f); } const m = new THREE.InstancedMesh(f.geometry, st, c); m.instanceMatrix = f.instanceMatrix; m.instanceColor = f.instanceColor; m.castShadow = f.castShadow; m.receiveShadow = true; m.boundingSphere = f.boundingSphere; L.add(m); }); }
  else { const m = mk(); (g === 'dreh' ? dreh : fest).add(m); if (n.startsWith('Zahnrad')) gears.push({ m, base: Array.from({ length: c }, (_, i) => { const x = new THREE.Matrix4(); m.getMatrixAt(i, x); return x; }), r: n === 'ZahnradG' ? 1 : n === 'ZahnradM' ? 1 : -2.6 }); }
  }
}
const floor = (n, p, y = 0) => { const m = new THREE.Mesh(GEO[n], MAT['boden_' + n]); m.receiveShadow = true; m.position.y = y; p.add(m); return m; };
floor('disc', dreh); for (let i = 0; i < 4; i++) floor('arm', dreh, -.012).rotation.y = Math.PI / 4 + i * Math.PI / 2;
lands.forEach((L, i) => { floor('land', L).material = MAT['boden_land_' + ecken[TEAM[i]]]; });
{ // Tiefe und Dunstschichten
  const pl = new THREE.PlaneGeometry(420, 420).rotateX(-Math.PI / 2), d = new THREE.Mesh(pl, patch(std({ color: '#2b4a5a' }))); d.position.y = -30; scene.add(d);
  [[-6.5, '#93a8b2'], [-10.5, '#7d98a5'], [-15, '#5f8798']].forEach(([y, c], i) => { const m = new THREE.Mesh(pl, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: U.t, c: { value: col(c) } }, vertexShader: 'varying vec3 p; void main(){ p=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }', fragmentShader: `varying vec3 p; uniform float uT; uniform vec3 c; ${NOISE} void main(){ vec3 q=p*${(.085 + .02 * i).toFixed(3)}+vec3(uT*.018,uT*.012,0.); float n=fb(q+fb(q*.7+5.)*.9); gl_FragColor=vec4(c*.95,smoothstep(.40,.74,n)*.5); }` })); m.position.y = y; m.renderOrder = -i; scene.add(m); });
}
// ---------- Bauten: Wahrzeichen und Kasernen aus Einzelteilen ----------
const BAU = {}, roh = (t, C) => new C(Uint8Array.from(atob(t), c => c.charCodeAt(0)).buffer);
Object.assign(MAT, { balken: patch(std({ map: T.balken_c, normalMap: T.balken_n, roughness: .85 })), eisen: patch(std({ color: '#3b3d41', roughness: .55, metalness: .6, envMap: T.env, envMapIntensity: .6 })), dunkel: patch(std({ color: '#1d1a18' })) });
if (ecken.includes('orcs')) { const e = { roughness: .62, metalness: .5, envMap: T.env, envMapIntensity: .8 }; Object.assign(MAT, { platte: patch(std({ map: T.platte_c, normalMap: T.platte_n, ...e })), strebe: patch(std({ map: T.strebe_c, normalMap: T.strebe_n, ...e })), loch: patch(std({ map: T.loch_c, normalMap: T.loch_n, emissiveMap: T.loch_e, emissive: col('#ffffff'), emissiveIntensity: 2.2, ...e })),
  glut: patch(std({ color: '#17100d', roughness: .95 }), { kohle: 1 }), schlacke: patch(std({ color: '#5a524c', map: T.fels_c, normalMap: T.fels_n, roughness: .7 }), { glut: 1 }) }); }
if (ecken.includes('menschen')) Object.assign(MAT, {
  feder: patch(std({ map: T.feder_c, normalMap: T.feder_n, color: '#e2e9f2', side: 2, roughness: .55, metalness: .45, envMap: T.env, envMapIntensity: .75 })),
  korn: patch(std({ side: 2, roughness: 1 }), { korn: 1, wind: 1 }) });
for (const v of new Set(ecken)) { const j = await (await fetch(`${basis}bau_${v}.json`)).json(); for (const [n, q] of Object.entries(j.teile)) { const g = GEO[n] = new THREE.BufferGeometry(); for (const [k, a, d] of [['position', 'p', 3], ['normal', 'n', 3], ['uv', 'uv', 2]]) g.setAttribute(k, new THREE.BufferAttribute(roh(q[a], Float32Array), d)); g.setIndex(new THREE.BufferAttribute(roh(q.i, Uint16Array), 1)); J.teile[n] = { g: q.g }; } for (const [n, o] of Object.entries(j.bauten)) BAU[`${v}_${n}`] = Object.entries(o).map(([t, m]) => [t, roh(m, Float32Array)]); }
// Ein Bauwerk als Gruppe, vorn = +z, Fuß bei y 0. Mehrfach aufrufbar, die Netze werden geteilt.
function baue(name) { const G = new THREE.Group(); G.name = name; for (const [n, a] of BAU[name]) { const c = a.length / 12, grp = J.teile[n].g, m = new THREE.InstancedMesh(GEO[n], MAT[grp], c); for (let i = 0; i < c; i++) { const o = i * 12; M4.set(...a.subarray(o, o + 12), 0, 0, 0, 1); m.setMatrixAt(i, M4); const l = .82 + rnd() * .34, w = (rnd() - .5) * .05; m.setColorAt(i, new THREE.Color(l * (1 + w), l, l * (1 - w))); } m.castShadow = m.receiveShadow = true; m.computeBoundingSphere(); G.add(m); } return G; }
// Wahrzeichen stehen seitlich außerhalb des Spielfelds auf einem Felsvorsprung
const huegel = (x, z) => { const a = Math.abs(x) - 62, b = Math.abs(z) - 62, t = clamp(1 - ((a > 0 && b > 0 ? 0 : Math.hypot(a, b)) - 24) / 12, 0, 1); return 2.5 * t * t * (3 - 2 * t); }; // wie heightAt in shared/map.js
const ECK = [[-1, -1], [1, -1], [1, 1], [-1, 1]], WAHRZEICHEN = { menschen: 'menschen_horst', orcs: 'orcs_schmiede' }; scene.updateMatrixWorld();
ECK.forEach(([sx, sz], t) => { const n = WAHRZEICHEN[ecken[t]]; if (!n) return; const g = baue(n); g.position.set(sx * 88, 2.4, sz * 64); g.rotation.y = Math.atan2(-sx, -sz * .4); scene.add(g);
  [[0, 0, 1.5, 1.35, 0], [2.5, 3.5, 1.1, 1, 1.4], [-2.8, -3, 1.1, 1, 2.2], [3, -3, 1.2, 1.1, 4], [-3.5, 2.6, 1., 1, 5]].forEach(([x, z, s, h, r], i) => { const m = new THREE.Mesh(GEO['Klippe' + i], stoff('fels', '', TEAM.indexOf(t))); m.scale.set(s * 1.5, h, s * 1.5); m.rotation.y = r; m.position.set(sx * 88 + x, 2.45 - 6.05 * h - (i ? .5 : 0), sz * 64 + z); m.castShadow = m.receiveShadow = true; scene.add(m); }); });
// Orcs: Schlackehaufen neben dem Hof und eine flache Rauchdecke, die von der Schmiede nach außen zieht
ecken.forEach((v, t) => { if (v !== 'orcs') return; const [sx, sz] = ECK[t];
  for (const [x, z, r] of [[80.5, 52, 1.9], [82, 74, 1.6], [57, 44, 1.5], [44, 58, 1.7], [38.5, 63, 1.2], [62.5, 39, 1.2]]) for (let k = 0; k < 7; k++) { const a = k * 2.4, d = k ? r * (.35 + .12 * k) : 0, m = new THREE.Mesh(GEO['Brocken' + k % 4], MAT.schlacke), g = r * (k ? .30 + rnd() * .22 : .72); m.position.set(sx * (x + Math.cos(a) * d), huegel(x, z) + g * .25, sz * (z + Math.sin(a) * d)); m.scale.set(g, g * (k ? .8 : .95), g); m.rotation.y = a * 3; m.castShadow = m.receiveShadow = true; scene.add(m); }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(40, 24, 1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: U.t, s: { value: sx } }, vertexShader: 'varying vec2 p; varying vec3 w; void main(){ p=uv-.5; w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }', fragmentShader: `varying vec2 p; varying vec3 w; uniform float uT,s; ${NOISE} void main(){ float n=fb(vec3(w.x*.22-s*uT*.35,uT*.10,w.z*.22)+fb(vec3(w.xz*.12,uT*.05))*1.4); float x=p.x*s+.5; float a=smoothstep(.02,.30,x)*smoothstep(1.,.45,x)*smoothstep(.5,.18,abs(p.y)); gl_FragColor=vec4(mix(vec3(.035,.032,.032),vec3(.20,.17,.15),smoothstep(.40,.75,n)),a*smoothstep(.36,.62,n+.10)*.82); }` })); m.position.set(sx * 97, 13.4, sz * 64); m.renderOrder = 5; scene.add(m); });
// Kornfelder der Menschen: zwei Stücke im Gras neben Hof und Weg, höchstens 1 m hoch
ecken.forEach((v, t) => { if (v !== 'menschen') return; const [sx, sz] = ECK[t], L = [[], []];
  for (const [x0, x1, z0, z1] of [[36.5, 44.5, 56.5, 65], [56.5, 65, 36.5, 44.5]]) for (let x = x0; x < x1; x += .42) for (let z = z0; z < z1; z += .42) { const X = x + (rnd() - .5) * .3, Z = z + (rnd() - .5) * .3, e = Math.min(X - x0, x1 - X, Z - z0, z1 - Z) + Math.sin(X * 1.3 + Z) * .5; if (e < .1) continue; L[rnd() * 2 | 0].push([X, Z, .72 + rnd() * .3 + Math.min(e, 1) * .12, rnd() * 6.28]); }
  L.forEach((l, k) => { const m = new THREE.InstancedMesh(GEO['Korn' + k], MAT.korn, l.length), q = new THREE.Object3D(); l.forEach(([x, z, s, r], i) => { q.position.set(sx * x, huegel(x, z), sz * z); q.rotation.y = r; q.scale.set(1.15, s, 1.15); q.updateMatrix(); m.setMatrixAt(i, q.matrix); const h = .8 + rnd() * .4; m.setColorAt(i, new THREE.Color(h, h, h * .95)); }); m.receiveShadow = true; m.computeBoundingSphere(); scene.add(m); }); });
const C = { x: 0, z: 0, d: 30 };
// ---------- Feuer und Laternen als echte Lichter: die nächsten sechs zum Bild leuchten, Funken steigen auf, Staub schwebt ----------
const FEUER = []; for (const [k, v] of Object.entries(J.orte)) { const [g, n] = k.split('|'), art = { FeuerWarm: 0, FeuerBlau: 1, LaternenLicht: 2 }[n]; if (art === undefined) continue; const a = V(Float32Array, v); for (const p of g === 'land' ? lands : [g === 'dreh' ? dreh : fest]) for (let i = 0; i < a.length; i += 12) FEUER.push({ p, art, l: new THREE.Vector3(a[i + 3], a[i + 7] + (art === 2 ? 1.0 : 1.3), a[i + 11]), w: new THREE.Vector3(), s: FEUER.length * 1.7 }); }
const FARBE = [new THREE.Color(1, .42, .10), new THREE.Color(1, .60, .24), new THREE.Color(1, .55, .20)], KRAFT = [44, 20, 13], lampen = Array.from({ length: LITE ? 3 : 6 }, () => { const l = new THREE.PointLight(0xffffff, 0, 9, 2); scene.add(l); return l; });
function feuerlicht() { const t = U.t.value, weit = C.d * .95 + 4; for (const f of FEUER) { f.w.copy(f.l).applyMatrix4(f.p.matrixWorld); f.d = Math.hypot((f.w.x - C.x) * .62, f.w.z - C.z + 1); } FEUER.sort((a, b) => a.d - b.d); const rand = Math.min(weit, FEUER[lampen.length].d);
  lampen.forEach((l, i) => { const f = FEUER[i], k = clamp((rand - f.d) / 2.5, 0, 1); l.position.copy(f.w); l.color.copy(FARBE[f.art]); l.intensity = U.fx.value * AN.feuer * KRAFT[f.art] * k * (f.art === 2 ? 1 : .88 + .12 * Math.sin(t * 9 + f.s) * Math.sin(t * 5.3 + f.s * 2)); }); }
const punkte = (n, u, vs, fs) => { const g = new THREE.BufferGeometry(), a = new Float32Array(n * 3); for (let i = 0; i < a.length; i++) a[i] = rnd(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: U.t, fx: U.fx, px: U.px, ...u }, vertexShader: 'uniform float uT,px,fx; varying vec3 c; ' + vs, fragmentShader: 'varying vec3 c; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(c*' + fs + ',1.); }' })); m.frustumCulled = false; scene.add(m); return m; };
const staub = punkte(LITE ? 250 : 700, { z: { value: new THREE.Vector3() } }, 'uniform vec3 z; void main(){ vec3 b=vec3(46.,7.,34.), q=position*b+vec3(uT*.35+sin(uT*.4+position.y*40.)*.5,sin(uT*.3+position.x*50.)*.5,uT*.18); q=mod(q-z*vec3(1.,0.,1.),b)-b*.5+z*vec3(1.,0.,1.); q.y+=4.; float s=.5+.5*sin(uT*(.5+position.x)+position.z*60.); c=vec3(1.,.80,.52)*s*.9*fx; vec4 v=viewMatrix*vec4(q,1.); gl_Position=projectionMatrix*v; gl_PointSize=px*(.05+.07*position.y)/-v.z; }', 'pow(max(1.-r,0.),1.6)');
const FN = 60, EN = 16, funken = punkte(FN * EN, { ort: { value: Array.from({ length: FN }, () => new THREE.Vector4(0, -99, 0, 0)) } }, `uniform vec4 ort[${FN}]; void main(){ int i=gl_VertexID/${EN}; vec4 o=ort[i]; float l=fract(position.x+uT*(.22+.25*position.y)), a=position.z*6.283; vec3 q=o.xyz+vec3(cos(a)*.16+sin(uT*2.+a*3.)*.22*l,l*2.3-.25,sin(a)*.16+cos(uT*1.7+a*5.)*.22*l)*(o.w>.5?.8:1.25); c=(o.w>.5?vec3(4.6,2.6,.9):vec3(5.,1.9,.35))*(1.-l)*smoothstep(0.,.08,l)*fx; vec4 v=viewMatrix*vec4(q,1.); gl_Position=projectionMatrix*v; gl_PointSize=px*(.055+.06*position.y)/-v.z; }`, 'smoothstep(1.,.2,r)');
const FL = FEUER.filter(f => f.art < 2);
function teilchen() { staub.visible = funken.visible = !!(U.fx.value && AN.funken); staub.material.uniforms.z.value.set(C.x, 0, C.z); FL.sort((a, b) => a.d - b.d); const o = funken.material.uniforms.ort.value; for (let i = 0; i < FN; i++) { const f = FL[i]; if (f && f.d < 40) o[i].set(f.w.x, f.w.y - 1., f.w.z, f.art); else o[i].set(0, -99, 0, 0); } }
// ---------- Nachbearbeitung: Leuchten, Tonkurve, Randabdunklung ----------
const HF = { type: THREE.HalfFloatType, depthBuffer: false }, main = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: LITE ? 2 : 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) }), bl = [4, 8, 16].map(d => ({ d, a: new THREE.WebGLRenderTarget(4, 4, HF), b: new THREE.WebGLRenderTarget(4, 4, HF) }));
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad); const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', pass = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false });
const mBright = pass('uniform sampler2D t; uniform vec2 p; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)c+=min(texture2D(t,v+vec2(x,y)*p).rgb,vec3(6.)); c/=9.; gl_FragColor=vec4(max(c-.62,0.)*1.5,1.); }', { t: { value: null }, p: { value: new THREE.Vector2() } }), mBlur = pass('uniform sampler2D t; uniform vec2 p; void main(){ vec3 c=texture2D(t,v).rgb*.2; float s=.2; for(int i=1;i<6;i++){ float w=.2*exp(-float(i*i)/9.); c+=(texture2D(t,v+p*float(i)).rgb+texture2D(t,v-p*float(i)).rgb)*w; s+=2.*w; } gl_FragColor=vec4(c/s,1.); }', { t: { value: null }, p: { value: new THREE.Vector2() } });
// Halbe Auflösung: r = Eckenschatten, g = Sonnenstrahlen im Dunst, b = Tiefe
const raum = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { ...HF, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })), VP = { an: U.an, ip: { value: new THREE.Matrix4() }, iv: { value: new THREE.Matrix4() }, tiefe: { value: main.depthTexture }, uT: U.t, fx: U.fx };
const ORT = 'uniform sampler2D tiefe; uniform mat4 ip,iv; vec3 ort(vec2 u){ vec4 q=ip*vec4(vec3(u,texture2D(tiefe,u).r)*2.-1.,1.); return q.xyz/q.w; }';
const mRaum = pass(`${ORT} uniform highp sampler2DShadow sch; uniform mat4 sm; uniform float uT,ph; uniform vec2 p; ${NOISE}
  void main(){ vec3 P=ort(v), l=P-ort(v-vec2(p.x,0.)), r=ort(v+vec2(p.x,0.))-P, d=P-ort(v-vec2(0.,p.y)), u=ort(v+vec2(0.,p.y))-P; vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(d.z)<abs(u.z)?d:u));
    float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), ao=0.;
    for(int i=0;i<${LITE ? 10 : 20};i++){ float k=(float(i)+ign)/${LITE ? 10 : 20}., a=(float(i)+ign)*2.39996; float R=1.15*k*k+.05; vec2 o=vec2(cos(a),sin(a))*R*ph/-P.z; vec3 w=ort(v+o*vec2(p.y/p.x>1.?1.:p.x/p.y,1.))-P; float L=length(w)+1e-4; ao+=max(dot(w,n)/L-.12,0.)*smoothstep(1.5,.2,L); }
    ao=clamp(1.-ao*${LITE ? '.30' : '.15'},0.,1.);
    vec3 W=(iv*vec4(P,1.)).xyz, E=iv[3].xyz, D=W-E; float h=clamp((9.-E.y)/D.y,0.,1.); vec3 S=E+D*h, T=(W-S)/${LITE ? 8 : 18}.; float g=0.; for(int i=0;i<${LITE ? 8 : 18};i++){ vec3 q=S+T*(float(i)+ign); vec4 c=sm*vec4(q,1.); vec3 z=c.xyz/c.w; float lit=any(lessThan(z.xy,vec2(0.)))||any(greaterThan(z.xy,vec2(1.)))?1.:texture(sch,vec3(z.xy,z.z-.0006)); g+=lit*(.02+.98*smoothstep(1.,-9.,q.y))*(.15+1.7*vn(q*.35+vec3(uT*.12,0.,uT*.07)))*smoothstep(62.,46.,length(q.xz)); }
    gl_FragColor=vec4(ao,g/${LITE ? 8 : 18}.*min(length(W-S),22.)*.055,-P.z,1.); }`, { ...VP, sch: { value: null }, sm: { value: sun.shadow.matrix }, ph: { value: 1 }, p: { value: new THREE.Vector2() } });
const mWisch = pass('uniform sampler2D t; uniform vec2 p; void main(){ vec4 m=texture2D(t,v); vec3 s=vec3(m.rg,1.)*.25; for(int i=1;i<5;i++) for(int j=-1;j<2;j+=2){ vec4 q=texture2D(t,v+p*float(i*j)); float w=.22*exp(-float(i*i)/10.)*exp(-abs(q.b-m.b)*6.); s+=vec3(q.rg,1.)*w; } gl_FragColor=vec4(s.rg/s.b,m.b,1.); }', { t: { value: null }, p: { value: new THREE.Vector2() } });
const mOut = pass(`uniform sampler2D t,a,b,c,ra; uniform vec2 rp; uniform float uT,fx; uniform vec4 an; ${ORT} ${NOISE}
  vec2 hol(float z){ vec2 q=v/rp-.5, f=fract(q); q=(floor(q)+.5)*rp; vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i&1,i>>1); vec4 k=texture2D(ra,q+o*rp); float w=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)*(.02+exp(-abs(k.b-z)*5.)); s+=vec3(k.rg,1.)*w; } return s.xy/s.z; }
  vec3 raumlicht(vec3 k){ vec3 P=ort(v), W=(iv*vec4(P,1.)).xyz; vec2 r=hol(-P.z); float hell=smoothstep(.75,1.6,max(k.r,max(k.g,k.b))), tief=smoothstep(-7.,-2.,W.y);
    float ao=mix(1.,r.x,tief*(1.-hell)*an.x); k*=mix(vec3(ao),vec3(1.),vec3(.10,.03,.0)*(1.-ao)); vec2 q=W.xz+vec2(W.y*1.06,W.y*.68);
    float wo=smoothstep(.40,.62,fb(vec3(q*.040+vec2(uT*.022,uT*.012),2.))); k*=mix(vec3(1.),vec3(.60,.70,.86),wo*(1.-hell)*.60*an.z);
    return k+vec3(1.,.76,.47)*r.y*(1.-.6*wo)*.40*an.y; }
  vec3 s(vec3 x){ return mix(x*12.92,1.055*pow(max(x,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,x)); }
  void main(){ vec3 k=texture2D(t,v).rgb; if(fx>.5) k=raumlicht(k); k=s(k); vec3 g=texture2D(a,v).rgb*.35+texture2D(b,v).rgb*.35+texture2D(c,v).rgb*.45; k+=g*.55*(1.-min(k,1.)*.5); k*=1.04; k*=1.-.26*(1.-min(k,1.)); k*=1.+vec3(-.030,0.,.035)*(1.-min(dot(k,vec3(.333))*2.2,1.)); k*=vec3(1.035,1.,.955); float l=dot(k,vec3(.333)); k=l+(k-l)*1.04; float r=length((v-.5)*vec2(1.7,1.6)); k*=1.-.30*smoothstep(.55,1.15,r); gl_FragColor=vec4(k,1.); }`, { ...VP, ra: { value: raum[0].texture }, rp: { value: new THREE.Vector2() }, t: { value: main.texture }, a: { value: bl[0].a.texture }, b: { value: bl[1].a.texture }, c: { value: bl[2].a.texture } });
const draw = (m, t) => { quad.material = m; R.setRenderTarget(t); R.render(qs, qc); };
function post(cam) { mBright.uniforms.t.value = main.texture; mBright.uniforms.p.value.set(1.3 / main.width, 1.3 / main.height); let src = null; for (const q of bl) { if (!src) draw(mBright, q.a); else { mBlur.uniforms.t.value = src; mBlur.uniforms.p.value.set(0, 0); draw(mBlur, q.a); } for (const [x, y, A, B] of [[1, 0, q.a, q.b], [0, 1, q.b, q.a]]) { mBlur.uniforms.t.value = A.texture; mBlur.uniforms.p.value.set(x / q.a.width, y / q.a.height); draw(mBlur, B); } src = q.a.texture; }
  if (U.fx.value) { const r = raum[0], q = mRaum.uniforms; VP.ip.value.copy(cam.projectionMatrixInverse); VP.iv.value.copy(cam.matrixWorld); q.sch.value = sun.shadow.map.depthTexture; q.p.value.set(1 / r.width, 1 / r.height); q.ph.value = .5 / Math.tan(cam.fov * Math.PI / 360); draw(mRaum, r); for (const [x, y, A, B] of [[1, 0, raum[0], raum[1]], [0, 1, raum[1], raum[0]]]) { mWisch.uniforms.t.value = A.texture; mWisch.uniforms.p.value.set(x / r.width, y / r.height); draw(mWisch, B); } mOut.uniforms.rp.value.set(1 / r.width, 1 / r.height); }
  draw(mOut, null); }
// ---------- Größe, Schatten, Brücke, Bild ----------
let dirty = true, last = '', seiten = 16 / 9;
function groesse(W, H, fov = 38) { seiten = W / H; main.setSize(W, H); raum.forEach(q => q.setSize(W >> 1, H >> 1)); U.px.value = H / (2 * Math.tan(fov * Math.PI / 360)); bl.forEach(q => { q.a.setSize(W / q.d | 0, H / q.d | 0); q.b.setSize(W / q.d | 0, H / q.d | 0); }); dirty = true; }
function sonne() { const k = [C.x, C.z, C.d].map(v => Math.round(v * 2)).join(); if (k === last && !dirty) return; last = k; dirty = false; const s = C.d * Math.max(.72, .36 * seiten * 1.12) + 6, o = sun.shadow.camera, tx = 2 * s / SM; o.left = o.bottom = -s; o.right = o.top = s; o.near = 1; o.far = 260; o.updateProjectionMatrix(); sun.shadow.normalBias = tx * 1.2; sun.target.position.set(Math.round(C.x / tx) * tx, 0, Math.round((C.z - 1) / tx) * tx); sun.position.copy(sun.target.position).addScaledVector(SUN, 120); sun.target.updateMatrixWorld(); sun.updateMatrixWorld(); R.shadowMap.needsUpdate = true; }
function winkel(ang) { dreh.rotation.y = ang; const h = AN.sonne * ang; SUN.set(SUN0.x * Math.cos(h) - SUN0.z * Math.sin(h), SUN0.y, SUN0.x * Math.sin(h) + SUN0.z * Math.cos(h)); for (const g of gears) { g.base.forEach((b, i) => { M4.makeRotationY(ang * 5 * g.r * (i % 2 ? 1 : -1)); g.m.setMatrixAt(i, M4.premultiply(b)); }); g.m.instanceMatrix.needsUpdate = true; } dirty = true; }
// Mulde i (0..3) füllt sich mit Licht, wenn ein Team ausgeschieden ist. an = false leert sie wieder.
function mulde(i, an = true, farbe = '#fff0cc', team = '#ffffff') { const m = MULDEN[i]; m.soll = an ? 1 : 0; if (an) { m.farbe.set(farbe); m.team.set(team); } }
function muldenlicht(dt) { const u = MAT.mulde.uniforms; MULDEN.forEach((m, i) => { m.k += clamp(m.soll - m.k, -dt / 1.5, dt / 1.5); u.licht.value[i].set(m.farbe.r, m.farbe.g, m.farbe.b, m.k); u.team.value[i].copy(m.team); }); }
function bild(dt, cam, ort) { U.t.value += dt; muldenlicht(dt); C.x = ort.x; C.z = ort.z; C.d = ort.d; cam.updateMatrixWorld(); sonne(); root.updateMatrixWorld(); feuerlicht(); teilchen(); R.setRenderTarget(main); R.render(scene, cam); post(cam); }
return { root, dreh, fest, lands, sun, sky, SUN, U, AN, T, FEUER, NOISE, groesse, winkel, warnung: v => { U.warn.value = v; }, schatten: () => { R.shadowMap.needsUpdate = true; }, mulde, baue, neu: () => { dirty = true; }, nebel: patch, bild };
}
