// Karte „The Anvil of Noon“, gemalte Fassung: Ambossbahn mit Horn und Breitende, Schlackesee, Schlagschatten, Hammer, Sterneisen, Funken, Staub.
//   const daten = await ladeAmboss(basis, R);      // Formen und gemalte Flächen aus assets/amboss/
//   const amboss = createAmboss(a, { lite, daten });    // a = Rückgabe von ladeArena, direkt danach und vor dem Vorwärmen
//   amboss.update(sim, dt);                       // je Bild, liest nur sim.time und sim.hammer (js/sim/hammer.js)
//   amboss.teile.see = false;                     // Teile zum Messen abschalten: see, hammer, staub, funken, schatten
// Ersetzt nur die Mitte. Brückenarme, Wege und Ecken bleiben die vorhandenen Teile, die Arme bekommen hier genietete Eisenplatten und rußigen Stein.
// Alle Netze und Stoffe entstehen beim Laden; im Spiel ändern sich nur Zahlen (Uniforms) und Sichtbarkeit.
import * as THREE from 'three';
import { kompakt } from '../kompakt.js';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), glatt = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const MASS = { bahn: 16.5, kante: 12.4, see: -12.5, block: 2.35, horn: 33, ende: 25.5, stiel: 92, fall: .50, liegt: .10, hebt: .72 };

// Ketten: Anfang an der Klippe, Ende in der Schlacke, Durchhang, Größe der Glieder, Verdrehung
const KETTEN = [[[-50, 1.4, -15], [-36, -8.5, -5], -4, 2.5, .3], [[-50, 1.2, 21], [-36, -11, 13], -4, 2.0, 1.1], [[50, 1.4, 13], [37, -8.5, 4], -4, 2.5, .8], [[50, 1.2, -23], [35, -11, -15], -4, 2.0, .2], [[-16, 1.4, -51], [-6, -8.5, -36], -4, 2.4, .5], [[20, 1.2, 50], [10, -10, 35], -4, 2.2, .9]];

