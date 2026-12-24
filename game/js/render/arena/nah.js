// Nahsicht: Stein, Boden und Tore halten auch aus wenigen Metern, wie die Kamera sie in den Heldenauftritten sieht.
//  1. eine gemeinsame feine Kachel (512 x 512, beim Laden gerechnet, keine Datei): Körnung und Relief auf Mauern, Felsen und Pflaster.
//     Sie hängt am Bauwerk oder an der Brücke, nicht an der Welt, und blendet mit dem Abstand aus. Weiter weg wird nicht gelesen
//  2. Tore: hinter der dunklen Fläche liegt ein gerechneter Raum mit zwei Lampen. Er verschiebt sich mit der Kamera. Kein echtes Licht
//  3. Sand der Dunefang: warmer Schimmer in der Sonne, am Korn der Kachel festgemacht, darum kein Flimmern beim Schwenken
// Aus: ?ohnenah, bei niedriger Grafik immer. Zum Vergleichen im laufenden Bild: view.arena.raw.U.nah.value = 0
import * as THREE from 'three';
export const AN = typeof location === 'undefined' || !/[?&]ohnenah\b/.test(location.search);
export const uNah = { value: 1 }, uKachel = { value: null };
const N = 512;

/** RG = Neigung, B = Helligkeit um 1/2, A = blanke Sandkörner. Nahtlos */
export function kachel() {
  if (uKachel.value) return uKachel.value;
  let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, h = new Float32Array(N * N), t = new Float32Array(N * N);
  const lage = (z, a, ziel) => { const g = Float32Array.from({ length: z * z }, () => rnd() * 2 - 1), k = N / z, X = new Int32Array(N), F = new Float32Array(N); for (let i = 0; i < N; i++) { X[i] = i / k | 0; const f = i / k - X[i]; F[i] = f * f * (3 - 2 * f); }
    for (let y = 0; y < N; y++) { const o = X[y] * z, u = (X[y] + 1) % z * z, fy = F[y]; for (let x = 0; x < N; x++) { const p = X[x], q = (p + 1) % z, fx = F[x], m = g[o + p] + (g[o + q] - g[o + p]) * fx, n = g[u + p] + (g[u + q] - g[u + p]) * fx; ziel[y * N + x] += a * (m + (n - m) * fy); } } };
  for (const [z, a] of [[8, .55], [16, .50], [32, .42], [64, .34], [128, .24], [256, .13]]) lage(z, a, h);
  for (const [z, a] of [[8, .5], [32, .35], [128, .35], [256, .3]]) lage(z, a, t);
  const tupfen = (x0, y0, r, f) => { for (let y = -Math.ceil(r); y <= r; y++) for (let x = -Math.ceil(r); x <= r; x++) { const d = Math.hypot(x, y) / r; if (d < 1) f((y0 + y & N - 1) * N + (x0 + x & N - 1), 1 - d * d); } };
  for (let i = 0; i < 420; i++) { const r = 1.5 + rnd() ** 3 * 7; tupfen(rnd() * N | 0, rnd() * N | 0, r, (k, w) => { h[k] -= w * (.35 + r * .07); t[k] -= w * .55; }); }                                  // Poren
  for (let i = 0; i < 15; i++) { let x = rnd() * N, y = rnd() * N, w = rnd() * 6.283; for (let j = 0, n = 50 + rnd() * 130; j < n; j++) { w += (rnd() - .5) * .55; x += Math.cos(w); y += Math.sin(w); tupfen(x & N - 1, y & N - 1, 1.7, (k, v) => { h[k] -= v * .16; t[k] -= v * .16; }); } }   // Haarrisse
  const korn = new Float32Array(N * N); for (let i = 0; i < 5200; i++) { const g = .4 + rnd() * .6; tupfen(rnd() * N | 0, rnd() * N | 0, 1.6, (k, w) => { korn[k] = Math.max(korn[k], w * g); }); }
  const d = new Uint8Array(N * N * 4), b = v => Math.max(0, Math.min(255, Math.round(v)));
  for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) { const l = y * N, o = i * 4; d[o] = b(127.5 + (h[l + (x + 1 & N - 1)] - h[l + (x - 1 & N - 1)]) * 110); d[o + 1] = b(127.5 + (h[(y + 1 & N - 1) * N + x] - h[(y - 1 & N - 1) * N + x]) * 110); d[o + 2] = b(127.5 + (t[i] * .6 + h[i] * .4) * 95); d[o + 3] = b(korn[i] * 255); }
  const q = new THREE.DataTexture(d, N, N); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.minFilter = THREE.LinearMipmapLinearFilter; q.magFilter = THREE.LinearFilter; q.generateMipmaps = true; q.anisotropy = 4; q.needsUpdate = true; return uKachel.value = q;
}

