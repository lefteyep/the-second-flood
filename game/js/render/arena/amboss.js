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
export const MASS = { bahn: 16.5, kante: 12.4, see: -12.5, block: 2.35, horn: 33, ende: 25.5, stiel: 92, fall: .50, liegt: .08, hebt: .47 };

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
export async function ladeAmboss(basis, R, lite = false) {
  const tl = new THREE.TextureLoader(), T = {}, N = {}, roh = (b, A) => new A(Uint8Array.from(atob(b), c => c.charCodeAt(0)).buffer);
  const [J] = await Promise.all([fetch(basis + 'netze.json').then(r => { if (!r.ok) throw new Error('netze.json ' + r.status); return r.json(); }), ...BILDER.map(n => tl.loadAsync(basis + n + '.webp').then(t => {
    t.colorSpace = n.endsWith('_c') ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; T[n] = kompakt(R, t); }))]);
  for (const [k, v] of Object.entries(J)) { const g = N[k] = new THREE.BufferGeometry(), q = roh(v.p, Uint16Array), p = new Float32Array(q.length); for (let i = 0; i < q.length; i++) p[i] = q[i] / 65535 * v.s + v.o[i % 3];
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(roh(v.n, Int8Array), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(roh(v.c, Uint8Array), 3, true)); g.setAttribute('kante', g.attributes.color); g.setAttribute('uv', new THREE.BufferAttribute(roh(v.u, Float32Array), 2)); g.setIndex(new THREE.BufferAttribute(roh(v.i, v.w ? Uint32Array : Uint16Array), 1)); }
  const G = await fetch(basis + 'magma.json').then(r => { if (!r.ok) throw new Error('magma.json ' + r.status); return r.json(); }), daten = new Uint8Array(await new Response(new Blob([roh(G.d, Uint8Array)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const fluss = T.magma = new THREE.DataArrayTexture(daten, G.n, G.n, G.f); fluss.minFilter = THREE.LinearMipmapLinearFilter; fluss.magFilter = THREE.LinearFilter; fluss.generateMipmaps = true; fluss.needsUpdate = true; // je Zeitpunkt: Höhe (Wurzel), Wärme, Weg der Oberfläche bis zum nächsten
  // Kruste (skripte/platten.py): je Zeitpunkt ein graues Bild, oben Glut (Wurzel), unten Relief; hier zu einer Bildreihe mit zwei Kanälen gepackt
  const kb = await fetch(basis + 'kruste.bin').then(r => { if (!r.ok) throw new Error('kruste.bin ' + r.status); return r.arrayBuffer(); }), kl = new DataView(kb).getUint32(0, true), Q = JSON.parse(new TextDecoder().decode(new Uint8Array(kb, 4, kl))), m = lite ? Q.m / 2 : Q.m, dicht = R.extensions.has('EXT_texture_compression_rgtc'), kd = dicht ? null : new Uint8Array(m * m * 2 * Q.f), stufen = [], cv = document.createElement('canvas'); cv.width = m; cv.height = 2 * m;
  const cx = cv.getContext('2d', { willReadFrequently: true }); let ko = 4 + kl; for (let f = 0; f < Q.f; f++) { const b = await createImageBitmap(new Blob([new Uint8Array(kb, ko, Q.n[f])], { type: 'image/webp' }), { colorSpaceConversion: 'none' }); ko += Q.n[f]; cx.drawImage(b, 0, 0, m, 2 * m); b.close(); const d = cx.getImageData(0, 0, m, 2 * m).data, n = m * m; if (dicht) dichtPacken(d, m, f, Q.f, stufen); else for (let i = 0, o = f * n * 2; i < n; i++, o += 2) { kd[o] = d[i * 4]; kd[o + 1] = d[(i + n) * 4]; } }
  const kruste = T.kruste = dicht ? new THREE.CompressedArrayTexture(stufen, m, m, Q.f, THREE.RED_GREEN_RGTC2_Format, THREE.UnsignedByteType) : new THREE.DataArrayTexture(kd, m, m, Q.f); if (!dicht) { kruste.format = THREE.RGFormat; kruste.generateMipmaps = true; kruste.unpackAlignment = 1; }
  kruste.minFilter = THREE.LinearMipmapLinearFilter; kruste.magFilter = THREE.LinearFilter; kruste.anisotropy = 4; kruste.needsUpdate = true; kruste.onUpdate = () => { if (dicht) for (const s of stufen) s.data = null; else kruste.image.data = null; };
  return { T, N, G: { ...G, d: null, g: roh(G.g, Uint8Array), kl: Q.l, km: m } };
}

/** Packt ein Krustenbild (oben Glut, unten Relief) samt kleinerer Stufen in Blöcke für die Grafikkarte (RGTC, 1 statt 2 Byte je Bildpunkt) */
function dichtPacken(d, m, f, F, stufen) {
  let a = new Uint8Array(m * m), b = new Uint8Array(m * m); for (let i = 0, n = m * m; i < n; i++) { a[i] = d[i * 4]; b[i] = d[(i + n) * 4]; }
  for (let w = m, l = 0; w >= 3; l++) {
    const B = Math.ceil(w / 4), S = stufen[l] ||= { data: new Uint8Array(B * B * 16 * F), width: w, height: w }, z = S.data; let o = f * B * B * 16;
    for (let y = 0; y < B; y++) for (let x = 0; x < B; x++) for (const q of [a, b]) {
      let hi = 0, lo = 255; for (let j = 0; j < 4; j++) { const r = Math.min(y * 4 + j, w - 1) * w; for (let i = 0; i < 4; i++) { const v = q[r + Math.min(x * 4 + i, w - 1)]; if (v > hi) hi = v; if (v < lo) lo = v; } }
      z[o] = hi; z[o + 1] = lo; if (hi > lo) { const s = 7 / (hi - lo); for (let h = 0; h < 2; h++) { let bits = 0; for (let k = 0; k < 8; k++) { const v = q[Math.min(y * 4 + h * 2 + (k >> 2), w - 1) * w + Math.min(x * 4 + (k & 3), w - 1)], g = ((hi - v) * s + .5) | 0; bits |= (g === 0 ? 0 : g === 7 ? 1 : g + 1) << (k * 3); } const p = o + 2 + h * 3; z[p] = bits; z[p + 1] = bits >> 8; z[p + 2] = bits >> 16; } }
      o += 8; }
    const h = w >> 1; if (h < 3) break; const halb = q => { const n = new Uint8Array(h * h); for (let y = 0; y < h; y++) for (let x = 0; x < h; x++) { const i = y * 2 * w + x * 2; n[y * h + x] = (q[i] + q[i + 1] + q[i + w] + q[i + w + 1] + 2) >> 2; } return n; }; a = halb(a); b = halb(b); w = h; }
}

/** Heiße Luft statt blauem Dunst: tauscht in allen Stoffen der Arena die vier Dunstfarben und lässt Rauchfahnen an den Wänden aufsteigen */
const HEISS = { '#33424d': '#4a3325', '#141f28': '#1d120c', '#7b909c': '#a07a58', '#8b9ba0': '#8a6d52' };
function heiss(a, uM) {
  const f = c => `vec3(${new THREE.Color(c).toArray().map(v => v.toFixed(4)).join()})`, tausch = Object.entries(HEISS).map(([k, v]) => [f(k), f(v)]), fertig = new Set();
  a.root.traverse(o => { for (const m of [o.material].flat()) if (m?.onBeforeCompile && !fertig.has(m)) { fertig.add(m); const p = m.onBeforeCompile, k = m.customProgramCacheKey?.bind(m); let da = false;
    m.onBeforeCompile = (s, R) => { p.call(m, s, R); for (const [x, y] of tausch) if (s.fragmentShader.includes(x)) { da = true; s.fragmentShader = s.fragmentShader.replaceAll(x, y); }
      if (da) s.fragmentShader = s.fragmentShader.replace('gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,f);', 'gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,f); ' + SCHWADEN).replace('void main() {', (s.uniforms.uM ? '' : 'uniform sampler2D uM;\n') + 'void main() {'); if (da) s.uniforms.uM ||= uM; };
    m.customProgramCacheKey = () => 'heiss|' + (k ? k() : p.toString()); m.needsUpdate = true; } });
}
// nur unter Bodenhöhe und innerhalb der Schlucht: Glutschein von unten, darüber braune Fahnen, die nach oben ziehen
const SCHWADEN = `if(vW.y<-.6&&max(abs(vW.x),abs(vW.z))<66.){ float t_=-vW.y; vec2 u_=vec2(vW.x+vW.z,vW.y); float q_=texture2D(uM,u_*vec2(.016,.011)-vec2(0.,uT*.029)).g, z_=texture2D(uM,u_*vec2(.055,.020)+vec2(q_*.36,-uT*.062)).g; float a_=smoothstep(.40,.72,q_*.62+z_*.38)*smoothstep(2.2,7.,t_); gl_FragColor.rgb+=gl_FragColor.rgb*vec3(1.6,.48,.10)*smoothstep(3.,13.,t_)*1.5; gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(vec3(.17,.115,.078),vec3(.42,.17,.05),smoothstep(5.,13.,t_)),a_*.62); }`;

export function createAmboss(a, { lite = false, daten } = {}) {
  const { T, N, G } = daten;
  const U = { uFest: { value: 1 }, uZ: { value: new THREE.Vector4(0, 99, 0, 0) }, uM: { value: muster() }, uStrom: { value: T.magma }, uKr: { value: T.kruste }, uSo: { value: new THREE.Vector2() } }, welt = new THREE.Group(), dreh = new THREE.Group(), eigen = []; // uFest: Deckkraft des Hammers; uZ: Schatten 0..1, Sekunden seit dem Schlag, Hitze 0..1, Sterneisen 0..1; uSo: Versatz des Magmaschattens
  welt.name = 'amboss'; dreh.name = 'amboss-dreh'; a.welt.add(welt); a.dreh.add(dreh); dreh.rotation.y = Math.PI / 2; // Horn zeigt zu Beginn nach Westen
  const merke = x => (eigen.push(x), x);
  // ---------- Stoffe ----------
  const KOPF = 'varying vec3 vP; uniform float uFest; uniform vec4 uZ; uniform sampler2D uM; uniform highp sampler2DArray uStrom, uKr; uniform vec2 uSo;\n';
  // Gemalte Kachel ohne Naht auf jede Form: die zwei stärksten Achsen der Fläche werden gemischt. vK = gebacken: R blanke Kante, G Kehle, B Höhe
  const KACHEL = `varying vec3 vO,vK; uniform sampler2D kC,kN; float kR=1.; vec3 kW; vec2 kG,kA; uniform float kS,kF;
    void kachelLage(out vec2 a,out vec2 b,out float t){ vec3 n=abs(normalize(vO)); vec3 p=vP*kS; if(n.x>n.y&&n.x>n.z){ a=p.zy; bool y=n.y>n.z; b=y?p.xz:p.xy; t=y?n.y:n.z; t/=n.x; } else if(n.y>n.z){ a=p.xz; bool x=n.x>n.z; b=x?p.zy:p.xy; t=(x?n.x:n.z)/n.y; } else { a=p.xy; bool x=n.x>n.y; b=x?p.zy:p.xz; t=(x?n.x:n.y)/n.z; } t=smoothstep(.55,1.,t)*.5; }
    void kacheln(){ vec2 a,b; float t; kachelLage(a,b,t); kA=a/kS; vec2 ax=dFdx(vP.xy+vP.zz*.7)*kS, ay=dFdy(vP.xy+vP.zz*.7)*kS; kW=textureGrad(kC,a,ax,ay).rgb; vec3 g=textureGrad(kN,a,ax,ay).rgb; kG=g.xy*2.-1.; kR=g.b*1.25; }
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
  const RISS = 'float ml_=dot(diffuseColor.rgb,vec3(.33)), ka=smoothstep(.42,.95,vK.r); { float ab=ka*smoothstep(.05,.17,ml_); diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,.72,ka),diffuseColor.rgb*1.5+vec3(.085,.074,.060),ab*.8); } diffuseColor.rgb*=1.-.45*smoothstep(.15,.9,vK.g);';
  const M = {
    bahn: stoff('bahn', { naht: 'vec2(3.,-3.)', map: T.bahn_c, normalMap: T.bahn_n, roughness: .92, metalness: .55, envMapIntensity: .55 },
      '',
      `if(uZ.x>0.||uZ.y<4.||uZ.z>.01){ vec3 m1=texture2D(uM,vP.xz*.043).rgb, m2=texture2D(uM,vP.xz*.21+m1.g*.1).rgb; vec2 w=abs(vW.xz); float o=max(max(w.x,w.y),(w.x+w.y)*.7071), r=length(vW.xz), k=uZ.x, c=smoothstep(.011,.0,dot(diffuseColor.rgb,vec3(.3,.6,.1)))*1.1+smoothstep(.07,.0,m2.r)*.22*smoothstep(.45,.6,m1.g);
        float R=mix(3.,${MASS.kante.toFixed(1)},smoothstep(0.,.85,k)), s=mix(4.5,.45,k); gl_FragColor.rgb*=1.-step(.001,k)*mix(.40,.70,k)*(1.-smoothstep(R-s,R+s*.25,o)); // Schlagschatten wächst und wird scharf
        gl_FragColor.rgb+=vec3(2.6,.62,.09)*step(.001,k)*(.35+.65*k)*(smoothstep(.34,.10,abs(o-${MASS.kante.toFixed(1)}))+.22*smoothstep(1.6,.0,abs(o-${MASS.kante.toFixed(1)})))*mix(.55,1.,m2.g); // Gefahrenkante: innerhalb trifft der Hammer
        float n=smoothstep(14.,2.,r); gl_FragColor.rgb+=vec3(3.4,.85,.12)*uZ.z*c*n*.55+vec3(.80,.15,.02)*uZ.z*uZ.z*.35*smoothstep(${MASS.kante.toFixed(1)},4.,o)*mix(.4,1.,m1.g); // Hitze nach dem Schlag
        gl_FragColor.rgb+=vec3(2.2,1.0,.36)*exp(-uZ.y*4.)*pow(smoothstep(4.2,.0,abs(r-uZ.y*34.+(m1.g-.5)*7.)),2.)*mix(.35,1.,m2.g); }
      if(uZ.y<60.&&abs(vP.x)<13.&&abs(vP.z)<13.){ vec2 u=vP.xz/${G.l.toFixed(1)}+.5; float i=min(${G.k.toFixed(4)}*log(1.+uZ.y/${G.k0.toFixed(3)}),${G.f - 1}.), l=round(i), f=smoothstep(13.,8.,max(abs(vP.x),abs(vP.z))), rd=textureLod(uStrom,vec3(clamp(u+uSo,.03,.97),l),2.).r; gl_FragColor.rgb*=1.-.80*smoothstep(.015,.15,rd)*(1.-smoothstep(46.,60.,uZ.y)); u=clamp(u,.12,.88); // warmer Schein des Magmas: verwischte Wärme aus demselben Strom
        vec2 uk=clamp(vP.xz/${G.kl.toFixed(1)}+.5,.02,.98); vec3 k5=vec3(uk,l); const float lk=${Math.log2(G.km / 768).toFixed(1)}; float w=textureLod(uKr,k5,4.+lk).r*.18+textureLod(uKr,k5,5.5+lk).r*.55+textureLod(uKr,k5,7.+lk).r*.75; w=pow(w,1.25)*(1.-smoothstep(46.,60.,uZ.y)); gl_FragColor.rgb+=(diffuseColor.rgb*3.4+.006)*vec3(5.2,1.25,.16)*w*f; }`), // Druckwelle, Schein
    eisen: stoff('eisen', platte, RISS, GLUT + 'gl_FragColor.rgb+=vec3(2.4,.50,.06)*smoothstep(.030,.012,ml_*1.3)*smoothstep(-1.4,-6.,vW.y)*(.55+.25*sin(uT*1.3+vW.x));'),
    wand: stoff('wand', { ...platte, color: '#c4a68c', metalness: .30, envMapIntensity: .6 }, RISS),
    kette: stoff('kette', { ...eisen, color: '#d8cbbe', envMapIntensity: 1.5 }, RAND, GLUT + 'gl_FragColor.rgb+=diffuseColor.rgb*vec3(1.25,.92,.70);', KACHEL),
    belag: stoff('belag', { naht: 'vec2(3.,-3.)', map: T.arm_c, normalMap: T.arm_n, color: '#c9c2ba', roughness: 1, metalness: .35, envMapIntensity: .5 }, '', GLUT),
    arm: stoff('arm', { map: a.T.stein_c, normalMap: a.T.stein_n, color: '#7d6c5e', roughness: .85, metalness: .08, envMapIntensity: .4 }, 'diffuseColor.rgb*=mix(.7,1.2,texture2D(uM,vW.xz*.11+vW.y*.05).g);', GLUT),
    hammer: stoff('hammer', platte, RISS, '{ float hg=smoothstep(2.1,.1,vP.y+(texture2D(uM,vP.xz*.09+vP.y*.1).g-.5)*1.4); gl_FragColor.rgb+=mix(vec3(1.1,.10,.008),vec3(4.2,1.45,.24),hg*hg)*hg; }'), // unten glühende Schlagfläche
    band: stoff('band', platte, RISS),
    holz: stoff('holz', { kachel: 'holz', color: '#b08a62', roughness: .95, metalness: 0, envMapIntensity: .3 }, 'diffuseColor.rgb*=(1.-.6*vK.g)*(1.+.5*vK.r);', '', KACHEL),
    stern: stoff('stern', { ...eisen, color: '#6d6f78', roughness: .7, metalness: .5 }, RAND, '{ vec3 a1=texture2D(uM,vP.xz*.21+vP.y*.17).rgb, a2=texture2D(uM,vP.zx*.63+vP.y*.4).rgb; float q=clamp((uZ.z*.55+uZ.w*(.85+.10*sin(uT*2.3)))*(.45+.9*a1.g+.35*(a2.g-.5))-.30*smoothstep(.05,.4,a2.r)*(1.-a1.r),0.,1.1); gl_FragColor.rgb+=vec3(.75,.045,.003)*smoothstep(.06,.40,q)+vec3(1.55,.36,.02)*smoothstep(.34,.72,q)+vec3(1.25,.95,.17)*smoothstep(.70,1.05,q); }', KACHEL),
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
  a.root.traverse(o => { if (/^(Wasserfall|Gischt)/.test(o.name)) o.visible = false; }); // hier fließt Schlacke, kein Wasser
  // Dunst nur noch außerhalb der Schlucht, damit die Schlacke frei liegt
  { const s = new THREE.Shape([[-210, -210], [210, -210], [210, 210], [-210, 210]].map(q => new THREE.Vector2(...q))); s.holes.push(new THREE.Path([[-66, -66], [-66, 66], [66, 66], [66, -66]].map(q => new THREE.Vector2(...q)))); const g = merke(new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2)); for (const m of a.welt.children) if (m.geometry?.type === 'PlaneGeometry' && m.geometry.parameters?.width === 420) m.geometry = g; }
  a.sky.groundColor.setRGB(.46, .20, .09); const quelle = a.welt.children.find(m => m.isPointLight && m.position.x === 0 && m.position.z === 0); // Licht der alten Quelle leuchtet jetzt für das Sterneisen
  if (quelle) { quelle.color.set('#ffb765'); quelle.position.y = 3; quelle.distance = 20; quelle.castShadow = false; }

  // ---------- Amboss (dreht mit den Brücken): quadratische Bahn, Horn, Breitende, Taille, Fuß ----------
  const B = MASS.bahn, top = netz(new THREE.PlaneGeometry(2 * B, 2 * B).rotateX(-Math.PI / 2), M.bahn, dreh, false); top.renderOrder = 2;
  for (const n of ['koerper', 'horn', 'ende']) netz(N[n], M.eisen, dreh); // Horn und Breitende liegen tiefer und sind dunkler als die Bahn, damit sie niemand für einen Weg hält
  { const g = N.bord, n = merke(new THREE.InstancedMesh(merke(g), M.eisen, 4)); for (let i = 0; i < 4; i++) n.setMatrixAt(i, mat.makeRotationY(i * Math.PI / 2).multiply(new THREE.Matrix4().makeTranslation(B - .25, -.03, 0))); n.castShadow = n.receiveShadow = true; dreh.add(n); } // Bordkante: hier endet der Kampfplatz
  for (const [x, y, z] of mulden) { const k = netz(N.sockel, M.eisen, a.dreh); k.position.set(x, y - 1.44, z); k.name = 'amboss-sockel'; }
  if (mulden.length) { const g = merke(new THREE.CircleGeometry(1.0, 24).rotateX(-Math.PI / 2)), m = merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, kS: { value: T.schlacke } }, vertexShader: 'varying vec2 p,q; void main(){ p=position.xz; vec4 w=instanceMatrix*vec4(position,1.); q=w.xz; gl_Position=projectionMatrix*modelViewMatrix*w; }',
      fragmentShader: 'varying vec2 p,q; uniform float uT; uniform sampler2D kS; void main(){ vec3 s=texture2D(kS,q*.075+vec2(.31,.17)).rgb; float r=length(p), g=clamp(s.g*1.5+.22-.28*s.r*r,0.,1.)*(.85+.15*sin(uT*1.7+q.x)); vec3 k=vec3(.030,.024,.022)*(.5+1.6*s.b)*s.r+vec3(1.1,.13,.012)*g+vec3(1.9,.85,.16)*g*g*g; gl_FragColor=vec4(k*smoothstep(1.02,.80,r),1.); }' })), n = merke(new THREE.InstancedMesh(g, m, mulden.length)); // Schmiedeglut statt der alten Wasserschalen
    mulden.forEach(([x, y, z], i) => n.setMatrixAt(i, mat.makeTranslation(x, y + .03, z))); n.computeBoundingSphere(); n.name = 'amboss-glut'; a.dreh.add(n); }
  netz(N.stern, M.stern, dreh);

  // ---------- Magma: quillt nach dem Schlag über den Mittelblock ----------
  // Vorausberechnet: der zähe Strom (skripte/strom.py: Höhe, Wärme, Weg) und die Kruste darauf (skripte/platten.py: Schollen treiben, reißen auf, schieben sich übereinander; Glut und Relief). Hier läuft beides ab, zwischen zwei Zeitpunkten mit dem Strom verschoben. Nur Bild, keine Regel
  const magma = (() => { const n = lite ? 144 : 208, L = G.l, g = new THREE.PlaneGeometry(L, L, n, n).rotateX(-Math.PI / 2), P = g.attributes.position, hb = new Float32Array(P.count), D = T.magma.image.data, voll = new Uint8Array(P.count), q = (x, z) => { const i = clamp(Math.floor((x / L + .5) * G.n), 0, G.n - 1), j = clamp(Math.floor((z / L + .5) * G.n), 0, G.n - 1); return j * G.n + i; };
    const hoch = (x, z) => { const u = (x / L + .5) * G.n - .5, v = (z / L + .5) * G.n - .5, i = clamp(Math.floor(u), 0, G.n - 2), j = clamp(Math.floor(v), 0, G.n - 2), a = clamp(u - i, 0, 1), b = clamp(v - j, 0, 1), k = j * G.n + i; return ((G.g[k] * (1 - a) + G.g[k + 1] * a) * (1 - b) + (G.g[k + G.n] * (1 - a) + G.g[k + G.n + 1] * a) * b) / 255 * 2.5; };
    const nass = new Uint8Array(G.n * G.n); for (let f = 0; f < G.f; f++) for (let k = 0; k < nass.length; k++) if (D[(f * nass.length + k) * 4] > 8) nass[k] = 1;
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i); hb[i] = hoch(x, z); for (let a = -2; a < 3; a++) for (let b = -2; b < 3; b++) if (nass[q(x + a * .13, z + b * .13)]) voll[i] = 1; }
    g.setAttribute('hb', new THREE.BufferAttribute(hb, 1)); const I = g.index.array, J = []; for (let i = 0; i < I.length; i += 3) if (voll[I[i]] || voll[I[i + 1]] || voll[I[i + 2]]) J.push(I[i], I[i + 1], I[i + 2]); g.setIndex(J); g.deleteAttribute('normal'); g.deleteAttribute('uv'); merke(g);
    const KOPF_M = `precision highp sampler2DArray; uniform sampler2DArray uStrom, uKr; uniform vec4 uZ; uniform float uT; float bild(){ return clamp(${G.k.toFixed(4)}*log(1.+min(uZ.y,67.)/${G.k0.toFixed(3)}),0.,${(G.f - 1).toFixed(1)}-.001); }`;
    const m = merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, kS: { value: T.schlacke }, uL: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() }, ...U },
      vertexShader: KOPF_M + `attribute float hb; varying vec3 p,vN,c; varying vec3 b;
        float H(vec2 u,float i,float s){ float x=mix(textureLod(uStrom,vec3(u,i),0.).r,textureLod(uStrom,vec3(u,i+1.),0.).r,s); return x*x*${G.hm.toFixed(2)}*1.25+.34*sqrt(clamp((x-.10)*3.2,0.,1.)); }
        void main(){ vec2 q=position.xz, u=q/${L.toFixed(1)}+.5; float e=.13, i=floor(bild()), s=fract(bild()), h=H(u,i,s), hx=H(u+vec2(e/${L.toFixed(1)},0.),i,s)-H(u-vec2(e/${L.toFixed(1)},0.),i,s), hz=H(u+vec2(0.,e/${L.toFixed(1)}),i,s)-H(u-vec2(0.,e/${L.toFixed(1)}),i,s), T_=mix(textureLod(uStrom,vec3(u,i),0.).g,textureLod(uStrom,vec3(u,i+1.),0.).g,s);
          vec2 g=vec2(hx,hz)/(2.*e); float heiss=0., auf=0.; // Blasen: heben die Haut langsam an, platzen, sinken zurück
          for(int k=0;k<9;k++){ float f=float(k), P_=2.2+fract(f*.618)*2.4, z=uT/P_+f*.37, y=floor(z), t=fract(z); vec2 o=vec2(fract(sin(f*12.9+y*7.1)*437.5),fract(sin(f*78.2+y*3.7)*937.3)); float w=o.x*6.2832, R=.22+.34*fract(o.y*7.7); o=vec2(cos(w),sin(w))*sqrt(o.y)*4.4; vec2 d=q-o; float l=length(d)/R; if(l<1.){ float an=smoothstep(0.,.78,t)*(1.-smoothstep(.80,.93,t)), k2=1.-l*l, A=R*.42*an; auf+=A*k2*k2; g-=4.*A*k2*d/R/R; heiss=max(heiss,(1.-l*l)*smoothstep(.62,.80,t)*(1.-smoothstep(.84,1.,t))); } }
          float lebt=smoothstep(.55,.85,T_)*smoothstep(.10,.30,h), sink=1.-.35*smoothstep(46.,72.,uZ.y); auf*=lebt; h*=sink; vN=mat3(modelMatrix)*vec3(-g.x*sink,1.,-g.y*sink);
          float y=hb+h+auf+.02-.05*(1.-sink); b=vec3(heiss*lebt,max(smoothstep(.2,1.1,hb),0.),h); vec4 w=modelMatrix*vec4(q.x,y,q.y,1.); p=vec3(q.x,y,q.y); c=cameraPosition-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: KOPF_M + `varying vec3 p,vN,c; varying vec3 b; uniform vec3 uL; uniform sampler2D uM,kS;
        vec3 glut(float w){ float a=w*w; return vec3(1.,mix(.035,.46,smoothstep(.10,1.,w)),mix(.002,.085,smoothstep(.55,1.05,w)))*(a*2.8*smoothstep(.015,.20,w)); } // Farbe nach Hitze: dunkelrot, rot, orange, gelb
        void main(){ vec2 u=p.xz/${L.toFixed(1)}+.5, v=p.xz/${G.kl.toFixed(1)}+.5; float i=floor(bild()), s=fract(bild()); vec4 A=texture(uStrom,vec3(u,i)); vec2 D=(A.ba*255.-128.)/127.*${G.dm.toFixed(2)}; vec2 B=texture(uStrom,vec3(u,i+1.)).rg; float T_=mix(A.g,B.g,s); float weg=smoothstep(46.,72.,uZ.y); if(mix(A.r,B.r,s)+(texture2D(kS,p.xz*.21).r-.5)*.30*min(1.,weg*6.)<.108+.78*weg) discard; // zuletzt bröckelt die Schlacke vom Rand her weg; // sauberer Rand statt Schnitt durch das Netz
          vec2 g2=texture2D(kS,(p.xz-D*s)*.42+p.y*.2).rb, w2=(texture2D(uM,p.xz*.62).rg-.5)*.05; // feines Korn, das mitläuft; bricht die Ränder der Risse auf
          vec3 k0=vec3(v+(w2-D*s)/${G.kl.toFixed(1)},i), k1=vec3(v+(w2+D*(1.-s))/${G.kl.toFixed(1)},i+1.); vec2 a0=texture(uKr,k0).rg, a1=texture(uKr,k1).rg, K=mix(a0,a1,s), q0=a0*a0, q1=a1*a1; K.r=sqrt(sqrt(mix(q0.r*q0.r,q1.r*q1.r,s))); const vec3 e=vec3(${(1.5 / G.km).toFixed(6)},0.,0.);
          vec2 gr=mix(vec2(texture(uKr,k0+e.xyy).g,texture(uKr,k0+e.yxy).g)-a0.g,vec2(texture(uKr,k1+e.xyy).g,texture(uKr,k1+e.yxy).g)-a1.g,s);
          float W=K.r*K.r, kr=smoothstep(.27,.46,K.g+(g2.x-.5)*.10)*(1.-smoothstep(.10,.34,W)); float fl=1.-kr, m0=texture2D(uM,p.xz*.047+.2).g, rs=texture2D(kS,(p.xz-D*s)*.125+(w2.yx*1.6)).g; W=max(W,rs*rs*(smoothstep(.10,.75,T_)*(.16+.84*smoothstep(.34,.72,m0))*.36+uZ.w*b.y*(.44+.04*sin(uT*2.3))*smoothstep(.30,.60,m0+.12))*kr)+b.x*(1.-.75*kr)*smoothstep(.30,.62,g2.x+.25*b.x)*.32; W*=1.+(g2.x-.5)*.9*(1.-W)*smoothstep(.0,.6,kr); W=mix(W,W*(.68+.74*smoothstep(.10,.38,K.g+(m0-.5)*.10)),fl*.9); W*=.93+.07*sin(uT*1.7+p.x*2.1+p.z*1.3);
          vec3 N=normalize(normalize(vN)-vec3(gr.x,0.,gr.y)*mix(1.6,5.2,kr)-vec3(g2.x-.5,0.,g2.y-.5)*.45*kr), V=normalize(c), Hh=normalize(uL+V); float l=max(dot(N,uL),0.), fr=pow(1.-max(dot(N,V),0.),4.);
          float nah=mix(textureLod(uKr,k0,3.5).r,textureLod(uKr,k1,3.5).r,s), hoehl=smoothstep(.12,.62,K.g); nah*=nah;
          vec3 k=mix(vec3(.006,.0056,.0062),vec3(.026,.0235,.0225),g2.x*.6+K.g*.5)*(.10+1.75*l+.25*N.y)*mix(.35,1.,hoehl)+vec3(1.,.93,.86)*(pow(max(dot(N,Hh),0.),26.)*.036*(.3+l)+fr*.022)*(.4+.8*g2.y); // Basalt: fast schwarz, junge Haut mit silbrigem Glanz
          k=k*(1.-.85*smoothstep(.06,.35,W))+vec3(1.,.17,.018)*nah*(.10+.42*max(1.-N.y,0.))*(1.-smoothstep(.1,.5,W)); // Glut der Risse scheint auf die Flanken der Schollen
          k+=glut(clamp(W,0.,1.05)); k*=mix(.62,1.,smoothstep(.0,.22,b.z)); gl_FragColor=vec4(k,1.); }` }));
    const n_ = new THREE.Mesh(g, m); n_.frustumCulled = false; n_.renderOrder = 3; n_.visible = false; n_.name = 'amboss-magma'; dreh.add(n_); return n_; })();

  // ---------- Schlackesee ----------
  // dicke Schollen (R = Höhe) mit weichem Glutschein dazwischen (G); zieht langsam, die Spalten liegen tiefer als die Kruste, heiße Luft flimmert
  const see = new THREE.Mesh(merke(new THREE.PlaneGeometry(132, 132).rotateX(-Math.PI / 2)), merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, kS: { value: T.schlacke }, uL: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() }, ...U }, vertexShader: 'varying vec2 p; varying vec3 c; void main(){ vec4 w=modelMatrix*vec4(position,1.); p=w.xz; c=cameraPosition-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 p; varying vec3 c; uniform float uT; uniform vec4 uZ; uniform vec3 uL; uniform sampler2D uM,kS; void main(){ vec3 V=normalize(c); vec2 q=p/46.+vec2(uT*.00045,uT*.0003)+.0011*vec2(sin(p.y*1.3+uT*2.1),sin(p.x*1.5-uT*1.8)); vec2 z=V.xz/max(V.y,.3)/46.*2.1; float h=texture2D(kS,q).r; h=texture2D(kS,q-z*(1.-h)*.6).r; q-=z*(1.-h);
      vec3 s=texture2D(kS,q).rgb; vec2 e=vec2(.0022,0.); vec3 n=normalize(vec3(s.r-texture2D(kS,q+e.xy).r,.065,s.r-texture2D(kS,q+e.yx).r)); float m=texture2D(uM,p*.013+vec2(uT*.0015,-uT*.001)).g, r=length(p);
      vec3 k=mix(vec3(.008,.006,.006),vec3(.085,.066,.055),s.r*s.r)*clamp(1.+(s.b-.49)*5.,.25,2.2)*(.16+1.5*max(dot(n,uL),0.)); float w=exp(-uZ.y*.9)*smoothstep(9.,0.,abs(r-12.-uZ.y*22.)), g=clamp(s.g*mix(.62,1.25,smoothstep(.34,.64,m+.05*sin(uT*.5+p.x*.1)))+w*.45*s.g,0.,1.4);
      float gw=textureLod(kS,q,5.).g*mix(.5,1.2,smoothstep(.34,.64,m)); k+=vec3(.34,.060,.010)*gw*(.4+1.2*max(1.-n.y,0.)+.4*s.b); k+=vec3(.50,.045,.004)*smoothstep(.04,.55,g)*(.5+.5*s.b)+vec3(1.55,.36,.030)*smoothstep(.42,.88,g)+vec3(1.9,1.10,.26)*smoothstep(.86,1.15,g+.12*(s.b-.5)); gl_FragColor=vec4(k,1.); }` })));
  see.position.y = MASS.see; see.renderOrder = 3; welt.add(see);

  // ---------- Hammer: Kopf mit der Bahn nach unten, Stiel nach Norden aus dem Bild; schwingt um das ferne Stielende ----------
  const hammer = new THREE.Group(), stiel = new THREE.Group(); hammer.visible = false; welt.add(hammer); hammer.add(stiel); // Kopf flach, Stiel schräg nach hinten oben: verdeckt so wenig wie möglich; ohne eigenen Schatten, den malt die Bahn
  stiel.position.set(0, 10, -.6); stiel.rotation.x = -2.45;
  // Bis zum Aufprall deckend und als Erstes gezeichnet, so spart er den Boden dahinter. Danach dieselben Formen mit einem einfachen durchsichtigen Stoff: ein Bild, eine Lichtrechnung
  const geist = (bild, k) => merke(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { m: { value: bild }, uFest: U.uFest, k: { value: k }, uL: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() } }, vertexShader: 'varying vec2 u; varying float h; uniform vec3 uL; void main(){ float l=max(dot(normalize(mat3(modelMatrix)*normal),uL),0.); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); u=uv; h=l; }',
    fragmentShader: 'varying vec2 u; varying float h; uniform sampler2D m; uniform float uFest,k; void main(){ gl_FragColor=vec4(texture2D(m,u).rgb*(.35+1.9*h),clamp(uFest,0.,1.)*k); }' })), GP = geist(T.platte_c, 1), GH = geist(T.holz_c, .7);
  const fest = [netz(N.hammer, M.hammer, hammer, false), netz(N.stiel, M.holz, stiel, false), netz(N.band, M.band, stiel, false)], weich = [netz(N.hammer, GP, hammer, false), netz(N.stiel, GH, stiel, false)];
  for (const m of fest) m.renderOrder = -5; for (const m of weich) { m.renderOrder = 4; m.visible = false; }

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
  const staub = effekt(lite ? 12 : 24, `float d=1.5+z.y*1.1, c=clamp(t/d,0.,1.), r=10.5+(1.-exp(-t*2.6))*(6.+z.z*9.); q=vec3(cos(w)*r,1.2+c*2.6+z.w*1.2,sin(w)*r); s=2.4+c*4.6*(.6+z.z*.6); l=(1.-c)*smoothstep(0.,.06,t); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s; y=q.y+position.y*s*.64; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.30+vec2(l*.25,s1)).g; float k=smoothstep(1.,.2,r+(n-.5)*2.2)*l*.58*smoothstep(1.,.75,r)*smoothstep(-.3,1.8,y); if(k<.004) discard; gl_FragColor=vec4(mix(vec3(.20,.155,.115),vec3(.52,.40,.28),n),k);', {});

  // Rauchfahnen aus der Schlacke, vor allem an den Wänden der vier Schluchten; laufen immer, darum wenige und weich
  const rauch = effekt(lite ? 8 : 22, `float d=9.+z.y*7., c=fract(uT/d+z.w); float f=floor(z.x*4.)*1.5708, r=27.+z.z*15., q_=(z.y-.5)*24.; q=vec3(cos(f)*r-sin(f)*q_,-12.+c*(12.+z.w*6.),sin(f)*r+cos(f)*q_); s=3.2+c*5.5; l=smoothstep(0.,.22,c)*smoothstep(1.,.45,c); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s*vec2(1.,1.25); y=c; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.17+vec2(s1,s1*.7-uT*.018)).g, m=texture2D(uM,v*.42+vec2(-s1,s1-uT*.035)).g; float k=smoothstep(1.,.1,r+(n-.5)*2.4)*smoothstep(1.,.6,r)*l*(.45+.75*m)*.55; if(k<.004) discard; gl_FragColor=vec4(mix(vec3(.34,.13,.045),mix(vec3(.060,.046,.037),vec3(.120,.076,.050),n),smoothstep(.0,.4,y)),k);', {}); rauch.visible = true; rauch.renderOrder = 5;
  const schlot = effekt(lite ? 18 : 54, `vec3 S[9]=vec3[9](${SCHLOTE.map(v => `vec3(${v.toArray().map(x => x.toFixed(2)).join()})`).join()}); float d=5.+z.y*2., c=fract(uT/d+z.w); q=S[int(z.x*8.999)]+vec3(c*c*7.+sin(uT*.4+z.w*9.)*c,c*9.,-c*2.); s=.75+c*3.2; l=smoothstep(0.,.08,c)*smoothstep(1.,.3,c); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s; y=c; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.20+vec2(s1,s1*.6-uT*.03)).g; float k=smoothstep(1.,.15,r+(n-.5)*2.2)*smoothstep(1.,.7,r)*l*.85; if(k<.004) discard; gl_FragColor=vec4(mix(mix(vec3(.55,.16,.03),vec3(.030,.026,.024),smoothstep(0.,.10,y)),vec3(.115,.098,.085),n*smoothstep(.1,.9,y)),k);', {}); schlot.visible = true;

  // Rauch an den Füßen: Figuren im heißen Magma lassen kleine Wolken aufsteigen. Ringspeicher: Ort, Startzeit, Zufall
  const NF = lite ? 24 : 60, qualm = effekt(NF, `t-=z.z; float d=1.5+.6*z.w, c=clamp(t/d,0.,1.); q=vec3(z.x,.42,z.y)+vec3((z.w-.5)*.5+c*c*.5,c*1.15,(fract(z.w*7.3)-.5)*.4); s=.32+c*.62; l=t<0.||t>d?0.:smoothstep(0.,.12,c)*smoothstep(1.,.35,c); s1=z.w*7.; vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s*step(.001,l); y=c; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.16+vec2(s1,s1*.7-uT*.05)).g; float k=smoothstep(1.,.1,r+(n-.5)*2.2)*smoothstep(1.,.6,r)*l*.62; if(k<.004) discard; gl_FragColor=vec4(mix(vec3(1.1,.36,.08),mix(vec3(.13,.11,.10),vec3(.36,.31,.27),n),smoothstep(.0,.34,y)),k);', {}), QA = qualm.geometry.getAttribute('z'); QA.setUsage(THREE.DynamicDrawUsage); qualm.name = 'amboss-qualm'; QA.array.fill(99);
  let qi = 0, qt = 0, qe = 99, qu = 0; const heissAm = (x, z, seit) => { const w = dreh.rotation.y + a.dreh.rotation.y, u = x * Math.cos(w) - z * Math.sin(w), v = x * Math.sin(w) + z * Math.cos(w), i = Math.floor((u / G.l + .5) * G.n), j = Math.floor((v / G.l + .5) * G.n); if (i < 0 || j < 0 || i >= G.n || j >= G.n) return 0; const k = (Math.round(clamp(G.k * Math.log(1 + seit / G.k0), 0, G.f - 1)) * G.n * G.n + j * G.n + i) * 4, D = T.magma.image.data; return D[k] > 20 ? D[k + 1] / 255 : 0; };
  function fuesse(sim, seit, an) { if (seit < qe) { QA.array.fill(99); QA.needsUpdate = true; qt = 0; } qe = seit; qualm.visible = an && seit > .3 && seit < 34; if (!qualm.visible || seit - qt < .07) return; qt = seit; const L = sim.list, n = L.length; let neu = 0;
    for (let i = 0; i < n && neu < (lite ? 1 : 2); i++) { const u = L[qu++ % n]; if (u.dead || Math.abs(u.x) > 8 || Math.abs(u.z) > 8 || heissAm(u.x, u.z, seit) < .30) continue; QA.setXYZW(qi, u.x, u.z, seit, Math.random()); qi = (qi + 1) % NF; neu++; } if (neu) QA.needsUpdate = true; } // reihum, damit jede Figur drankommt

  heiss(a, U.uM); // zuletzt, damit auch die eigenen Stoffe den heißen Dunst bekommen

  // ---------- je Bild ----------
  const SO = a.sun.position.clone().sub(a.sun.target.position).setY(0).normalize(); // Schatten fällt von der Sonne weg: gelesen wird zur Sonne hin
  // Licht des Magmas auf Figuren und Boden: sechs Einträge in der Feuerliste der Arena, die Lichtkarte (render/lichtkraft) nimmt sie auf; k = Stärke
  const schein = [[.4, 3.9], [2.9, 4.3], [4.4, 3.8], [1.5, 4.4], [5.5, 4.4], [3.6, 2.2]].map(([w, r], i) => ({ p: dreh, l: new THREE.Vector3(Math.cos(w) * r, -60, Math.sin(w) * r), w: new THREE.Vector3(), art: 0, s: i * 2.4 + 90, k: 0 })); a.FEUER.push(...schein);
  let t = 0, stern = 0; const teile = { magma: true, see: true, hammer: true, staub: true, funken: true, schatten: true, rauch: true, qualm: true, nachbild: true };
  function update(sim, dt) {
    const H = sim?.hammer; if (!H) return; const st = sim.time; t = dt ? clamp(t + dt, st - .05, st + .05) : st; const z = U.uZ.value, seit = H.fiel === undefined ? 99 : Math.max(0, t - H.fiel), bis = H.phase === 'warnung' ? Math.max(0, H.schlag - t) : 99;
    see.visible = teile.see; magma.visible = teile.magma && seit > 0 && seit < 72; z.x = teile.schatten && bis < 90 ? clamp(1 - bis / H.R.warnung, .002, 1) : 0; z.y = Math.min(99, seit); // Schatten bis zum Aufprall
    const ziel = H.phase === 'glut' ? 1 : 0; stern += clamp(ziel - stern, -dt * 1.6, dt * 1.2); if (!dt) stern = ziel; z.w = stern; if (quelle) { const tief = seit < 60 ? glatt(0, .4, seit) * Math.exp(-Math.max(0, seit - 5) * .09) : 0; quelle.position.y = teile.magma ? 3 - 3.9 * Math.min(1, tief * 3) : 3; quelle.color.setRGB(1, .47 - .20 * Math.min(1, tief * 3), .13 - .07 * Math.min(1, tief * 3)); quelle.intensity = Math.max(60 * stern, 1100 * tief); } // Licht liegt unter dem Magma: trifft Figuren warm von unten, der Boden bekommt seinen Schein aus dem Strom
    { const k = teile.magma && seit > .1 && seit < 40 ? glatt(.1, .8, seit) * Math.exp(-Math.max(0, seit - 4) * .10) : 0; for (const f of schein) { f.k = 2.3 * k; f.l.y = k > .03 ? 1.1 : -60; } }
    z.z = seit < 90 ? Math.max(Math.exp(-seit * .35), H.phase === 'glut' ? .55 : 0, stern * .55) : 0;
    // Hammer: kommt schräg von hinten oben, trifft genau bei sim.hammer.schlag, wird sofort durchscheinend und ist nach unter einer Sekunde weg
    let w = -1; if (bis < MASS.fall) w = 1 - (1 - bis / MASS.fall) ** 2.2; else if (seit < MASS.liegt) w = 0; else if (seit < MASS.liegt + MASS.hebt) w = .55 * ((seit - MASS.liegt) / MASS.hebt) ** 1.7;
    hammer.visible = teile.hammer && w >= 0; if (hammer.visible) { hammer.position.set(0, 32 * w, -17 * w); hammer.rotation.x = -.8 * w; const da = seit < 90 && seit > .05; U.uFest.value = da ? .62 * (1 - glatt(.05, MASS.liegt + MASS.hebt, seit)) ** 1.5 : 1; for (const m of fest) m.visible = !da; for (const m of weich) m.visible = da && teile.nachbild; }
    rauch.visible = schlot.visible = teile.rauch; fuesse(sim, seit, teile.qualm && teile.magma); { const w = -(dreh.rotation.y + a.dreh.rotation.y), k = .42 / G.l, x = SO.x, y = SO.z; if (!teile.magma) U.uSo.value.set(9, 9); else U.uSo.value.set((x * Math.cos(w) + y * Math.sin(w)) * k, (-x * Math.sin(w) + y * Math.cos(w)) * k); } funken.visible = teile.funken && seit < 2.4; staub.visible = teile.staub && seit < 2.8;
  }
  /** Sparstufen in fester Reihenfolge, jede enthält die vorigen; das Magma geht zuletzt. 1 Nachbild des Hammers, 2 halber Staub, 3 Rauchfahnen, 4 ein Drittel der Funken, 5 Rauch an den Füßen, 6 Magma */
  function sparen(n = 0) { teile.nachbild = n < 1; staub.geometry.instanceCount = n < 2 ? (lite ? 12 : 24) : 12; teile.rauch = n < 3; funken.geometry.instanceCount = n < 4 && !lite ? 260 : 90; teile.qualm = n < 5; teile.magma = n < 6; return n; }
  return { update, sparen, teile, U, gruppe: welt, dreh, hammer, MASS, weg() { for (const x of eigen) x.dispose?.(); U.uM.value.dispose(); for (const x of [...Object.values(T), ...Object.values(N)]) x.dispose(); } };
}