/** kachelbares Muster: R = Abstand zur Zellgrenze (Risse), G = weiches Rauschen, B = Zufallswert je Zelle */
function muster(n = 256, zellen = 9) {
  let s = 77; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, px = [], pz = [], w = []; for (let i = 0; i < zellen * zellen; i++) { px.push(rnd()); pz.push(rnd()); w.push(rnd()); }
  const G = [4, 8, 16, 32].map(k => ({ k, v: Array.from({ length: k * k }, rnd) })), data = new Uint8Array(n * n * 4), mod = (a, m) => (a % m + m) % m;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let g = 0, sum = 0; G.forEach(({ k, v }, j) => { const a = x / n * k, b = y / n * k, i = Math.floor(a), l = Math.floor(b), u = (a - i) ** 2 * (3 - 2 * (a - i)), t = (b - l) ** 2 * (3 - 2 * (b - l)), q = (c, d) => v[mod(d, k) * k + mod(c, k)], f = .5 ** j; g += f * ((q(i, l) * (1 - u) + q(i + 1, l) * u) * (1 - t) + (q(i, l + 1) * (1 - u) + q(i + 1, l + 1) * u) * t); sum += f; });
    const zx = x / n * zellen + (g / sum - .5) * .55, zy = y / n * zellen + (g / sum - .5) * .4, ix = Math.floor(zx), iy = Math.floor(zy); let d1 = 9, d2 = 9, id = 0;
    for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const c = mod(iy + j, zellen) * zellen + mod(ix + i, zellen), d = Math.hypot(ix + i + px[c] - zx, iy + j + pz[c] - zy); if (d < d1) { d2 = d1; d1 = d; id = c; } else if (d < d2) d2 = d; }
    data.set([clamp((d2 - d1) * 2, 0, 1) * 255, g / sum * 255, w[id] * 255, 255], (y * n + x) * 4);
  }
  const t = new THREE.DataTexture(data, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
const BILDER = ['bahn', 'arm', 'eisen', 'holz', 'platte'].flatMap(n => [n + '_c', n + '_n']).concat('schlacke');
/** Formen (netze.json) und gemalte Flächen laden; basis = Ordner assets/amboss/, R = Renderer zum Packen der Bilder */
export async function ladeAmboss(basis, R) {
  const tl = new THREE.TextureLoader(), T = {}, N = {}, roh = (b, A) => new A(Uint8Array.from(atob(b), c => c.charCodeAt(0)).buffer);
  const [J] = await Promise.all([fetch(basis + 'netze.json').then(r => { if (!r.ok) throw new Error('netze.json ' + r.status); return r.json(); }), ...BILDER.map(n => tl.loadAsync(basis + n + '.webp').then(t => {
    t.colorSpace = n.endsWith('_c') ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; T[n] = kompakt(R, t); }))]);
  for (const [k, v] of Object.entries(J)) { const g = N[k] = new THREE.BufferGeometry(), q = roh(v.p, Uint16Array), p = new Float32Array(q.length); for (let i = 0; i < q.length; i++) p[i] = q[i] / 65535 * v.s + v.o[i % 3];
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(roh(v.n, Int8Array), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(roh(v.c, Uint8Array), 3, true)); g.setAttribute('kante', g.attributes.color); g.setAttribute('uv', new THREE.BufferAttribute(roh(v.u, Float32Array), 2)); g.setIndex(new THREE.BufferAttribute(roh(v.i, v.w ? Uint32Array : Uint16Array), 1)); }
  return { T, N };
}

/** Heiße Luft statt blauem Dunst: tauscht in allen Stoffen der Arena die vier Dunstfarben und lässt Rauchfahnen an den Wänden aufsteigen */
const HEISS = { '#33424d': '#4a3325', '#141f28': '#1d120c', '#7b909c': '#a07a58', '#8b9ba0': '#8a6d52' };
function heiss(a) {
  const f = c => `vec3(${new THREE.Color(c).toArray().map(v => v.toFixed(4)).join()})`, tausch = Object.entries(HEISS).map(([k, v]) => [f(k), f(v)]), fertig = new Set();
  a.root.traverse(o => { for (const m of [o.material].flat()) if (m?.onBeforeCompile && !fertig.has(m)) { fertig.add(m); const p = m.onBeforeCompile, k = m.customProgramCacheKey?.bind(m); let da = false;
    m.onBeforeCompile = (s, R) => { p.call(m, s, R); for (const [x, y] of tausch) if (s.fragmentShader.includes(x)) { da = true; s.fragmentShader = s.fragmentShader.replaceAll(x, y); }
      if (da) s.fragmentShader = s.fragmentShader.replace('gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,f);', 'gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,f); ' + SCHWADEN); };
    m.customProgramCacheKey = () => 'heiss|' + (k ? k() : p.toString()); m.needsUpdate = true; } });
}
// nur unter Bodenhöhe und innerhalb der Schlucht: Glutschein von unten, darüber braune Fahnen, die nach oben ziehen
const SCHWADEN = `if(vW.y<-.6&&max(abs(vW.x),abs(vW.z))<66.){ float t_=-vW.y; float q_=fb(vec3((vW.x+vW.z)*.09,vW.y*.06-uT*.16,(vW.x-vW.z)*.09)), z_=fb(vec3((vW.x+vW.z)*.30+q_*2.,vW.y*.11-uT*.34,(vW.x-vW.z)*.30)); float a_=smoothstep(.40,.72,q_*.62+z_*.38)*smoothstep(2.2,7.,t_); gl_FragColor.rgb+=gl_FragColor.rgb*vec3(1.6,.48,.10)*smoothstep(3.,13.,t_)*1.5; gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(vec3(.17,.115,.078),vec3(.42,.17,.05),smoothstep(5.,13.,t_)),a_*.62); }`;

export function createAmboss(a, { lite = false, daten } = {}) {
  const { T, N } = daten;
  const U = { uFest: { value: 1 }, uZ: { value: new THREE.Vector4(0, 99, 0, 0) }, uM: { value: muster() } }, welt = new THREE.Group(), dreh = new THREE.Group(), eigen = []; // uFest: Deckkraft des Hammers; uZ: Schatten 0..1, Sekunden seit dem Schlag, Hitze 0..1, Sterneisen 0..1
  welt.name = 'amboss'; dreh.name = 'amboss-dreh'; a.welt.add(welt); a.dreh.add(dreh); dreh.rotation.y = Math.PI / 2; // Horn zeigt zu Beginn nach Westen
  const merke = x => (eigen.push(x), x);
  // ---------- Stoffe ----------
  const KOPF = 'varying vec3 vP; uniform float uFest; uniform vec4 uZ; uniform sampler2D uM;\n';
  // Gemalte Kachel ohne Naht auf jede Form: die zwei stärksten Achsen der Fläche werden gemischt. vK = gebacken: R blanke Kante, G Kehle, B Höhe
  const KACHEL = `varying vec3 vO,vK; uniform sampler2D kC,kN; float kR=1.; vec3 kW; vec2 kG,kA; uniform float kS,kF;
    void kachelLage(out vec2 a,out vec2 b,out float t){ vec3 n=abs(normalize(vO)); vec3 p=vP*kS; if(n.x>n.y&&n.x>n.z){ a=p.zy; bool y=n.y>n.z; b=y?p.xz:p.xy; t=y?n.y:n.z; t/=n.x; } else if(n.y>n.z){ a=p.xz; bool x=n.x>n.z; b=x?p.zy:p.xy; t=(x?n.x:n.z)/n.y; } else { a=p.xy; bool x=n.x>n.y; b=x?p.zy:p.xz; t=(x?n.x:n.y)/n.z; } t=smoothstep(.55,1.,t)*.5; }
    void kacheln(){ vec2 a,b; float t; kachelLage(a,b,t); kA=a/kS; vec2 ax=dFdx(vP.xy+vP.zz*.7)*kS, ay=dFdy(vP.xy+vP.zz*.7)*kS; kW=mix(textureGrad(kC,a,ax,ay).rgb,textureGrad(kC,b,ax,ay).rgb,t); vec3 g=mix(textureGrad(kN,a,ax,ay).rgb,textureGrad(kN,b,ax,ay).rgb,t); kG=g.xy*2.-1.; kR=g.b*1.25; }
    vec3 kachelNormal(vec3 n){ vec3 u=normalize(cross(n,vec3(.31,.95,.07))), v=cross(n,u); return normalize(n+(u*kG.x+v*kG.y)*.38); }
`;
  const RAND = `vec3 sf=texture2D(uM,kA*kF+(kW.rg-.3)*.03).rgb; float gr=texture2D(uM,vP.xy*.031+vP.z*.023).g, gf=texture2D(uM,vP.zy*.19+vP.x*.13).g, ka=smoothstep(.25,.95,vK.r+(kW.g-.29)*1.6+(gf-.5)*.9)*smoothstep(.04,.22,vK.r), ke=smoothstep(.15,.9,vK.g);
    diffuseColor.rgb*=mix(.55,1.35,gr)*(.30+2.3*kW.g); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.115,.045,.018)*(.3+kW.r*2.2),smoothstep(.55,1.05,ke*.5+(gr-.40)*1.5+(kW.r-.30)*2.4+gf*.35)*.6); diffuseColor.rgb*=1.-.45*ke; { float gz=smoothstep(.16,.05,abs(sf.r-.10)); diffuseColor.rgb*=mix(.76,1.24,sf.b)*(1.+.75*gz*smoothstep(.42,.6,gf))*(1.-.6*smoothstep(.05,.0,sf.r)); kR*=mix(1.15,.92,sf.b); kG+=(vec2(sf.b,fract(sf.b*7.3))-.5)*.22; } // Schmiedeflächen: jede Schlagfläche etwas anders hell, Grate blank
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.235,.205,.17)*(.45+1.9*kW.g),ka*.70); kR*=1.-.40*ka;`;
  const stoff = (name, o, farbe = '', licht = '', vor = '') => { const m = merke(a.nebel(new THREE.MeshStandardMaterial({ envMap: a.T.env, ...(({ kachel, naht, ...r }) => r)(o) }), {})), p = m.onBeforeCompile;
    m.onBeforeCompile = s => { p(s); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;' + (vor === KACHEL ? '' : ' varying vec3 vK; attribute vec3 kante;')).replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;' + (vor === KACHEL ? '' : ' vK=kante;'));
if (o.naht) s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', 'vec3 nq_=texture2D(normalMap,vNormalMapUv).rgb; float roughnessFactor=roughness*nq_.b;').replace('#include <normal_fragment_maps>', `vec3 nm_=vec3((nq_.xy-.5)*${o.naht},0.); nm_.z=sqrt(max(.04,1.-dot(nm_.xy,nm_.xy))); normal=normalize(tbn*nm_);`); // Bild: R,G Normale, B Rauheit
      Object.assign(s.uniforms, { kC: { value: T[(o.kachel || 'eisen') + '_c'] }, kN: { value: T[(o.kachel || 'eisen') + '_n'] } });
      s.fragmentShader = s.fragmentShader.replace('#include <common>', KOPF + (vor === KACHEL ? '' : 'varying vec3 vK;\n') + '#include <common>\n' + vor).replace('#include <color_fragment>', '#include <color_fragment>\n' + farbe).replace('#include <opaque_fragment>', '#include <opaque_fragment>\n' + licht); };
    if (vor === KACHEL) { const q = m.onBeforeCompile; m.onBeforeCompile = s => { q(s); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n normal=kachelNormal(normal);').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor*=kR;').replace('#include <map_fragment>', '#include <map_fragment>\n KACHELN').replace('KACHELN', 'kacheln(); diffuseColor.rgb*=kW;'); s.vertexShader = s.vertexShader.replace('varying vec3 vP;', 'varying vec3 vP,vO,vK;').replace('vP=position;', 'vP=position; vO=normal; vK=color;').replace('#include <common>', '#include <common>\n#ifndef USE_COLOR\nattribute vec3 color;\n#endif'); }; }
    m.customProgramCacheKey = () => 'amboss-' + name; return m; };
  const GLUT = 'gl_FragColor.rgb+=vec3(1.,.30,.06)*.30*smoothstep(-2.5,-12.,vW.y)*diffuseColor.rgb*4.;'; // Widerschein der Schlacke von unten
  const eisen = { color: '#a3978c', roughness: .62, metalness: .55, envMapIntensity: 1.0 };
  const platte = { naht: 'vec2(1.61)', map: T.platte_c, normalMap: T.platte_n, color: '#c9c4bf', roughness: .92, metalness: .72, envMapIntensity: 1.2 }; // genietete Platten nach der Bildlage der Formen
  const RISS = 'float ka=smoothstep(.42,.95,vK.r); { float ab=ka*smoothstep(.30,.62,texture2D(uM,vP.xy*.13+vP.z*.11).g); diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,.72,ka),diffuseColor.rgb*1.5+vec3(.085,.074,.060),ab*.8); } diffuseColor.rgb*=1.-.45*smoothstep(.15,.9,vK.g);';
  const M = {
    bahn: stoff('bahn', { naht: 'vec2(3.,-3.)', map: T.bahn_c, normalMap: T.bahn_n, roughness: .92, metalness: .55, envMapIntensity: .55 },
      `vec3 m1=texture2D(uM,vP.xz*.043).rgb, m2=texture2D(uM,vP.xz*.21+m1.g*.1).rgb; diffuseColor.rgb*=mix(.86,1.12,m1.g)*mix(.60,.95,smoothstep(8.,16.5,length(vP.xz)+(m2.g-.5)*5.));`,
      `{ vec2 w=abs(vW.xz); float o=max(max(w.x,w.y),(w.x+w.y)*.7071), r=length(vW.xz), k=uZ.x, c=smoothstep(.022,.0,dot(diffuseColor.rgb,vec3(.3,.6,.1)))*1.1+smoothstep(.10,.0,m2.r)*.35;
        float R=mix(3.,${MASS.kante.toFixed(1)},smoothstep(0.,.85,k)), s=mix(4.5,.45,k); gl_FragColor.rgb*=1.-step(.001,k)*mix(.40,.70,k)*(1.-smoothstep(R-s,R+s*.25,o)); // Schlagschatten wächst und wird scharf
        gl_FragColor.rgb+=vec3(2.6,.62,.09)*step(.001,k)*(.35+.65*k)*(smoothstep(.34,.10,abs(o-${MASS.kante.toFixed(1)}))+.22*smoothstep(1.6,.0,abs(o-${MASS.kante.toFixed(1)})))*mix(.55,1.,m2.g); // Gefahrenkante: innerhalb trifft der Hammer
        float n=smoothstep(14.,2.,r); gl_FragColor.rgb+=vec3(3.4,.85,.12)*uZ.z*c*n*1.3+vec3(.80,.15,.02)*uZ.z*uZ.z*smoothstep(${MASS.kante.toFixed(1)},4.,o)*mix(.4,1.,m1.g); // Hitze nach dem Schlag
        gl_FragColor.rgb+=vec3(2.2,1.0,.36)*exp(-uZ.y*4.)*pow(smoothstep(4.2,.0,abs(r-uZ.y*34.+(m1.g-.5)*7.)),2.)*mix(.35,1.,m2.g); }`), // Druckwelle
    eisen: stoff('eisen', platte, RISS, GLUT + 'gl_FragColor.rgb+=vec3(2.4,.50,.06)*smoothstep(.030,.012,dot(texture2D(map,vMapUv).rgb,vec3(.33)))*smoothstep(-1.4,-6.,vW.y)*(.55+.25*sin(uT*1.3+vW.x));'),
    wand: stoff('wand', { ...platte, color: '#c4a68c', metalness: .30, envMapIntensity: .6 }, RISS),
    kette: stoff('kette', { ...eisen, color: '#d8cbbe', envMapIntensity: 1.5 }, RAND, GLUT + 'gl_FragColor.rgb+=diffuseColor.rgb*vec3(1.25,.92,.70);', KACHEL),
    belag: stoff('belag', { naht: 'vec2(3.,-3.)', map: T.arm_c, normalMap: T.arm_n, color: '#c9c2ba', roughness: 1, metalness: .35, envMapIntensity: .5 }, '', GLUT),
    arm: stoff('arm', { map: a.T.stein_c, normalMap: a.T.stein_n, color: '#7d6c5e', roughness: .85, metalness: .08, envMapIntensity: .4 }, 'diffuseColor.rgb*=mix(.7,1.2,texture2D(uM,vW.xz*.11+vW.y*.05).g);', GLUT),
    hammer: stoff('hammer', { ...platte, transparent: true }, 'diffuseColor.a*=clamp(uFest,0.,1.)*smoothstep(5.,13.,distance(vW,cameraPosition));' + RISS, '{ float hg=smoothstep(2.1,.1,vP.y+(texture2D(uM,vP.xz*.09+vP.y*.1).g-.5)*1.4); gl_FragColor.rgb+=mix(vec3(1.1,.10,.008),vec3(4.2,1.45,.24),hg*hg)*hg; }'), // unten glühende Schlagfläche
    band: stoff('band', { ...platte, transparent: true }, 'diffuseColor.a*=clamp(uFest,0.,1.)*smoothstep(5.,13.,distance(vW,cameraPosition));' + RISS),
    holz: stoff('holz', { kachel: 'holz', transparent: true, color: '#b08a62', roughness: .95, metalness: 0, envMapIntensity: .3 }, 'diffuseColor.a*=clamp(uFest,0.,1.)*smoothstep(5.,13.,distance(vW,cameraPosition)); diffuseColor.rgb*=(1.-.6*vK.g)*(1.+.5*vK.r);', '', KACHEL),
    stern: stoff('stern', { ...eisen, color: '#6d6f78', roughness: .7, metalness: .5 }, RAND, 'gl_FragColor.rgb+=(vec3(3.2,.8,.12)*uZ.z*.6+vec3(2.4,1.5,.65)*uZ.w*(.85+.15*sin(uT*5.)))*mix(.35,1.,texture2D(uM,vP.xz*.3+vP.y*.2).g);', KACHEL),
  };
  for (const [m, k, e] of [[M.kette, .30, .13], [M.holz, .16, .1], [M.stern, .42, .11]]) { const p = m.onBeforeCompile; m.onBeforeCompile = s => { p(s); s.uniforms.kS = { value: k }; s.uniforms.kF = { value: e }; if (m === M.kette) s.vertexShader = s.vertexShader.replace('vK=color;', 'vK=color; tief=.3;').replace('varying vec3 vP,', 'float tief=1.; varying vec3 vP,').replace('vW=(modelMatrix*q).xyz;', 'vW=(modelMatrix*q).xyz; vW.y*=tief;'); }; }
  const netz = (g, m, ziel, wirft = true) => { const n = new THREE.Mesh(merke(g), m); n.castShadow = wirft; n.receiveShadow = true; ziel.add(n); return n; };

  // ---------- Vorhandene Mitte ausblenden, Arme grau ----------
  const WEG = /^(Wasser|Gras|Banner|Muldenlicht|Baluster|Pfeiler|Laterne|Stein)/, BLEIBT = /^(Schale|FeuerBlau)$/, mat = new THREE.Matrix4(), aussen = (x, z) => Math.max(Math.abs(x + z), Math.abs(x - z)) * Math.SQRT1_2 > 18.2, mulden = [];
  for (const m of [...a.dreh.children]) { if (m === dreh) continue;
    if (!m.isInstancedMesh) { if (m.renderOrder === 2 && m.rotation.y) m.material = M.belag; else m.visible = false; continue; }
    if (m.name === 'Muldenlicht') { for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); mulden.push([mat.elements[12], mat.elements[13], mat.elements[14]]); } continue; }
    if (WEG.test(m.name)) { m.visible = false; continue; }
    let n = 0; for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); if (aussen(mat.elements[12], mat.elements[14])) m.setMatrixAt(n++, mat); } m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; if (n) m.computeBoundingSphere(); if (!BLEIBT.test(m.name)) m.material = M.arm; }
  for (const m of a.fest.children) { if (!m.isInstancedMesh) continue; let n = 0; for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); if (Math.hypot(mat.elements[12], mat.elements[14]) > 30) m.setMatrixAt(n++, mat); } if (n < m.count) { m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; if (n) m.computeBoundingSphere(); } } // Felssockel unter der alten Scheibe
  for (let i = a.FEUER.length; i--;) { const f = a.FEUER[i]; if (f.p === a.dreh) { if (f.art === 2) a.FEUER.splice(i, 1); else if (!aussen(f.l.x, f.l.z)) f.l.y = -60; } }
  // Dunst nur noch außerhalb der Schlucht, damit die Schlacke frei liegt
  { const s = new THREE.Shape([[-210, -210], [210, -210], [210, 210], [-210, 210]].map(q => new THREE.Vector2(...q))); s.holes.push(new THREE.Path([[-66, -66], [-66, 66], [66, 66], [66, -66]].map(q => new THREE.Vector2(...q)))); const g = merke(new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2)); for (const m of a.welt.children) if (m.geometry?.type === 'PlaneGeometry' && m.geometry.parameters?.width === 420) m.geometry = g; }
  a.sky.groundColor.setRGB(.46, .20, .09); const quelle = a.welt.children.find(m => m.isPointLight && m.position.x === 0 && m.position.z === 0); // Licht der alten Quelle leuchtet jetzt für das Sterneisen
  if (quelle) { quelle.color.set('#ffb765'); quelle.position.y = 3; quelle.distance = 16; }

  // ---------- Amboss (dreht mit den Brücken): quadratische Bahn, Horn, Breitende, Taille, Fuß ----------
  const B = MASS.bahn, top = netz(new THREE.PlaneGeometry(2 * B, 2 * B).rotateX(-Math.PI / 2), M.bahn, dreh, false); top.renderOrder = 2;
  for (const n of ['koerper', 'horn', 'ende']) netz(N[n], M.eisen, dreh); // Horn und Breitende liegen tiefer und sind dunkler als die Bahn, damit sie niemand für einen Weg hält
  { const g = N.bord, n = merke(new THREE.InstancedMesh(merke(g), M.eisen, 4)); for (let i = 0; i < 4; i++) n.setMatrixAt(i, mat.makeRotationY(i * Math.PI / 2).multiply(new THREE.Matrix4().makeTranslation(B - .25, -.03, 0))); n.castShadow = n.receiveShadow = true; dreh.add(n); } // Bordkante: hier endet der Kampfplatz
  for (const [x, y, z] of mulden) { const k = netz(N.sockel, M.eisen, a.dreh); k.position.set(x, y - 1.44, z); k.name = 'amboss-sockel'; }
  netz(N.stern, M.stern, dreh);

  // ---------- Schlackesee ----------
  // dicke Schollen (R = Höhe) mit weichem Glutschein dazwischen (G); zieht langsam, die Spalten liegen tiefer als die Kruste, heiße Luft flimmert
  const see = new THREE.Mesh(merke(new THREE.PlaneGeometry(132, 132).rotateX(-Math.PI / 2)), merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, kS: { value: T.schlacke }, uL: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() }, ...U }, vertexShader: 'varying vec2 p; varying vec3 c; void main(){ vec4 w=modelMatrix*vec4(position,1.); p=w.xz; c=cameraPosition-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 p; varying vec3 c; uniform float uT; uniform vec4 uZ; uniform vec3 uL; uniform sampler2D uM,kS; void main(){ vec3 V=normalize(c); vec2 q=p/46.+vec2(uT*.00045,uT*.0003)+.0011*vec2(sin(p.y*1.3+uT*2.1),sin(p.x*1.5-uT*1.8)); vec2 z=V.xz/max(V.y,.3)/46.*2.1; float h=texture2D(kS,q).r; h=texture2D(kS,q-z*(1.-h)*.6).r; q-=z*(1.-h);
      vec3 s=texture2D(kS,q).rgb; vec2 e=vec2(.0022,0.); vec3 n=normalize(vec3(s.r-texture2D(kS,q+e.xy).r,.065,s.r-texture2D(kS,q+e.yx).r)); float m=texture2D(uM,p*.013+vec2(uT*.0015,-uT*.001)).g, r=length(p);
      vec3 k=mix(vec3(.008,.006,.006),vec3(.085,.066,.055),s.r*s.r)*clamp(1.+(s.b-.49)*5.,.25,2.2)*(.16+1.5*max(dot(n,uL),0.)); float w=exp(-uZ.y*.9)*smoothstep(9.,0.,abs(r-12.-uZ.y*22.)), g=clamp(s.g*mix(.62,1.25,smoothstep(.34,.64,m+.05*sin(uT*.5+p.x*.1)))+w*.45*s.g,0.,1.4);
      float gw=textureLod(kS,q,5.).g*mix(.5,1.2,smoothstep(.34,.64,m)); k+=vec3(.34,.060,.010)*gw*(.4+1.2*max(1.-n.y,0.)+.4*s.b); k+=vec3(.50,.045,.004)*smoothstep(.04,.55,g)*(.5+.5*s.b)+vec3(1.55,.36,.030)*smoothstep(.42,.88,g)+vec3(1.9,1.10,.26)*smoothstep(.86,1.15,g+.12*(s.b-.5)); gl_FragColor=vec4(k,1.); }` })));
  see.position.y = MASS.see; see.renderOrder = 3; welt.add(see);

  // ---------- Hammer: Kopf mit der Bahn nach unten, Stiel nach Norden aus dem Bild; schwingt um das ferne Stielende ----------
  const hammer = new THREE.Group(), stiel = new THREE.Group(); hammer.visible = false; welt.add(hammer); hammer.add(stiel); netz(N.hammer, M.hammer, hammer, false); // Kopf flach, Stiel schräg nach hinten oben: verdeckt so wenig wie möglich; ohne eigenen Schatten, den malt die Bahn
  stiel.position.set(0, 10, -.6); stiel.rotation.x = -2.45; netz(N.stiel, M.holz, stiel, false); netz(N.band, M.band, stiel, false);

  // ---------- Gesprengte Riesenketten: hängen von den Klippen in die Schlacke, das letzte Glied ist offen gerissen ----------
  { const Q = new THREE.Quaternion(), QX = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), L = [], ab = new THREE.Vector3(), nach = new THREE.Vector3(), V = (...v) => new THREE.Vector3(...v);
    for (const [von, bis, durch, s, w] of KETTEN) { const c = new THREE.CatmullRomCurve3([V(...von), V((von[0] + bis[0]) / 2, (von[1] + bis[1]) / 2 - durch, (von[2] + bis[2]) / 2), V(...bis)]), n = Math.max(2, Math.floor(c.getLength() / (2.05 * s))); // Teilung = Länge innen
      for (let i = 0; i < n; i++) { c.getPointAt((i + .5) / n, ab); c.getTangentAt((i + .5) / n, nach); Q.setFromUnitVectors(X, nach).multiply(QX.setFromAxisAngle(X, w + i * Math.PI / 2 + Math.sin(i * 7.1) * .22)); L.push(new THREE.Matrix4().compose(ab, Q, V(s, s, s))); } }
    const n = merke(new THREE.InstancedMesh(N.glied, M.kette, L.length)); L.forEach((m, i) => n.setMatrixAt(i, m)); n.castShadow = n.receiveShadow = true; n.name = 'amboss-kette'; n.computeBoundingSphere(); welt.add(n); }

  // ---------- Wehrgang der Greentusk statt der alten Geländer (dreht mit), Schmiedefestungen an drei Klippen ----------
  const viele = (g, m, L, ziel, name) => { const n = merke(new THREE.InstancedMesh(g, m, L.length)); L.forEach((q, i) => n.setMatrixAt(i, q)); n.castShadow = n.receiveShadow = true; n.name = name; n.computeBoundingSphere(); ziel.add(n); return n; };
  const lage = (w, x, y, z, eigen = 0, k = 1) => new THREE.Matrix4().makeRotationY(w).multiply(new THREE.Matrix4().makeTranslation(x, y, z)).multiply(new THREE.Matrix4().makeRotationY(eigen)).multiply(new THREE.Matrix4().makeScale(1, 1, k));
  { const A = [], TU = [], HA = []; for (let k = 0; k < 4; k++) for (const s of [-1, 1]) { const w = Math.PI / 4 + k * Math.PI / 2; A.push(lage(w, 0, 0, s * 5.85)); [24, 31.4, 38.8, 44.6].forEach((x, i) => { TU.push(lage(w, x, 0, s * 5.85)); if (i % 2) HA.push(lage(w, x, 0, s * 5.85)); }); }
    viele(N.wehr, M.wand, A, a.dreh, 'amboss-wehr'); viele(N.turm, M.wand, TU, a.dreh, 'amboss-turm'); viele(N.hauer, M.eisen, HA, a.dreh, 'amboss-hauer'); }
  const FEST = [Math.PI, -Math.PI / 2, Math.PI / 2].map(w => lage(w, 0, 0, 48.4, Math.PI, .78)); viele(N.festung, M.wand, FEST, welt, 'amboss-festung');
  { const g = merke(new THREE.PlaneGeometry(6.3, 6.3)), m = merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, ...U }, vertexShader: 'varying vec2 p; void main(){ p=uv; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.); }',
      fragmentShader: 'varying vec2 p; uniform float uT; uniform sampler2D uM; void main(){ float n=texture2D(uM,p*vec2(.22,.16)-vec2(0.,uT*.05)).g; float k=(1.15-p.y*.75)*(.35+1.3*n); gl_FragColor=vec4(mix(vec3(.5,.05,.004),vec3(3.4,1.15,.17),clamp(k*k,0.,1.))*(.4+k),1.); }' })), n = merke(new THREE.InstancedMesh(g, m, 3)); FEST.forEach((q, i) => n.setMatrixAt(i, q.clone().multiply(new THREE.Matrix4().makeTranslation(0, -2.1, .9)))); n.computeBoundingSphere(); n.name = 'amboss-esse'; welt.add(n); }
  const SCHLOTE = FEST.flatMap(q => [[-5.1, 9.1, -1.3], [-1, 7.8, -1.9], [4.9, 10.1, -1.4]].map(v => new THREE.Vector3(...v).applyMatrix4(q)));

  // ---------- Funken und Staub ----------
  const zufall = (n, ecken) => { const g = merke(new THREE.InstancedBufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(ecken, 3)); g.setIndex([0, 1, 2, 2, 1, 3]); g.instanceCount = n; let s = 9; const r = new Float32Array(n * 4); for (let i = 0; i < r.length; i++) r[i] = (s = s * 16807 % 2147483647) / 2147483647; g.setAttribute('z', new THREE.InstancedBufferAttribute(r, 4)); return g; }, QUAD = [-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0];
  const effekt = (n, vs, fs, o) => { const m = new THREE.Mesh(zufall(n, QUAD), merke(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: a.U.t, ...U }, vertexShader: 'attribute vec4 z; varying vec2 v; varying float l,y; flat varying float s1; uniform vec4 uZ; uniform float uT; void main(){ v=position.xy; vec3 q; float s=0.; float t=uZ.y; float w=z.x*6.2832; s1=z.y*7.; ' + vs + '}', fragmentShader: 'varying vec2 v; varying float l,y; flat varying float s1; uniform sampler2D uM; uniform float uT; void main(){ ' + fs + ' }', ...o }))); m.frustumCulled = false; m.visible = false; m.renderOrder = 6; welt.add(m); return m; };
  const funken = effekt(lite ? 90 : 260, `float d=.45+z.y*z.y*1.9, c=clamp(t/d,0.,1.), n=floor(z.x*13.), h1=fract(sin(n*12.99)*437.5), h2=fract(sin(n*78.23)*137.3), h3=fract(sin(n*39.35)*913.1); w=h1*6.2832; float a=w+(z.w-.5)*mix(.5,2.6,h2)+(z.y-.5)*.8, k=z.z*z.z*mix(.6,1.5,h3);
    vec3 o=vec3(cos(w),0.,sin(w))*(6.+h2*6.)+vec3(z.w-.5,0.,z.y-.5)*3., g=vec3(cos(a),0.,sin(a))*(3.+k*24.); float u=4.+fract(z.w*7.3+z.z*3.1)*15.*mix(.5,1.2,h2), T=u/13., f_=max(t-T,0.); vec3 g2=vec3(cos(a+(z.y-.5)*2.2),0.,sin(a+(z.y-.5)*2.2))*length(g)*.45; // Büschel aus einzelnen Stellen; prallen einmal ab
    q=o+g*min(t,T)+g2*f_; float vy=t<T?u-26.*t:u*.42-26.*f_; q.y=.12+max(t<T?u*t-13.*t*t:u*.42*f_-13.*f_*f_,0.); vec3 b=(t<T?g:g2)+vec3(0.,vy,0.); l=1.-c; y=q.y; vec4 A=viewMatrix*vec4(q,1.), B=viewMatrix*vec4(q-b*(.022+.055*z.y*z.w),1.); vec2 e=normalize(A.xy-B.xy+1e-4), f=vec2(-e.y,e.x); vec4 p=mix(B,A,v.y*.5+.5); p.xy+=f*v.x*(.055+.07*z.w*z.w)*(.15+.85*(v.y*.5+.5))*step(.001,l); gl_Position=projectionMatrix*p;`,
    'gl_FragColor=vec4(vec3(6.,2.3,.45)*l*l*(1.-v.x*v.x),1.);', { blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  const staub = effekt(lite ? 14 : 34, `float d=1.5+z.y*1.1, c=clamp(t/d,0.,1.), r=10.5+(1.-exp(-t*2.6))*(6.+z.z*9.); q=vec3(cos(w)*r,1.2+c*2.6+z.w*1.2,sin(w)*r); s=2.4+c*4.6*(.6+z.z*.6); l=(1.-c)*smoothstep(0.,.06,t); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s; y=q.y+position.y*s*.64; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.30+vec2(l*.25,s1)).g; float k=smoothstep(1.,.2,r+(n-.5)*2.2)*l*.58*smoothstep(1.,.75,r)*smoothstep(-.3,1.8,y); if(k<.004) discard; gl_FragColor=vec4(mix(vec3(.20,.155,.115),vec3(.52,.40,.28),n),k);', {});

  // Rauchfahnen aus der Schlacke, vor allem an den Wänden der vier Schluchten; laufen immer, darum wenige und weich
  const rauch = effekt(lite ? 8 : 22, `float d=9.+z.y*7., c=fract(uT/d+z.w); float f=floor(z.x*4.)*1.5708, r=27.+z.z*15., q_=(z.y-.5)*24.; q=vec3(cos(f)*r-sin(f)*q_,-12.+c*(12.+z.w*6.),sin(f)*r+cos(f)*q_); s=3.2+c*5.5; l=smoothstep(0.,.22,c)*smoothstep(1.,.45,c); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s*vec2(1.,1.25); y=c; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.17+vec2(s1,s1*.7-uT*.018)).g, m=texture2D(uM,v*.42+vec2(-s1,s1-uT*.035)).g; float k=smoothstep(1.,.1,r+(n-.5)*2.4)*smoothstep(1.,.6,r)*l*(.45+.75*m)*.55; if(k<.004) discard; gl_FragColor=vec4(mix(vec3(.34,.13,.045),mix(vec3(.060,.046,.037),vec3(.120,.076,.050),n),smoothstep(.0,.4,y)),k);', {}); rauch.visible = true; rauch.renderOrder = 5;
  const schlot = effekt(lite ? 18 : 54, `vec3 S[9]=vec3[9](${SCHLOTE.map(v => `vec3(${v.toArray().map(x => x.toFixed(2)).join()})`).join()}); float d=5.+z.y*2., c=fract(uT/d+z.w); q=S[int(z.x*8.999)]+vec3(c*c*7.+sin(uT*.4+z.w*9.)*c,c*9.,-c*2.); s=.75+c*3.2; l=smoothstep(0.,.08,c)*smoothstep(1.,.3,c); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s; y=c; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.20+vec2(s1,s1*.6-uT*.03)).g; float k=smoothstep(1.,.15,r+(n-.5)*2.2)*smoothstep(1.,.7,r)*l*.85; if(k<.004) discard; gl_FragColor=vec4(mix(mix(vec3(.55,.16,.03),vec3(.030,.026,.024),smoothstep(0.,.10,y)),vec3(.115,.098,.085),n*smoothstep(.1,.9,y)),k);', {}); schlot.visible = true;

  heiss(a); // zuletzt, damit auch die eigenen Stoffe den heißen Dunst bekommen

  // ---------- je Bild ----------
  let t = 0, stern = 0; const teile = { see: true, hammer: true, staub: true, funken: true, schatten: true, rauch: true };
  function update(sim, dt) {
    const H = sim?.hammer; if (!H) return; const st = sim.time; t = dt ? clamp(t + dt, st - .05, st + .05) : st; const z = U.uZ.value, seit = H.fiel === undefined ? 99 : Math.max(0, t - H.fiel), bis = H.phase === 'warnung' ? Math.max(0, H.schlag - t) : 99;
    see.visible = teile.see; z.x = teile.schatten && bis < 90 ? clamp(1 - bis / H.R.warnung, .002, 1) : 0; z.y = Math.min(99, seit); // Schatten bis zum Aufprall
    const ziel = H.phase === 'glut' ? 1 : 0; stern += clamp(ziel - stern, -dt * 1.6, dt * 1.2); if (!dt) stern = ziel; z.w = stern; if (quelle) quelle.intensity = 60 * stern; z.z = seit < 90 ? Math.max(Math.exp(-seit * .35), H.phase === 'glut' ? .55 : 0, stern * .55) : 0;
    // Hammer: kommt schräg von hinten oben, trifft genau bei sim.hammer.schlag, wird sofort durchscheinend und ist nach unter einer Sekunde weg
    let w = -1; if (bis < MASS.fall) w = 1 - (1 - bis / MASS.fall) ** 2.2; else if (seit < MASS.liegt) w = 0; else if (seit < MASS.liegt + MASS.hebt) w = .55 * ((seit - MASS.liegt) / MASS.hebt) ** 1.7;
    hammer.visible = teile.hammer && w >= 0; if (hammer.visible) { hammer.position.set(0, 32 * w, -17 * w); hammer.rotation.x = -.8 * w; U.uFest.value = seit < 90 ? 1.001 - .60 * glatt(.03, .14, seit) - .401 * glatt(.20, MASS.liegt + MASS.hebt, seit) : 1.001; if (U.uFest.value < .01) hammer.visible = false; for (const m of [M.hammer, M.band, M.holz]) m.depthWrite = U.uFest.value > .98; }
    rauch.visible = schlot.visible = teile.rauch; funken.visible = teile.funken && seit < 2.4; staub.visible = teile.staub && seit < 2.8;
  }
  return { update, teile, U, gruppe: welt, dreh, hammer, MASS, weg() { for (const x of eigen) x.dispose?.(); U.uM.value.dispose(); for (const x of [...Object.values(T), ...Object.values(N)]) x.dispose(); } };
}
