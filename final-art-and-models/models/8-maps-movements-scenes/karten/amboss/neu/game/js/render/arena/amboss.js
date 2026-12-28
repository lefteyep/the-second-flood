// Karte „The Anvil of Noon“, graue Probefassung: Ambossbahn mit Horn und Breitende, Schlackesee, Schlagschatten, Hammer, Sterneisen, Funken, Staub.
//   const amboss = createAmboss(a, { lite });    // a = Rückgabe von ladeArena, direkt danach und vor dem Vorwärmen
//   amboss.update(sim, dt);                       // je Bild, liest nur sim.time und sim.hammer (js/sim/hammer.js)
//   amboss.teile.see = false;                     // Teile zum Messen abschalten: see, hammer, staub, funken, schatten
// Ersetzt nur die Mitte. Brückenarme, Wege und Ecken bleiben die vorhandenen Teile, die Arme bekommen hier einen grauen Stoff.
// Alle Netze und Stoffe entstehen beim Laden; im Spiel ändern sich nur Zahlen (Uniforms) und Sichtbarkeit.
import * as THREE from 'three';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), glatt = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const MASS = { bahn: 16.5, kante: 12.4, see: -12.5, block: 2.35, horn: 33, ende: 25.5, stiel: 92, fall: .62, liegt: .5, hebt: 1.5, winkel: .92 };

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
/** Körper aus Ringen: ringe = Liste von Punktlisten [x,y,z] gleicher Länge, harte Kanten, vorn und hinten geschlossen */
function koerper(ringe, umdrehen = false) {
  const p = [], N = ringe[0].length, tri = (a, b, c) => p.push(...(umdrehen ? [a, c, b] : [a, b, c]).flat()), mitte = r => r.reduce((m, q) => m.map((v, i) => v + q[i] / N), [0, 0, 0]);
  for (let i = 0; i < ringe.length - 1; i++) for (let j = 0; j < N; j++) { const a = ringe[i][j], b = ringe[i][(j + 1) % N], c = ringe[i + 1][j], d = ringe[i + 1][(j + 1) % N]; tri(a, b, c); tri(b, d, c); }
  const A = mitte(ringe[0]), Z = mitte(ringe.at(-1)); for (let j = 0; j < N; j++) { tri(A, ringe[0][(j + 1) % N], ringe[0][j]); tri(Z, ringe.at(-1)[j], ringe.at(-1)[(j + 1) % N]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
}
/** Rechteck mit abgeschrägten Ecken in Höhe y */
const achteck = (hx, hz, f, y) => [[hx, hz - f], [hx - f, hz], [-hx + f, hz], [-hx, hz - f], [-hx, -hz + f], [-hx + f, -hz], [hx - f, -hz], [hx, -hz + f]].map(([x, z]) => [x, y, z]);

export function createAmboss(a, { lite = false } = {}) {
  const U = { uFest: { value: 1 }, uZ: { value: new THREE.Vector4(0, 99, 0, 0) }, uM: { value: muster() } }, welt = new THREE.Group(), dreh = new THREE.Group(), eigen = []; // uFest: Deckkraft des Hammers; uZ: Schatten 0..1, Sekunden seit dem Schlag, Hitze 0..1, Sterneisen 0..1
  welt.name = 'amboss'; dreh.name = 'amboss-dreh'; a.welt.add(welt); a.dreh.add(dreh); dreh.rotation.y = Math.PI / 2; // Horn zeigt zu Beginn nach Westen
  const merke = x => (eigen.push(x), x);
  // ---------- Stoffe ----------
  const KOPF = 'varying vec3 vP; uniform float uFest; uniform vec4 uZ; uniform sampler2D uM;\n';
  const stoff = (name, o, farbe = '', licht = '') => { const m = merke(a.nebel(new THREE.MeshStandardMaterial({ envMap: a.T.env, ...o }), {})), p = m.onBeforeCompile;
    m.onBeforeCompile = s => { p(s); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', KOPF + '#include <common>').replace('#include <color_fragment>', '#include <color_fragment>\n' + farbe).replace('#include <opaque_fragment>', '#include <opaque_fragment>\n' + licht); };
    m.customProgramCacheKey = () => 'amboss-' + name; return m; };
  const GLUT = 'gl_FragColor.rgb+=vec3(1.,.30,.06)*.30*smoothstep(-2.5,-12.,vW.y)*diffuseColor.rgb*4.;'; // Widerschein der Schlacke von unten
  const eisen = { color: '#303134', roughness: .58, metalness: .45, envMapIntensity: .7 };
  const M = {
    bahn: stoff('bahn', { color: '#4a4a4b', roughness: .62, metalness: .35, envMapIntensity: .55 },
      `vec3 m1=texture2D(uM,vP.xz*.043).rgb, m2=texture2D(uM,vP.xz*.21+m1.g*.1).rgb; diffuseColor.rgb*=mix(.62,1.22,m1.g)*mix(.78,1.12,m2.g)*mix(.72,1.,smoothstep(.02,.10,m1.r)); { vec2 k_=abs(vP.xz); diffuseColor.rgb*=1.+.9*smoothstep(15.6,16.4,max(k_.x,k_.y))*smoothstep(9.,8.,min(k_.x,k_.y)); }`,
      `{ vec2 w=abs(vW.xz); float o=max(max(w.x,w.y),(w.x+w.y)*.7071), r=length(vW.xz), k=uZ.x, c=smoothstep(.16,.0,m1.r)*.8+smoothstep(.10,.0,m2.r)*.5;
        float R=mix(3.,${MASS.kante.toFixed(1)},smoothstep(0.,.85,k)), s=mix(4.5,.45,k); gl_FragColor.rgb*=1.-step(.001,k)*mix(.45,.90,k)*(1.-smoothstep(R-s,R+s*.25,o)); // Schlagschatten wächst und wird scharf
        gl_FragColor.rgb+=vec3(2.6,.62,.09)*step(.001,k)*(.35+.65*k)*(smoothstep(.34,.10,abs(o-${MASS.kante.toFixed(1)}))+.22*smoothstep(1.6,.0,abs(o-${MASS.kante.toFixed(1)})))*mix(.55,1.,m2.g); // Gefahrenkante: innerhalb trifft der Hammer
        float n=smoothstep(14.,2.,r); gl_FragColor.rgb+=vec3(3.4,.85,.12)*uZ.z*c*n*1.3+vec3(1.5,.24,.03)*uZ.z*uZ.z*smoothstep(${MASS.kante.toFixed(1)},4.,o)*mix(.4,1.,m1.g); // Hitze nach dem Schlag
        gl_FragColor.rgb+=vec3(3.,1.5,.6)*exp(-uZ.y*4.)*smoothstep(2.2,.0,abs(r-uZ.y*34.)); }`), // Druckwelle
    eisen: stoff('eisen', eisen, 'diffuseColor.rgb*=mix(.6,1.25,texture2D(uM,vP.xy*.06+vP.z*.045).g);', GLUT),
    arm: stoff('arm', { color: '#54524f', roughness: .8, metalness: .1, envMapIntensity: .4 }, 'diffuseColor.rgb*=mix(.7,1.2,texture2D(uM,vP.xz*.11).g);', GLUT),
    hammer: stoff('hammer', { ...eisen, color: '#48494c' }, 'if(fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))>=min(uFest,smoothstep(5.,13.,distance(vW,cameraPosition)))) discard; diffuseColor.rgb*=mix(.6,1.3,texture2D(uM,vP.xy*.05+vP.z*.037).g);', 'gl_FragColor.rgb+=vec3(2.4,.55,.08)*smoothstep(2.6,0.,vW.y)*step(vW.y,2.6)*exp(-uZ.y*.8);'),
    holz: stoff('holz', { color: '#5d544b', roughness: .9, metalness: 0, envMapIntensity: .3 }, 'if(fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))>=min(uFest,smoothstep(5.,13.,distance(vW,cameraPosition)))) discard; diffuseColor.rgb*=mix(.6,1.3,texture2D(uM,vec2(vP.x*.2,vP.z*.02)).g);'),
    stern: stoff('stern', { color: '#6b6966', roughness: .5, metalness: .5 }, '', 'gl_FragColor.rgb+=(vec3(3.2,.8,.12)*uZ.z*.6+vec3(2.4,1.5,.65)*uZ.w*(.85+.15*sin(uT*5.)))*mix(.35,1.,texture2D(uM,vP.xz*.3+vP.y*.2).g);'),
  };
  const netz = (g, m, ziel, wirft = true) => { const n = new THREE.Mesh(merke(g), m); n.castShadow = wirft; n.receiveShadow = true; ziel.add(n); return n; };

  // ---------- Vorhandene Mitte ausblenden, Arme grau ----------
  const WEG = /^(Wasser|Gras|Banner|Muldenlicht)/, BLEIBT = /^(Laterne|LaternenLicht|Schale|FeuerBlau)$/, mat = new THREE.Matrix4(), aussen = (x, z) => Math.max(Math.abs(x + z), Math.abs(x - z)) * Math.SQRT1_2 > 18.2, mulden = [];
  for (const m of [...a.dreh.children]) { if (m === dreh) continue;
    if (!m.isInstancedMesh) { if (m.renderOrder === 2 && m.rotation.y) m.material = M.arm; else m.visible = false; continue; }
    if (m.name === 'Muldenlicht') { for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); mulden.push([mat.elements[12], mat.elements[13], mat.elements[14]]); } continue; }
    if (WEG.test(m.name)) { m.visible = false; continue; }
    let n = 0; for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); if (aussen(mat.elements[12], mat.elements[14])) m.setMatrixAt(n++, mat); } m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; if (n) m.computeBoundingSphere(); if (!BLEIBT.test(m.name)) m.material = M.arm; }
  for (const m of a.fest.children) { if (!m.isInstancedMesh) continue; let n = 0; for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); if (Math.hypot(mat.elements[12], mat.elements[14]) > 30) m.setMatrixAt(n++, mat); } if (n < m.count) { m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; if (n) m.computeBoundingSphere(); } } // Felssockel unter der alten Scheibe
  for (let i = a.FEUER.length; i--;) { const f = a.FEUER[i]; if (f.p === a.dreh && !aussen(f.l.x, f.l.z)) { if (f.art === 2) a.FEUER.splice(i, 1); else f.l.y = -60; } }
  // Dunst nur noch außerhalb der Schlucht, damit die Schlacke frei liegt
  { const s = new THREE.Shape([[-210, -210], [210, -210], [210, 210], [-210, 210]].map(q => new THREE.Vector2(...q))); s.holes.push(new THREE.Path([[-66, -66], [-66, 66], [66, 66], [66, -66]].map(q => new THREE.Vector2(...q)))); const g = merke(new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2)); for (const m of a.welt.children) if (m.geometry?.type === 'PlaneGeometry' && m.geometry.parameters?.width === 420) m.geometry = g; }
  a.sky.groundColor.setRGB(.46, .20, .09); const quelle = a.welt.children.find(m => m.isPointLight && m.position.x === 0 && m.position.z === 0); // Licht der alten Quelle leuchtet jetzt für das Sterneisen
  if (quelle) { quelle.color.set('#ffb765'); quelle.position.y = 3; quelle.distance = 16; }

  // ---------- Amboss (dreht mit den Brücken): quadratische Bahn, Horn, Breitende, Taille, Fuß ----------
  const B = MASS.bahn, top = netz(new THREE.PlaneGeometry(2 * B, 2 * B).rotateX(-Math.PI / 2), M.bahn, dreh, false); top.renderOrder = 2;
  netz(koerper([[B, B, 1.2, -.02], [B + .35, B + .35, 1.4, -.5], [B + .2, B + .2, 1.6, -3.6], [B - 2, B - 2.4, 3, -4.6], [9.6, 7.6, 2.6, -6.6], [8.4, 6.4, 2.2, -8.8], [9.6, 7.6, 2.2, -10.4], [15.5, 12.4, 2.4, -12], [16, 13, 2.4, -14]].map(q => achteck(...q))), M.eisen, dreh);
  const laengs = (x, hz, y0, y1) => [[y0, hz * .82], [y0 - .5, hz], [y0 * .45 + y1 * .55, hz * .93], [y1, hz * .45], [y1, -hz * .45], [y0 * .45 + y1 * .55, -hz * .93], [y0 - .5, -hz], [y0, -hz * .82]].map(([y, z]) => [x, y, z]);
  // Horn und Breitende liegen tiefer und sind dunkler als die Bahn, damit sie niemand für einen Weg hält
  netz(koerper([[B - 1, 6.4, -1.7, -6], [19, 6.2, -1.7, -5.8], [22.5, 5.2, -1.6, -5.1], [26, 3.7, -1.35, -4.1], [29.5, 2, -.9, -2.8], [MASS.horn, .3, -.35, -.9]].map(([x, h, o, u]) => laengs(-x, h, o, u)), true), M.eisen, dreh);
  netz(koerper([[B - 1, 6.6, -1.7, -6], [20, 6.6, -1.7, -5.2], [MASS.ende - .5, 6.6, -1.7, -4.4], [MASS.ende, 6.2, -2.1, -4.1]].map(([x, h, o, u]) => laengs(x, h, o, u))), M.eisen, dreh);
  { const g = new THREE.BoxGeometry(.9, .55, 17.4), n = merke(new THREE.InstancedMesh(merke(g), M.eisen, 4)); for (let i = 0; i < 4; i++) n.setMatrixAt(i, mat.makeRotationY(i * Math.PI / 2).multiply(new THREE.Matrix4().makeTranslation(B - .25, .24, 0))); n.castShadow = n.receiveShadow = true; dreh.add(n); } // Bordkante: hier endet der Kampfplatz
  for (const [x, y, z] of mulden) { const k = netz(new THREE.BoxGeometry(3.4, 1.4, 3.4), M.eisen, a.dreh); k.position.set(x, y - .74, z); k.name = 'amboss-sockel'; }
  const b = MASS.block; netz(koerper([[b + .25, b + .25, .5, 0], [b, b, .5, .9], [b - .35, b - .35, .4, 1.15]].map(q => achteck(...q)), true), M.stern, dreh);

  // ---------- Schlackesee ----------
  const see = new THREE.Mesh(merke(new THREE.PlaneGeometry(132, 132).rotateX(-Math.PI / 2)), merke(new THREE.ShaderMaterial({ uniforms: { uT: a.U.t, ...U }, vertexShader: 'varying vec2 p; void main(){ vec4 w=modelMatrix*vec4(position,1.); p=w.xz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 p; uniform float uT; uniform vec4 uZ; uniform sampler2D uM; void main(){ vec3 g=texture2D(uM,p*.011+vec2(uT*.0012,0.)).rgb, m=texture2D(uM,p*.026+g.g*.12+vec2(uT*.0022,-uT*.0015)).rgb, f=texture2D(uM,p*.10-g.g*.2+vec2(-uT*.004,uT*.003)).rgb; float r=length(p), h=smoothstep(.40,.66,g.g+.10*sin(uT*.35+g.b*6.));
      float w=exp(-uZ.y*.9)*smoothstep(9.,0.,abs(r-12.-uZ.y*22.)); float spalt=smoothstep(.17+.10*h,.0,m.r), fein=smoothstep(.10,.0,f.r)*h; vec3 k=vec3(.030,.026,.025)*mix(.5,1.7,f.g)*mix(.7,1.4,m.b);
      float e=clamp(spalt*(.55+.6*h)+fein*.35+h*h*.22*f.g+w*.8*(spalt+.3),0.,2.); k+=mix(vec3(.75,.07,.008),vec3(4.2,1.25,.18),clamp(e*e,0.,1.))*e*.9; gl_FragColor=vec4(k,1.); }` })));
  see.position.y = MASS.see; see.renderOrder = 3; welt.add(see);

  // ---------- Hammer: Kopf mit der Bahn nach unten, Stiel nach Norden aus dem Bild; schwingt um das ferne Stielende ----------
  const hammer = new THREE.Group(), H0 = 11.5, K = MASS.kante; hammer.position.set(0, H0, -MASS.stiel); hammer.visible = false; welt.add(hammer);
  const kopf = netz(koerper([[K - .5, K - .5, 6.9, .1], [K, K, 7.2, .7], [K, K, 7.2, 3.4], [K - 1.5, K - 1.5, 6.2, 4.4], [K - 1.9, K - 1.9, 5.6, 14.5], [K - .9, K - .9, 6.4, 15.6], [K - 1.2, K - 1.2, 6.4, 19.5], [2.2, K - 1.6, 1, 29]].map(q => achteck(...q)), true), M.hammer, hammer); kopf.position.set(0, -H0, MASS.stiel);
  const stiel = netz(koerper([[2.6, 2.1], [2.9, 2.4], [2.6, 2.2], [3.1, 2.6]].map(([x, y], i) => achteck(x, y, 1, 0).map(([q, , w]) => [q, w, [-6, 38, 70, MASS.stiel - 6][i]]))), M.holz, hammer);

  // ---------- Funken und Staub ----------
  const zufall = (n, ecken) => { const g = merke(new THREE.InstancedBufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(ecken, 3)); g.setIndex([0, 1, 2, 2, 1, 3]); g.instanceCount = n; let s = 9; const r = new Float32Array(n * 4); for (let i = 0; i < r.length; i++) r[i] = (s = s * 16807 % 2147483647) / 2147483647; g.setAttribute('z', new THREE.InstancedBufferAttribute(r, 4)); return g; }, QUAD = [-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0];
  const effekt = (n, vs, fs, o) => { const m = new THREE.Mesh(zufall(n, QUAD), merke(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: a.U.t, ...U }, vertexShader: 'attribute vec4 z; varying vec2 v; varying float l,y; flat varying float s1; uniform vec4 uZ; uniform float uT; void main(){ v=position.xy; vec3 q; float s=0.; float t=uZ.y; float w=z.x*6.2832; s1=z.y*7.; ' + vs + '}', fragmentShader: 'varying vec2 v; varying float l,y; flat varying float s1; uniform sampler2D uM; uniform float uT; void main(){ ' + fs + ' }', ...o }))); m.frustumCulled = false; m.visible = false; m.renderOrder = 6; welt.add(m); return m; };
  const funken = effekt(lite ? 90 : 260, `float d=.7+z.y*1.5, c=clamp(t/d,0.,1.); vec3 g=vec3(cos(w)*(9.+z.z*17.),7.+z.w*15.,sin(w)*(9.+z.z*17.)); q=vec3(cos(w)*9.,.6,sin(w)*9.)+g*t+vec3(0.,-13.*t*t,0.); q.y=max(q.y,.1); vec3 b=g+vec3(0.,-26.*t,0.); l=1.-c; y=q.y; vec4 A=viewMatrix*vec4(q,1.), B=viewMatrix*vec4(q-b*.045,1.); vec2 e=normalize(A.xy-B.xy+1e-4), f=vec2(-e.y,e.x); vec4 p=mix(B,A,v.y*.5+.5); p.xy+=f*v.x*(.07+.07*z.w)*step(.001,l); gl_Position=projectionMatrix*p;`,
    'gl_FragColor=vec4(vec3(6.,2.3,.45)*l*l*(1.-v.x*v.x),1.);', { blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  const staub = effekt(lite ? 14 : 34, `float d=1.5+z.y*1.1, c=clamp(t/d,0.,1.), r=10.5+(1.-exp(-t*2.6))*(6.+z.z*9.); q=vec3(cos(w)*r,1.2+c*2.6+z.w*1.2,sin(w)*r); s=2.4+c*4.6*(.6+z.z*.6); l=(1.-c)*smoothstep(0.,.06,t); vec4 A=viewMatrix*vec4(q,1.); A.xy+=position.xy*s; y=q.y+position.y*s*.64; gl_Position=projectionMatrix*A;`,
    'float r=length(v), n=texture2D(uM,v*.30+vec2(l*.25,s1)).g; float k=smoothstep(1.,.2,r+(n-.5)*2.2)*l*.58*smoothstep(1.,.75,r)*smoothstep(-.3,1.8,y); if(k<.004) discard; gl_FragColor=vec4(mix(vec3(.20,.155,.115),vec3(.52,.40,.28),n),k);', {});

  // ---------- je Bild ----------
  let t = 0, stern = 0; const teile = { see: true, hammer: true, staub: true, funken: true, schatten: true };
  function update(sim, dt) {
    const H = sim?.hammer; if (!H) return; const st = sim.time; t = dt ? clamp(t + dt, st - .05, st + .05) : st; const z = U.uZ.value, seit = H.fiel === undefined ? 99 : Math.max(0, t - H.fiel), bis = H.phase === 'warnung' ? Math.max(0, H.schlag - t) : 99;
    see.visible = teile.see; z.x = teile.schatten && bis < 90 ? clamp(1 - bis / H.R.warnung, .002, 1) : 0; z.y = Math.min(99, seit); // Schatten bis zum Aufprall
    const ziel = H.phase === 'glut' ? 1 : 0; stern += clamp(ziel - stern, -dt * 1.6, dt * 1.2); if (!dt) stern = ziel; z.w = stern; if (quelle) quelle.intensity = 60 * stern; z.z = seit < 90 ? Math.max(Math.exp(-seit * .35), H.phase === 'glut' ? .55 : 0, stern * .55) : 0;
    let w = -1; if (bis < MASS.fall) w = MASS.winkel * (1 - (1 - bis / MASS.fall) ** 2.4); else if (seit < MASS.liegt) w = .012 * Math.max(0, Math.sin(seit * 16)) * Math.exp(-seit * 7); else if (seit < MASS.liegt + MASS.hebt) w = MASS.winkel * ((seit - MASS.liegt) / MASS.hebt) ** 2;
    hammer.visible = teile.hammer && w >= 0; if (hammer.visible) { hammer.rotation.x = -w; U.uFest.value = seit < 90 ? 1.001 - glatt(MASS.liegt, MASS.liegt + .9, seit) : 1.001; if (U.uFest.value < .01) hammer.visible = false; } // löst sich beim Heben auf, damit der Kampf schnell wieder frei liegt
    funken.visible = teile.funken && seit < 2.4; staub.visible = teile.staub && seit < 2.8;
  }
  return { update, teile, U, gruppe: welt, dreh, hammer, MASS, weg() { for (const x of eigen) x.dispose?.(); U.uM.value.dispose(); } };
}