// Bildfelder der Kasernenbilder in Bildpunkten: x, y, Breite, Höhe, Stärke der Körnung. Dieselben Zahlen wie INSEL in modelle/*-kaserne/skripte/tex.py
// tor: Kasten des Tors im Bauwerk [x0, x1, y1, z] (Fläche bei z, vorn = +z), gang = Tiefe des Torbogens davor, raum = [halbe Breite, Höhe, Tiefe], art 1 Raum, 2 Glut am Boden, 3 Kerzen
export const BAU = {
  burg: { mass: 2048, stein: [[0, 0, 1024, 896, 1], [0, 896, 640, 512, 1], [0, 1408, 896, 448, .9], [1024, 1024, 512, 512, .7], [1536, 1024, 256, 384, .6]], dunkel: [1728, 1664, 192, 192], tor: { art: 1, x: [-.95, .95], y: 2.8, z: 3.55, gang: 1.0, raum: [1.45, 3.1, 8.5], ton: [.23, .20, .17] } },
  schmiede: { mass: 2048, stein: [[0, 0, 1024, 896, 1], [0, 896, 640, 512, 1], [0, 1408, 896, 448, .9], [1024, 0, 1024, 512, .5], [1024, 512, 512, 512, .5]], dunkel: [1856, 1728, 192, 192], tor: { art: 2, x: [-2.1, 2.1], y: 3.25, z: .42, gang: 3.7 } },
  gruft: { mass: 2048, stein: [[0, 0, 1024, 768, 1], [1024, 0, 640, 640, 1], [0, 768, 640, 512, .9], [1024, 640, 640, 440, .7], [256, 1664, 768, 384, .9]], dunkel: [256, 1536, 256, 128], tor: { art: 3, x: [-2.55, 2.55], y: 3.95, z: -3.8, gang: 6.7 } },
  tide: { mass: 2048, stein: [[0, 0, 1024, 1024, 1], [0, 1024, 768, 512, .9], [0, 1536, 1024, 512, 1], [1024, 0, 1024, 512, .5]], dunkel: [768, 1024, 256, 512], tor: { art: 1, x: [-2.25, -.05], y: 2.8, z: 5.45, gang: .7, raum: [1.45, 3.1, 8.5], ton: [.21, .20, .19] } },
  duene: { mass: 2048, stein: [[0, 0, 1024, 896, 1], [0, 896, 768, 640, 1], [0, 1536, 1024, 512, .9], [1024, 0, 384, 1152, .45]], dunkel: [1408, 832, 448, 576], tor: { art: 1, x: [-1.35, 1.35], y: 3.8, z: 3.87, gang: .9, raum: [1.55, 3.9, 8.5], ton: [.27, .185, .11] } },
  abend: { mass: 2048, stein: [[1184, 1408, 864, 640, 1], [576, 1728, 448, 320, .8], [256, 640, 320, 1408, .5], [0, 640, 256, 1408, .5]] },
  camp: { mass: 4096, stein: [[0, 2048, 2048, 1024, 1], [3072, 1024, 1024, 1024, .8]] },
};
const f = v => v.toFixed(4), v3 = a => `vec3(${a.map(f).join()})`;
const feld = ([x, y, w, h], m) => `(uv.x>${f(x / m)}&&uv.x<${f((x + w) / m)}&&nv>${f(y / m)}&&nv<${f((y + h) / m)})`;

const LESEN = `uniform sampler2D nahMap; uniform float uNah; varying vec3 vNl;
  vec4 nahEbene(vec2 p,vec2 dx,vec2 dy){ vec4 a=textureGrad(nahMap,p*1.25,dx*1.25,dy*1.25); const mat2 R=mat2(.8,.6,-.6,.8); vec4 b=textureGrad(nahMap,R*p*.37+.21,R*dx*.37,R*dy*.37); a.rg-=.498; b.rg-=.498; b.rg=b.rg*R; a.b-=.5; b.b-=.5; return vec4(a.rg+b.rg*.9,a.b+b.b,max(a.a,b.a)); }
  float nahHell=0.; vec3 nahNeig=vec3(0.); vec4 nahB=vec4(0.);`;
// drei Richtungen, gelesen wird nur, was mehr als ein Fünftel beiträgt: auf ebenen Flächen eine
const DREI = `{ vec3 n_=normalize(cross(nahX,nahY)), g_=max(pow(abs(n_),vec3(5.))-.02,0.); g_/=g_.x+g_.y+g_.z; g_=max(g_-.2,0.); g_/=g_.x+g_.y+g_.z;
    if(g_.x>0.){ vec4 q=nahEbene(vNl.zy,nahX.zy,nahY.zy); nahHell+=q.b*g_.x; nahNeig+=vec3(0.,q.g,q.r)*g_.x; }
    if(g_.y>0.){ vec4 q=nahEbene(vNl.xz,nahX.xz,nahY.xz); nahHell+=q.b*g_.y; nahNeig+=vec3(q.r,0.,q.g)*g_.y; }
    if(g_.z>0.){ vec4 q=nahEbene(vNl.xy,nahX.xy,nahY.xy); nahHell+=q.b*g_.z; nahNeig+=vec3(q.rg,0.)*g_.z; } }`;

const RAUM = t => `
  { // Raum hinter dem Tor: der Sehstrahl trifft Boden, Decke, Seiten oder Rückwand eines gedachten Kastens
    vec3 d_=normalize(transpose(mat3(modelMatrix))*(vW-cameraPosition)), p_=vec3(vNl.x-(${f((t.x[0] + t.x[1]) / 2)}),vNl.y,0.), m_=${v3(t.raum)};
    d_.z=min(d_.z,-.02); d_.x=d_.x<0.?min(d_.x,-1e-4):max(d_.x,1e-4); d_.y=d_.y<0.?min(d_.y,-1e-4):max(d_.y,1e-4); vec3 s_=vec3((sign(d_.x)*m_.x-p_.x)/d_.x,((d_.y>0.?m_.y:0.)-p_.y)/d_.y,-m_.z/d_.z); float l_=min(s_.x,min(s_.y,s_.z));
    vec3 q_=p_+d_*l_, w_=s_.x<=l_?vec3(-sign(d_.x),0.,0.):s_.y<=l_?vec3(0.,-sign(d_.y),0.):vec3(0.,0.,1.); vec2 u_=s_.x<=l_?q_.zy:s_.y<=l_?q_.xz:q_.xy;
    vec2 k_=u_/vec2(.78,.42); k_.x+=.5*mod(floor(k_.y),2.); vec2 e_=min(fract(k_),1.-fract(k_))*vec2(.78,.42); float fu_=smoothstep(.0,.05,min(e_.x,e_.y)), st_=fract(sin(dot(floor(k_),vec2(12.9,78.2)))*437.5);
    vec4 r_=textureLod(nahMap,u_*.5,1.5); vec3 k3=${v3(t.ton)}*(.72+.5*st_)*mix(.45,1.,fu_)*(.72+1.1*r_.b*r_.b*2.);
    vec3 li=vec3(0.); float ho=0.; for(int i=0;i<2;i++){ float si=i==0?-1.:1.; vec3 L_=vec3(si*(m_.x-.16),${f(t.raum[1] * .56)},i==0?-1.5:-3.6), a_=L_-q_; float c_=dot(a_,a_), fl_=.92+.08*sin(uT*(5.1+si)+si*2.)*sin(uT*3.3+si); li+=vec3(1.,.50,.17)*fl_*(.25+.75*max(dot(w_,a_)/sqrt(c_),0.))/(.35+c_*.55);
      vec3 b_=L_-p_; float x_=clamp(dot(b_,d_),0.,l_+.2); vec3 y_=b_-d_*x_; ho+=fl_*(exp(-dot(y_,y_)*260.)*2.6+exp(-dot(y_,y_)*9.)*.16); }
    nahTor=(k3*li*2.3+vec3(1.,.46,.13)*ho)*gluht(vW.z)+k3*vec3(.10,.07,.05)+vec3(1.,.46,.15)*.030*(1.-exp(-l_*.3))*gluht(vW.z); diffuseColor.rgb=vec3(0.); }`;
const GLUTRAUM = `{ float y_=max(vNl.y,0.), z_=smoothstep(4.0,1.2,vNl.z); nahTor=vec3(1.,.27,.045)*(.55+.9*nahB.b)*(exp(-y_*1.15)*.62+exp(-y_*.45)*.085)*(.35+.65*z_)*(.93+.07*sin(uT*2.1+vNl.x*1.7))*gluht(vW.z); diffuseColor.rgb*=.8+.6*nahB.b; }`;
const KERZEN = `{ vec3 a_=vec3(vNl.x*.8,vNl.y-1.0,vNl.z+1.2); nahTor=vec3(1.,.50,.17)*diffuseColor.rgb*15.*(.6+.9*nahB.b)/(.8+dot(a_,a_)*.55)*(.95+.05*sin(uT*3.1))*gluht(vW.z); diffuseColor.rgb*=.6; }`;

/** an patch() in arena-modul.js. art: 'fest' Stein und Fels, 'boden' Pflaster und Gelände, 'sand' Boden der Dunefang, sonst ein Name aus BAU. Gibt den neuen Fragmentshader zurück */
export function nahsicht(s, frag, art) {
  s.uniforms.nahMap = uKachel; s.uniforms.uNah = uNah; const B = BAU[art], t = B?.tor, boden = art === 'boden' || art === 'sand', weit = boden ? [13, 24] : [9, 15];
  // B: die Bildfelder teilen sich keine Dreiecke, darum genügt die Frage je Eckpunkt
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vNl; ${B ? 'varying vec3 vNa;' : ''}`).replace('vW=(modelMatrix*q).xyz;', `vW=(modelMatrix*q).xyz; vNl=q.xyz; ${B ? `{ float nv=1.-uv.y; vNa=vec3(0.); ${B.stein.map(r => `if${feld(r, B.mass)} vNa.x=${f(r[4])};`).join(' ')}
      ${B.dunkel ? `if${feld(B.dunkel, B.mass)} { vNa.x=0.; vNa.y=${t ? `vNl.x>${f(t.x[0])}&&vNl.x<${f(t.x[1])}&&vNl.y<${f(t.y)}&&vNl.y>-.1&&vNl.z>${f(t.z - .06)}&&vNl.z<${f(t.z + (t.art === 1 ? .06 : t.gang))}?1.:.4` : '.4'}; }` : ''}
      ${t?.art === 1 ? `else if(vNl.x>${f(t.x[0] - .1)}&&vNl.x<${f(t.x[1] + .1)}&&vNl.y<${f(t.y + .1)}&&vNl.z>${f(t.z - .06)}) vNa.z=clamp((${f(t.z + t.gang - .12)}-vNl.z)/${f(t.gang)},0.,1.);` : ''} }` : ''}`);
  const staerke = B ? 'step(.02,vNa.x)*vNa.x*' : '';
  frag = frag.replace('#include <common>', `#include <common>\n${LESEN} ${B ? 'varying vec3 vNa; vec3 nahTor=vec3(0.); uniform mat4 modelMatrix;' : ''} uniform mat4 modelViewMatrix;`)
    .replace('#include <color_fragment>', `#include <color_fragment>
      vec3 nahX=dFdx(vNl), nahY=dFdy(vNl); float nahK=uNah*${staerke}smoothstep(${f(weit[1])},${f(weit[0])},length(vViewPosition));
      if(nahK>.004){ ${boden ? 'vec4 q_=nahEbene(vNl.xz,nahX.xz,nahY.xz); nahHell=q_.b; nahNeig=vec3(q_.r,0.,q_.g); nahB=q_;' : DREI}
        diffuseColor.rgb*=clamp(1.+nahHell*nahK*${boden ? '.50' : '.85'},.45,1.6); }
      ${t ? `if(${t.art === 3 ? `abs(vNl.x)<2.6&&vNl.y>.4&&vNl.y<3.95&&vNl.z>-3.85&&vNl.z<2.8` : 'vNa.y>.9'}&&uNah>.5){ nahB=textureLod(nahMap,(vNl.xy+vNl.z*vec2(.7,.0))*.5,1.); ${t.art === 1 ? RAUM(t) : t.art === 2 ? GLUTRAUM : KERZEN} }` : ''}
      ${B?.dunkel ? `if(vNa.y>.1&&vNa.y<.9) nahTor=vec3(.030,.017,.008)*uNah;` : ''}
      ${t?.art === 1 ? 'if(vNa.z>.001) nahTor+=diffuseColor.rgb*vec3(1.,.50,.18)*vNa.z*vNa.z*1.5*uNah*gluht(vW.z);' : ''}`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(nahK>.004&&dot(normal,normal)>.1) normal=normalize(normal-mat3(modelViewMatrix)*nahNeig*nahK*${boden ? '.75' : '.95'});`);
  if (B) frag = frag.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance+=nahTor;');
  if (art === 'sand') frag = frag.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      { float sa=smoothstep(.70,.80,(nahRoh.r-nahRoh.b)/max(nahRoh.r,.01))*uNah; // Sand ist satter als das Pflaster
        if(sa>.01){ vec3 V=normalize(vViewPosition), so=vec3(0.); 
          #if NUM_DIR_LIGHTS > 0
            so=directLight.color*max(dot(normal,directionalLights[0].direction),0.); vec3 H=normalize(directionalLights[0].direction+V);
          #else
            vec3 H=V;
          #endif
          float g_=textureGrad(nahMap,vNl.xz*.37+.13,nahX.xz*.37,nahY.xz*.37).a, breit=pow(max(dot(normal,H),0.),6.), saum=pow(1.-max(dot(normal,V),0.),2.);
          reflectedLight.directSpecular+=sa*so*vec3(1.,.80,.52)*nahRoh*(breit*(.05+.75*g_)+saum*.26); } }`)
    .replace('#include <map_fragment>', '#include <map_fragment>\n vec3 nahRoh=diffuseColor.rgb;');
  return frag;
}
