// Kasernen: Ausbaustufen, Teamfarbe, Schaden, Feuer, Fahnen, Einsturz.
// const b = createBuildings({ scene, quality, renderer?, camera?, applyLight? })
// await b.load(['Human','Orc'], f => {})  oder  b.load({ races, onProgress });  b.update(sim, time, dt);  b.handle(event)
// b.pickables (unsichtbare Zylinder, userData.barracksId), b.muzzle(id, vec3, nr) -> Schusspunkt, b.top(id) -> Höhe für Lebensbalken
// Hauptweg: Bauten des Arena-Bausteins (setArena, arena.halle). Die GLB-Modelle hier unten springen nur ein, wenn die Arena fehlt.
// Welche Völker es gibt, steht in assets/buildings/index.json; fehlt eins, springt ein anderes ein.
import { lager } from '../lager.js';
import * as THREE from 'three';
import { gltfLoader } from './gltf.js';
import { bauKlein } from './sparnetz.js';
import { inStuecken } from './luft.js';
import { heightAt } from '../shared/map.js';
import { TEAM_CLOTH } from './materials.js'; import * as SCHNELL from './arena/schnell.js'; import { SANFT, SANFT_GLSL } from './bild/sanft.js';

const MAX = 12, STAGES = ['1', '2', '3', 'ruin'], BUILD_T = 1.2, FALL_T = 2.0, DIR = new URL('../../assets/buildings/', import.meta.url);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const stageOf = tier => tier >= 4 ? '3' : tier >= 2 ? '2' : '1';
let seed = 7; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };   // nur Optik
const NOISE = SCHNELL.bauRauschen(`
  float fwH( vec3 p ) { p = fract( p * vec3( .1031, .1030, .0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
  float fwN( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f );
    return mix( mix( mix( fwH( i ), fwH( i + vec3( 1, 0, 0 ) ), f.x ), mix( fwH( i + vec3( 0, 1, 0 ) ), fwH( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
      mix( mix( fwH( i + vec3( 0, 0, 1 ) ), fwH( i + vec3( 1, 0, 1 ) ), f.x ), mix( fwH( i + vec3( 0, 1, 1 ) ), fwH( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }`);

// ---------- Mauerwerk: Standardmaterial mit Teamfarbe, Ruß, Aufbau-Kante, Schildschimmer ----------
function wallMaterial(src, time, black) {
  const m = new THREE.MeshStandardMaterial({ side: src.side, map: src.map, normalMap: src.normalMap, roughnessMap: src.roughnessMap, metalnessMap: src.metalnessMap, aoMap: src.aoMap || src.roughnessMap, roughness: 1, metalness: 1, emissiveMap: src.emissiveMap || black, emissive: 0xffffff, emissiveIntensity: 2.2 });
  m.envMapIntensity = 1.75; m.defines = { ...m.defines, FW_WRAP: '0.26' };
  m.onBeforeCompile = s => {
    s.uniforms.uTime = time; s.uniforms.uBauRausch = SCHNELL.uBauRausch;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 iTeam; attribute vec4 iFx; varying vec4 vTeam; varying vec4 vFx; varying vec3 vLoc;`)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n vTeam = iTeam; vFx = iFx; vLoc = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform float uTime; varying vec4 vTeam; varying vec4 vFx; varying vec3 vLoc; float fwGlow = 0.; float fwChar = 0.; ${NOISE}`)
      .replace('#include <map_fragment>', `
      vec4 fwT = texture2D( map, vMapUv );
      if ( vFx.y < 60. ) { float e = vFx.y + ( fwN( vLoc * 2.3 ) - .5 ) * 1.3 - vLoc.y; if ( e < 0. ) discard; fwGlow = exp( - e * 7.5 ); }   // wächst von unten
      diffuseColor.rgb = fwT.rgb * mix( vec3( 1. ), mix( vTeam.rgb, vec3( average( vTeam.rgb ) ), .10 ) * 1.55, fwT.a );
      if ( vTeam.a > .01 ) {                                                                       // Ruß und Brandlöcher
        float n = fwN( vLoc * .62 + vFx.z ) * .62 + fwN( vLoc * 2.1 ) * .28 + fwN( vLoc * 7. ) * .1;
        fwChar = smoothstep( 1. - vTeam.a, 1.22 - vTeam.a, n + .16 ) ; diffuseColor.rgb *= mix( vec3( 1. ), vec3( .16, .135, .12 ), fwChar ); }`)
      .replace('#include <alphatest_fragment>', 'diffuseColor.a = 1.;')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix( roughnessFactor, .95, fwChar );')
      .replace('#include <opaque_fragment>', `
      { float nv = 1. - saturate( dot( normal, geometryViewDir ) ); vec3 wn = ( vec4( normal, 0. ) * viewMatrix ).xyz;
        outgoingLight += vec3( .72, .84, 1. ) * pow4( nv ) * smoothstep( .05, .75, wn.y ) * .22 * saturate( average( diffuseColor.rgb ) * 3. );
        if ( vFx.x > .001 ) {                                                                      // unverwundbar: leiser Goldschimmer, wandernde Bänder
          float b = sin( vLoc.y * .85 - uTime * 1.25 + fwN( vLoc * .5 ) * 2.6 ); b = pow( max( b, 0. ), 14. );
          outgoingLight += vec3( 1., .70, .28 ) * vFx.x * ( pow4( nv ) * .16 + b * ( .05 + .34 * nv * nv ) ); }
        float ember = fwChar * smoothstep( .74, .95, fwN( vLoc * 4.6 + vec3( 0., - uTime * .12, 0. ) ) ) * smoothstep( .35, .8, vTeam.a );
        outgoingLight += vec3( 1.1, .26, .04 ) * ember * ( .55 + .45 * sin( uTime * 3. + vLoc.x * 4. ) );
        outgoingLight += vec3( 2.2, 1.15, .34 ) * fwGlow + vec3( 1., .86, .66 ) * vFx.w * ( .10 + .5 * nv ); }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'fwWall';
  return m;
}
function instAttrs(geo, defs) { const o = {}; for (const [n, k, c] of defs) { const a = new THREE.InstancedBufferAttribute(new Float32Array(k * c), k); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, a); o[n] = a; } return o; }

// ---------- Fahnen ----------
const FLAG_VERT = `
  attribute vec4 iPos; attribute vec4 iDir; attribute vec4 iCol; uniform float uTime; varying vec4 vCol; 
  vec3 fwFlag( vec2 q, float k, out vec2 fuv ) {                       // q: 0..1 vom Mast weg, k: Lage quer
    float t = uTime + iPos.w, s = iDir.w; vec3 p;
    if ( iCol.w > .5 ) {                                               // Wimpel im Wind
      vec2 w = normalize( vec2( .93, .28 ) ); vec2 n = vec2( - w.y, w.x ); float L = 2.3 * s, x = q.x;
      float a = x * ( .16 + .10 * sin( t * .7 ) ), f = sin( x * 7.5 - t * 6.2 + k * .8 ) * a + sin( x * 13. - t * 9.1 ) * a * .28;
      p = iPos.xyz + vec3( w.x, 0., w.y ) * x * L * .97 + vec3( n.x, 0., n.y ) * f * s * 1.5;
      p.y += ( .5 - q.y ) * 1.05 * s - x * x * ( .34 + .10 * sin( t * 1.3 ) ) * s + .05 * sin( x * 9. - t * 7. ) * x; fuv = vec2( .3345 + x * .665, 1. - q.y * .498 );
    } else {                                                           // hängendes Tuch
      float y = q.y, L = 2.35 * s, sw = y * y * ( .10 + .05 * sin( t * .9 ) ) + y * .055 * sin( y * 5. - t * 2.6 + k * 2. ) + .05 * y * sin( k * 7. + t * 1.1 );
      vec3 r = vec3( iDir.z, 0., - iDir.x ); p = iPos.xyz + r * ( q.x - .5 ) * ( 1.12 - .05 * y ) * s + vec3( iDir.x, 0., iDir.z ) * ( sw * s + .045 * sin( q.x * 9.4 + iPos.w ) * s * ( .3 + y ) );
      p += r * .05 * y * sin( t * 1.2 ); p.y -= y * L * ( 1. - .02 * abs( sw ) ); fuv = vec2( q.x * .3325, 1. - y );
    }
    return p; }`;
function flagMaterial(map, emblem, time, depth) {
  const m = depth ? new THREE.MeshDepthMaterial() : new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .92, metalness: 0 });
  if (!depth) m.defines = { ...m.defines, FW_WRAP: '0.45' }; else m.side = THREE.DoubleSide;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uTime: time, tFlag: { value: map }, uEmblem: { value: emblem } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n varying vec2 vF;' + FLAG_VERT)
      .replace('#include <beginnormal_vertex>', `vec2 fwUv, fwU2; vec2 fq = uv; vec3 fwP = fwFlag( fq, position.y, fwUv ); vec3 fa = fwFlag( fq + vec2( .02, 0. ), position.y, fwU2 ), fb = fwFlag( fq + vec2( 0., .02 ), position.y, fwU2 ); vec3 objectNormal = normalize( cross( fb - fwP, fa - fwP ) );`)
      .replace('#include <begin_vertex>', depth ? 'vec2 fwUv; vec3 transformed = fwFlag( uv, position.y, fwUv ); vF = fwUv; vCol = iCol;' : 'vec3 transformed = fwP; vF = fwUv; vCol = iCol;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n varying vec2 vF; varying vec4 vCol; uniform sampler2D tFlag; uniform vec3 uEmblem;')
      .replace('#include <map_fragment>', 'vec4 fl = texture2D( tFlag, vF ); if ( fl.a < .5 ) discard; ' + (depth ? '' : 'vec3 fwEm = mix( uEmblem, vec3( .30, .17, .10 ), step( .26, dot( vCol.rgb, vec3( .2126, .7152, .0722 ) ) ) ); fl.r *= fl.r; diffuseColor.rgb = mix( vCol.rgb * 1.9 * fl.r, fwEm * fwEm * fl.r * 1.5, fl.g );'));
  };
  m.customProgramCacheKey = () => 'fwFlag' + (depth ? 'D' : '');
  return m;
}

// ---------- Teilchen: laufen ganz auf der Grafikkarte, Puffer ändert sich nur bei neuen Quellen ----------
// iA xyz+Startzeit/Phase, iB Geschwindigkeit+Lebensdauer, iC Größe Anfang/Ende, Art (0 Rauch,1 Staub,2 Funke,3 Goldstaub), Schleife 0/1, iD Farbe+Deckkraft
function createParticles(scene, time, loopN, burstN) {
  const n = loopN + burstN, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = 0;
  const at = instAttrs(g, [['iA', 4, n], ['iB', 4, n], ['iC', 4, n], ['iD', 4, n]]);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, uniforms: { uTime: time, uBauRausch: SCHNELL.uBauRausch },
    vertexShader: `attribute vec4 iA, iB, iC, iD; uniform float uTime; varying vec2 vU; varying vec4 vC; varying vec3 vK;
      void main() { float a = iC.w > .5 ? fract( uTime / iB.w + iA.w ) : ( uTime - iA.w ) / iB.w; vU = position.xy;
        if ( a < 0. || a > 1. || iD.a <= 0. ) { gl_Position = vec4( 2., 2., 2., 1. ); return; }
        float k = floor( uTime / iB.w + iA.w ), q = fract( sin( ( iA.x + iA.w + ( iC.w > .5 ? k : 0. ) ) * 91.7 ) * 437.5 ), t = a * iB.w; vec3 p = iA.xyz;
        if ( iC.z < .5 ) { p += iB.xyz * t + vec3( .55, 0., .16 ) * t * t * .16; p.xz += vec2( sin( q * 40. + a * 5. ), cos( q * 33. + a * 4. ) ) * .22 * a * iC.y; }
        else if ( iC.z < 1.5 ) { float d = 1. - exp( - t * 2.4 ); p += iB.xyz * d / 2.4; p.y += .25 * t; }
        else if ( iC.z < 2.5 ) { p += iB.xyz * t + vec3( .5, 0., .12 ) * t * t * .4; p.xz += vec2( sin( q * 60. + t * 5. ), cos( q * 50. + t * 4. ) ) * .18 * t; if ( iC.w < .5 ) p.y -= 3.2 * t * t; }
        else p += iB.xyz * t + vec3( sin( t * 2. + q * 9. ), 0., cos( t * 1.7 + q * 7. ) ) * .15;
        float s = mix( iC.x, iC.y, iC.z < 1.5 ? 1. - ( 1. - a ) * ( 1. - a ) : a ); vC = iD; vK = vec3( a, q, iC.z );
        vC.a *= iC.z < 1.5 ? smoothstep( 0., .12, a ) * pow( 1. - a, 1.3 ) : smoothstep( 0., .08, a ) * ( 1. - a );
        vec4 mv = viewMatrix * vec4( p, 1. ); mv.xy += position.xy * s; if ( iC.z < 1.5 ) mv.xyz *= max( .4, 1. - .9 * s / length( mv.xyz ) ); gl_Position = projectionMatrix * mv; }` /* Wolken rücken entlang des Blicks vor: gleicher Ort im Bild, aber der Boden schneidet ihren unteren Rand nicht gerade ab */,
    fragmentShader: `varying vec2 vU; varying vec4 vC; varying vec3 vK; ${NOISE}
      void main() { float r = length( vU ); if ( r > 1. ) discard;
        if ( vK.z < 1.5 ) { vec3 p = vec3( vU * 1.6 + vK.y * 40., vK.x * 1.6 + vK.y * 9. ); float n = fwN( p ) * .6 + fwN( p * 2.3 ) * .28 + fwN( p * 5. ) * .12;
          float d = smoothstep( 1., .15, r + ( n - .5 ) * 1.1 ) * smoothstep( 1., .8, r ); float l = .62 + .75 * smoothstep( -.5, .9, dot( vU, vec2( -.5, .75 ) ) + ( n - .5 ) * 1.5 );
          vec3 c = vC.rgb * l; if ( vK.z < .5 ) c += vec3( 1.1, .32, .05 ) * exp( - vK.x * 11. ) * .8; float a = d * vC.a; gl_FragColor = vec4( c * a, a ); }
        else { float g = exp( - r * r * 7. ) - .001; gl_FragColor = vec4( vC.rgb * g * vC.a, 0. ); } }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 6; scene.add(mesh);
  let loops = 0, head = 0;
  const put = (i, p, v, life, c, col, a, t0) => { at.iA.setXYZW(i, p[0], p[1], p[2], t0); at.iB.setXYZW(i, v[0], v[1], v[2], life); at.iC.setXYZW(i, ...c); at.iD.setXYZW(i, col[0], col[1], col[2], a); };
  const dirty = () => { for (const k in at) at[k].needsUpdate = true; };
  return { mesh, reset() { loops = 0; }, loop(p, v, life, s0, s1, kind, col, a, phase) { if (loops < loopN) put(burstN + loops++, p, v, life, [s0, s1, kind, 1], col, a, phase); },
    commit() { g.instanceCount = burstN + loops; mesh.visible = true; dirty(); },
    burst(p, v, life, s0, s1, kind, col, a, delay = 0) { put(head, p, v, life, [s0, s1, kind, 0], col, a, time.value + delay); head = (head + 1) % burstN; dirty(); },
    clear() { at.iD.array.fill(0); loops = 0; dirty(); } };
}
// ---------- Flammen: Tafeln zur Kamera, Form aus aufsteigendem Rauschen ----------
function createFlames(scene, time, n) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = 0;
  const at = instAttrs(g, [['iA', 4, n], ['iB', 4, n]]);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uTime: time, uBauRausch: SCHNELL.uBauRausch },
    vertexShader: `attribute vec4 iA, iB; uniform float uTime; varying vec3 vU; varying float vG;
      void main() { vec3 R = vec3( viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0] ), U = vec3( viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1] ), F = vec3( viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2] );
        vec3 up = normalize( vec3( .10, 1., .03 ) + U * .55 ); vG = iB.y; vU = vec3( position.xy, iB.x ); vec3 p;
        if ( iB.y > .5 ) p = iA.xyz + R * position.x * iA.w * 2.1 + U * ( position.y * 2. - 1. ) * iA.w * 2.1 + F * .3;           // Lichthof
        else p = iA.xyz + R * position.x * iA.w * .62 + up * ( position.y * 1.75 - .20 ) * iA.w + F * ( .25 + iB.z ) * iA.w * .5;
        gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`,
    fragmentShader: `uniform float uTime; varying vec3 vU; varying float vG; ${NOISE}
      void main() { float t = uTime + vU.z * 17.;
        if ( vG > .5 ) { vec2 q = vec2( vU.x, vU.y * 2. - 1. ); float f = .82 + .18 * fwN( vec3( t * 5., vU.z, 0. ) ); float g = max( exp( - dot( q, q ) * 4.5 ) - .012, 0. ); gl_FragColor = vec4( vec3( 1., .36, .07 ) * g * .50 * f, 0. ); return; }
        float y = vU.y, x = vU.x; x += ( fwN( vec3( vU.z * 9., y * 2.2 - t * 2.1, t * .5 ) ) - .5 ) * 1.1 * y;
        float n = fwN( vec3( x * 2.3 + vU.z * 31., y * 2.6 - t * 2.9, t * .55 ) ) * .62 + fwN( vec3( x * 5.4, y * 5.6 - t * 4.6, vU.z * 5. ) ) * .38;
        float w = mix( .74, .10, pow( max( y, 0. ), .8 ) ) * smoothstep( -.02, .12, y + .02 ); float d = 1. - abs( x ) / max( w, .02 );
        float h = d * 1.05 + ( n - .5 ) * 1.9 * ( .35 + y ) - y * .55; float a = smoothstep( .02, .20, h ); if ( a < .01 ) discard;
        float c = smoothstep( .05, .95, h + .18 - y * .35 ); vec3 col = mix( vec3( .85, .10, .012 ), vec3( 1.9, .62, .075 ), smoothstep( 0., .45, c ) ); col = mix( col, vec3( 3.1, 2.1, .85 ), smoothstep( .42, 1., c ) );
        gl_FragColor = vec4( col * a, a * .55 ); }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 7; scene.add(mesh); let k = 0;
  const put = (x, y, z, s, sd, glow, z2) => { if (k < n) { at.iA.setXYZW(k, x, y, z, s); at.iB.setXYZW(k++, sd, glow, z2, 0); } };
  return { mesh, reset() { k = 0; }, fire(p, s) { put(p[0], p[1], p[2], s, rnd(), 0, 0); put(p[0] + rnd(-.22, .22) * s, p[1] - .05 * s, p[2] + .1 * s, s * .66, rnd(), 0, .35); put(p[0], p[1] + .45 * s, p[2], s, rnd(), 1, 0); }, commit() { g.instanceCount = k; mesh.visible = k > 0; at.iA.needsUpdate = at.iB.needsUpdate = true; } };
}
// ---------- Trümmer beim Einsturz ----------
function createRubble(scene, n) {
  // Bruchsteine: ein Quader, von schiefen Ebenen angeschlagen, mit rauer Haut (keine runden Kugeln)
  const g = new THREE.IcosahedronGeometry(1, 3), p = g.attributes.position, v = new THREE.Vector3(), H = (x, y, z) => { const s = Math.sin(x * 12.9 + y * 78.2 + z * 37.7) * 43758.5; return s - Math.floor(s); };
  const cut = [[1, .10, .06, .92], [-1, .14, -.1, .86], [.08, 1, .12, .52], [-.12, -1, .06, .50], [.1, -.08, 1, .66], [-.06, .1, -1, .70], [.8, .7, .35, .84], [-.7, .45, .8, .80], [.5, -.7, -.7, .82], [-.6, .75, -.55, .86]].map(c => [new THREE.Vector3(c[0], c[1], c[2]).normalize(), c[3]]);
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let k = 1.3; for (const [c, d] of cut) k = Math.min(k, d / Math.max(v.dot(c), .01)); const q = x => Math.round(x * 60); k *= .955 + .075 * H(q(v.x), q(v.y), q(v.z)); p.setXYZ(i, v.x * k, v.y * k, v.z * k); } g.computeVertexNormals();
  const mesh = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: .92 }), n); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.count = 0; mesh.visible = false; scene.add(mesh);
  const c = new THREE.Color(); for (let i = 0; i < n; i++) mesh.setColorAt(i, c.setRGB(1, 1, 1));
  const S = [], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), s3 = new THREE.Vector3();
  const R = { mesh, frei: null, add(x, y, z, h, col, k) { for (let i = 0; i < k; i++) { if (S.length >= n) S.shift(); const a = rnd(0, 6.28), r = rnd(.5, 3.6), sp = rnd(1.5, 6); S.push({ x: x + Math.cos(a) * r, y: y + rnd(.2, .95) * h, z: z + Math.sin(a) * r, vx: Math.cos(a) * sp, vy: rnd(0, 6), vz: Math.sin(a) * sp, g: y, s: rnd(.12, .46), t: -rnd(0, .75), rx: rnd(0, 6), rz: rnd(0, 6), w: rnd(-7, 7), col: rnd() < .3 ? [.10, .07, .05] : col, v: rnd(.7, 1.1) }); } },
    clear() { S.length = 0; mesh.count = 0; mesh.visible = false; },
    update(dt) { if (!S.length) { mesh.visible = false; return; } let i = 0;
      for (let j = S.length - 1; j >= 0; j--) if (S[j].t > 9) S.splice(j, 1);
      for (const o of S) { o.t += dt; if (o.t > 0 && o.t < 6) { o.vy -= 19 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; o.rx += o.w * dt; o.rz += o.w * .7 * dt; const f = o.g + o.s * .45; if (o.y < f) { o.y = f; o.vy = Math.abs(o.vy) > 1.6 ? -o.vy * .28 : 0; o.vx *= .55; o.vz *= .55; o.w *= .5; } }
        const F = R.frei, k = o.t < 0 || F && (o.x - F.x) ** 2 + (o.z - F.z) ** 2 < F.r * F.r ? 0 : o.s * (1 - sm(7, 9, o.t)); M.compose(v.set(o.x, o.y, o.z), Q.setFromEuler(E.set(o.rx, 0, o.rz)), s3.setScalar(Math.max(k, 1e-4))); mesh.setMatrixAt(i, M); mesh.setColorAt(i++, c.setRGB(o.col[0] * o.v, o.col[1] * o.v, o.col[2] * o.v)); }
      mesh.count = i; mesh.visible = true; mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true; } }; return R;
}
// ---------- Bodenfleck: weicher Schatten und festgetretene Erde unter dem Haus ----------
function createGroundPatch(scene) {
  const g = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), at = instAttrs(g, [['iK', 2, MAX]]);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, blending: THREE.MultiplyBlending, premultipliedAlpha: true, uniforms: { uBauRausch: SCHNELL.uBauRausch },
    vertexShader: 'attribute vec2 iK; varying vec2 vU; varying vec2 vK; void main(){ vU = position.xz; vK = iK; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec2 vU; varying vec2 vK; ${NOISE} void main(){ float r = length(vU) + ( fwN( vec3( vU * 4., vK.y ) ) - .5 ) * .34 + ( fwN( vec3( vU * 13., vK.y ) ) - .5 ) * .10; if ( r > 1. ) discard; float a = smoothstep( 1., .52, r ) * vK.x; vec3 c = mix( vec3( .80, .72, .63 ), vec3( .50, .44, .40 ), smoothstep( .80, .5, r ) ); gl_FragColor = vec4( mix( vec3( 1. ), c, a * .85 ), 1. ); }` });
  const mesh = new THREE.InstancedMesh(g, m, MAX); mesh.frustumCulled = false; mesh.count = 0; mesh.renderOrder = 1; scene.add(mesh); return { mesh, at };
}

// ---------- Schutz: goldener Saum am Boden, solange die Kaserne unverwundbar ist ----------
function createShield(scene, time) {
  const g = SCHNELL.AN.schichten ? SCHNELL.ring(.62, .985) : new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), at = instAttrs(g, [['iK', 2, MAX]]);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5, blending: THREE.AdditiveBlending, uniforms: { uTime: time, uBauRausch: SCHNELL.uBauRausch, ...SANFT },
    vertexShader: 'attribute vec2 iK; varying vec2 vU, vK; varying vec3 vO; void main(){ vU = position.xz; vK = iK; vec4 o = instanceMatrix * vec4(position,1.); vO = o.xyz; gl_Position = projectionMatrix * viewMatrix * o; }',
    fragmentShader: `uniform float uTime; varying vec2 vU, vK; varying vec3 vO; ${NOISE} ${SANFT_GLSL} void main(){ float r = length( vU ), a = atan( vU.y, vU.x ), n = fwN( vec3( vU * 5., uTime * .35 + vK.y ) );
      float sr = ( r - .90 ) * 70., saum = exp( - sr * sr ), hof = smoothstep( .62, .90, r ) * smoothstep( .99, .90, r ) * .22, lauf = pow( .5 + .5 * sin( a * 3. - uTime * .7 + vK.y ), 6. );
      gl_FragColor = vec4( vec3( 1., .66, .24 ) * ( saum * ( .20 + .38 * lauf ) + hof * .6 * ( .35 + n ) ) * vK.x * sanft( vO ), 1. ); }` });
  const mesh = new THREE.InstancedMesh(g, m, MAX); mesh.frustumCulled = false; mesh.count = 0; mesh.renderOrder = 2; scene.add(mesh); return { mesh, at };
}

export function createBuildings({ scene: parent, quality = 'high', renderer = null, camera = null } = {}) {
  const group = new THREE.Group(); group.name = 'kasernen'; parent.add(group);
  const time = { value: 0 }, black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;
  const parts = createParticles(group, time, 420, 360), flames = createFlames(group, time, 260), rubble = createRubble(group, 110), patch = createGroundPatch(group), schutz = createShield(group, time);
  const kits = new Map(), recs = new Map(), pickables = [], warm = []; let arena = null; const masse = new Map(); let index = null, q = quality, sourcesDirty = true, lastSim = null, flagsOn = true;
  const loader = gltfLoader(), M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), S3 = new THREE.Vector3(), E = new THREE.Euler(), FR = new THREE.Frustum(), SP = new THREE.Sphere(), V = new THREE.Vector3();
  const pickGeo = new THREE.CylinderGeometry(4.6, 5.4, 1, 10).translate(0, .5, 0), pickMat = new THREE.MeshBasicMaterial();

  async function shrink(tex, max) {                                    // kleinere Bilder für schwache Rechner; Alpha (Teammaske) bleibt unangetastet
    const im = tex?.image; if (!im || im.width <= max || typeof createImageBitmap !== 'function') return;
    try { tex.image = await createImageBitmap(im, { resizeWidth: max, resizeHeight: max, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); im.close?.(); tex.needsUpdate = true; } catch (e) { /* dann eben groß */ }
  }
  async function loadModel(race, stage) {
    const gltf = await loader.loadAsync(new URL(`${race}_${stage}.glb`, DIR).href), nodes = { fire: [], flag: [], muzzle: [] }; let src = null;
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse(o => { if (o.isMesh && !src) src = o; const k = o.name.split('_')[0]; if (nodes[k] && !o.isMesh) { o.matrixWorld.decompose(P, Q, S3); E.setFromQuaternion(Q, 'YXZ'); nodes[k].push({ name: o.name, x: P.x, y: P.y, z: P.z, yaw: E.y, s: S3.x }); } });
    const mt = src.material; if (q === 'low') await Promise.all([shrink(mt.map, 1024), shrink(mt.normalMap, 1024)]); else if (q === 'medium') await shrink(mt.normalMap, 1024);
    for (const t of [mt.map, mt.normalMap]) if (t) t.anisotropy = q === 'low' ? 2 : 4;
    const geo = src.geometry; await inStuecken(bauKlein(geo)); const mesh = new THREE.InstancedMesh(geo, wallMaterial(mt, time, black), MAX), at = instAttrs(geo, [['iTeam', 4, MAX], ['iFx', 4, MAX]]); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.count = 0; mesh.visible = false; mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.name = `${race}_${stage}`; group.add(mesh);
    geo.computeBoundingBox(); const h = geo.boundingBox.max.y;
    // Brandstellen: Höhenkarte des Hauses von oben, daraus weit auseinanderliegende Punkte auf Dächern und Mauern
    const p = geo.attributes.position, ix = geo.index, N = 26, top = new Float32Array(N * N).fill(-1), A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), c = [];
    for (let i = 0; i < ix.count; i += 3) { A.fromBufferAttribute(p, ix.getX(i)); B.fromBufferAttribute(p, ix.getX(i + 1)); C.fromBufferAttribute(p, ix.getX(i + 2)); const n = Math.min(14, Math.ceil(Math.max(A.distanceTo(B), B.distanceTo(C), C.distanceTo(A)) / .45));
      for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) { const f = u / n, g = v / n, w = 1 - f - g, gx = Math.floor((A.x * w + B.x * f + C.x * g) * 2 + N / 2), gz = Math.floor((A.z * w + B.z * f + C.z * g) * 2 + N / 2); if (gx < 0 || gz < 0 || gx >= N || gz >= N) continue; const y = A.y * w + B.y * f + C.y * g; if (y > top[gx + gz * N]) top[gx + gz * N] = y; } }
    for (let k = 0; k < N * N; k++) { const y = top[k], x = (k % N + .5 - N / 2) / 2, z = (Math.floor(k / N) + .5 - N / 2) / 2; if (y > h * .2 && y < h * .68 && Math.hypot(x, z) < 4.8) c.push([x, y - .12, z]); }
    const spots = c.length ? [c.reduce((a, b) => b[1] - Math.hypot(b[0], b[2]) * .5 > a[1] - Math.hypot(a[0], a[2]) * .5 ? b : a)] : [[0, h * .5, 0]];
    while (spots.length < 6 && c.length) { let best = null, bd = -1; for (const a of c) { let d = 1e9; for (const s of spots) d = Math.min(d, (a[0] - s[0]) ** 2 + (a[2] - s[2]) ** 2 + .4 * (a[1] - s[1]) ** 2); if (d > bd) { bd = d; best = a; } } spots.push(best); }
    return { mesh, at, nodes, spots, h, tex: [mt.map, mt.normalMap, mt.roughnessMap, mt.emissiveMap].filter(Boolean), warm: false };
  }
  function flagMesh(tex, emblem) {
    const g = new THREE.PlaneGeometry(1, 1, 10, 12), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i), 1 - uv.getY(i));
    const pos = g.attributes.position; for (let i = 0; i < pos.count; i++) pos.setXYZ(i, uv.getX(i), uv.getX(i) - .5, 0);
    const n = MAX * 8, at = instAttrs(g, [['iPos', 4, n], ['iDir', 4, n], ['iCol', 4, n]]), ig = new THREE.InstancedBufferGeometry(); for (const k in g.attributes) ig.setAttribute(k, g.attributes[k]); ig.setIndex(g.index); ig.instanceCount = 0;
    const m = new THREE.Mesh(ig, flagMaterial(tex, emblem, time, false)); m.customDepthMaterial = flagMaterial(tex, emblem, time, true); m.castShadow = q !== 'low'; m.receiveShadow = true; m.frustumCulled = false; group.add(m); return { mesh: m, at, n, count: 0 };
  }
  async function load(a, b) {
    const o = Array.isArray(a) || a == null ? { races: a, onProgress: b } : a, tell = o.onProgress || b || (() => {}); if (arena && !o.races?.some(r => !arena.hatHalle(r))) return tell(1);
    index ||= await fetch(new URL('index.json', DIR)).then(r => r.ok ? r.json() : {}).catch(() => ({})); const have = Object.keys(index); if (!have.length) { console.warn('Kasernen: keine Modelle gefunden'); return; }
    const want = arena ? o.races.filter(r => !arena.hatHalle(r)) : o.races || have, list = [...new Set(want.map(r => index[r] ? r : have[0]))].filter(r => !kits.has(r)); let done = 0; const total = list.length * 5 || 1;
    await Promise.all(list.map(async r => {
      const kit = { race: r }; kits.set(r, kit);
      await Promise.all(STAGES.map(async s => { try { if (index[r].stages.includes(s)) kit[s] = await loadModel(r, s); } catch (e) { console.warn(`Kaserne ${r}_${s}: ${e.message}`); } tell(++done / total); }));
      try { const f = index[r].flags ? r : have.find(x => index[x].flags); const t = await new THREE.TextureLoader().loadAsync(lager?.bild(`assets/buildings/${f}_flags.webp`) || new URL(`${f}_flags.webp`, DIR).href); t.colorSpace = THREE.NoColorSpace; t.premultiplyAlpha = false; t.anisotropy = 4; kit.flags = flagMesh(t, new THREE.Color(...(index[r].emblem || [.85, .8, .65]))); } catch (e) { console.warn('Fahnen ' + r + ': ' + e.message); }
      tell(++done / total);
    }));
    warm.done = false; sourcesDirty = true; tell(1);
  }
  // ---------- Bauten aus der Arena: je Kaserne vier Gruppen (Stufen und Ruine), Ruß und Treffer über die Tönung ----------
  const BOX = new THREE.Box3(), FARBE = new THREE.Color();
  function halle(r, stage) {
    if (!arena) return null; const have = (r.bau ||= {})[stage]; if (have !== undefined) return have;
    const g = arena.halle(r.race, stage, r.team); if (!g) return r.bau[stage] = null;
    g.visible = false; group.add(g); g.position.set(0, 0, 0); g.updateMatrixWorld(true); g.traverse(o => { o.matrixAutoUpdate = false; }); const key = r.race + stage; let m = masse.get(key);
    if (!m) {                                                            // Höhe und Brandstellen einmal je Bauart: Mitten der Teile, weit auseinander
      BOX.setFromObject(g); const h = BOX.max.y, c = []; m = { h, spots: [[0, h * .5, 0]], nodes: { fire: [], flag: [], muzzle: [] } };
      for (const k of g.children) { k.geometry.computeBoundingBox(); k.geometry.boundingBox.getCenter(V); const mid = V.clone(); for (let i = 0; i < k.count; i++) { k.getMatrixAt(i, M); V.copy(mid).applyMatrix4(M); if (V.y > h * .3 && V.y < h * .8 && Math.hypot(V.x, V.z) < 5.2) c.push([V.x, V.y, V.z]); } }
      if (c.length) m.spots = [c.reduce((a, b) => b[1] > a[1] ? b : a)];
      while (m.spots.length < 6 && c.length) { let best = null, bd = -1; for (const a of c) { let d = 1e9; for (const s of m.spots) d = Math.min(d, (a[0] - s[0]) ** 2 + (a[2] - s[2]) ** 2 + .4 * (a[1] - s[1]) ** 2); if (d > bd) { bd = d; best = a; } } m.spots.push(best); }
      masse.set(key, m);
    }
    const b = { g, m, ton: 1, farben: g.children.map(k => k.instanceColor ? k.instanceColor.array.slice() : null) }; return r.bau[stage] = b;
  }
  const zeig = (b, r, k, sy, ox, dy, ton, tilt = 0) => {
    const g = b.g, x = r.x + ox, y = r.y + dy; g.visible = true; if (g.position.x !== x || g.position.y !== y || g.position.z !== r.z || g.scale.x !== k || g.scale.y !== sy || b.tilt !== tilt || b.yaw !== r.yaw) { b.tilt = tilt; b.yaw = r.yaw; g.position.set(x, y, r.z); g.rotation.set(tilt, r.yaw, tilt * .6, 'YXZ'); g.scale.set(k, sy, k); g.updateMatrix(); } ton = Math.round(ton * 20) / 20; if (ton === b.ton) return; b.ton = ton;
    const warm = 1 - Math.max(0, 1 - ton) * .12; g.children.forEach((o, i) => { const f = b.farben[i]; if (!f) return; const a = o.instanceColor.array; for (let j = 0; j < f.length; j += 3) { a[j] = f[j] * ton; a[j + 1] = f[j + 1] * ton * warm; a[j + 2] = f[j + 2] * ton * warm * warm; } o.instanceColor.needsUpdate = true; });
  };
  function abbauen() { for (const r of recs.values()) for (const b of Object.values(r.bau || {})) if (b) { b.g.removeFromParent(); for (const o of b.g.children) o.dispose(); } }
  /** Bild einer Kaserne aus der Arena; false = es gibt dort keine */
  function zeichne(r) {
    const jetzt = halle(r, r.down ? 'ruin' : r.stage); if (!jetzt) return false; for (const b of Object.values(r.bau)) if (b) b.g.visible = false; if (!r.visible) return true;
    const ton = (1 - r.char * .85) * (1 + r.flash * .7);
    if (r.down) {
      const T = r.fall < 0 ? 9 : r.fall;
      if (T < FALL_T) { const alt = halle(r, r.stage), k = T / FALL_T; if (alt) zeig(alt, r, 1 + .05 * k, 1 - .12 * k, (1 - k) * .10 * Math.sin(T * 71), -k * k * alt.m.h * 1.02, 1 - .5 * k, .16 * k * k); }
      const g = sm(.75, 1.7, T); if (g > 0) zeig(jetzt, r, .92 + .08 * g, Math.max(.02, g), 0, 0, .9);
    } else if (r.t < BUILD_T) {
      const u = r.t / BUILD_T, alt = r.from && halle(r, r.from); if (alt && alt !== jetzt && u < .42) { const e = u / .42; zeig(alt, r, 1 - .06 * e * e, 1, .04 * Math.sin(r.t * 80), -e * e * alt.m.h * .8, ton); }
      const v = sm(.12, .82, u), o = clamp((u - .25) / .75, 0, 1), pop = Math.sin(o * Math.PI * 1.5) * (1 - o); if (v > .01) zeig(jetzt, r, 1 + .04 * pop, (.3 + .7 * v) * (1 + .07 * pop), 0, (v - 1) * jetzt.m.h * .3, ton * (1 + .5 * (1 - v)));   // wächst vom Boden aus; nur hochgeschoben schwebten kleine Dächer und Fahnen allein in der Luft
    } else zeig(jetzt, r, 1, 1, 0, 0, ton);
    return true;
  }
  /** Maße (Höhe, Brandstellen, Mündung) der Kaserne, egal woher sie kommt */
  const form = (r, stage) => halle(r, stage)?.m || model(r.race, stage);

  /** Modell für Volk und Stufe; Ersatz: niedrigere Stufe, dann anderes Volk. */
  function model(race, stage) {
    const k = kits.get(race); if (k?.[stage]) return k[stage]; if (stage !== 'ruin') for (let s = +stage; s >= 1; s--) if (k?.[s]) return k[s];
    for (const o of kits.values()) if (o[stage]) return o[stage]; return null;
  }
  const kitOf = race => kits.get(race) || kits.values().next().value;

  // ---------- Momente ----------
  function dustRing(r, n, y0, sp, size, col, a, delay = 0) { for (let i = 0; i < n; i++) { const t = i / n * 6.283 + rnd(-.2, .2), d = rnd(2.8, 4.6); parts.burst([r.x + Math.cos(t) * d, r.y + y0 + rnd(0, .6), r.z + Math.sin(t) * d], [Math.cos(t) * sp * rnd(.6, 1.2), rnd(.6, 2.2), Math.sin(t) * sp * rnd(.6, 1.2)], rnd(1.1, 2.1), size * .4, size * rnd(.8, 1.3), 1, col, a, delay + rnd(0, .25)); } }
  const DUST = [.36, .31, .25], SOOT = [.045, .042, .042];
  function startUpgrade(r, to) {
    r.from = r.stage; r.stage = to; r.t = 0; r.fall = -1; sourcesDirty = true; SCHNELL.uDampf.value.set(r.x, r.z, 10, time.value); dustRing(r, 34, .3, 6.5, 3.0, DUST, .95); dustRing(r, 22, 1.2, 3.2, 3.4, DUST, .85, .15); dustRing(r, 14, .2, 5, 2.8, DUST, .7, .7);
    for (let i = 0; i < 34; i++) { const a = rnd(0, 6.283), d = rnd(2, 5); parts.burst([r.x + Math.cos(a) * d, r.y + rnd(0, 3), r.z + Math.sin(a) * d], [0, rnd(2, 5.5), 0], rnd(.8, 1.7), .16, .03, 3, [2.6, 1.5, .5], 1, rnd(.1, .8)); }
  }
  function startFall(r) {
    if (r.down) return; r.down = true; r.fall = 0; r.from = null; r.t = 9; sourcesDirty = true; const m = form(r, r.stage), h = m?.h || 8, col = index?.[r.race]?.rubble || [.42, .37, .30];
    SCHNELL.uDampf.value.set(r.x, r.z, 11, time.value); rubble.add(r.x, r.y, r.z, h, arena ? col.map(c => c * .42) : col, 46); dustRing(r, 30, .3, 8.5, 3.6, DUST, .8, .25); dustRing(r, 22, 1.5, 4, 4.2, DUST, .7, .7);
    for (let i = 0; i < 16; i++) parts.burst([r.x + rnd(-3, 3), r.y + rnd(1, h * .7), r.z + rnd(-3, 3)], [rnd(-1, 1), rnd(1, 4), rnd(-1, 1)], rnd(1.6, 3), 1.5, rnd(3.4, 5), 1, i % 3 ? DUST : SOOT, .75, rnd(.1, 1.1));
    for (let i = 0; i < 46; i++) { const a = rnd(0, 6.283); parts.burst([r.x + rnd(-2.5, 2.5), r.y + rnd(1, h * .6), r.z + rnd(-2.5, 2.5)], [Math.cos(a) * rnd(1, 6), rnd(3, 9), Math.sin(a) * rnd(1, 6)], rnd(.8, 1.8), .13, .04, 2, [3.2, 1.2, .25], 1, rnd(.0, .8)); }
  }
  const world = (r, p, k = 1) => { const c = Math.cos(r.yaw), s = Math.sin(r.yaw); return [r.x + (p[0] * c + p[2] * s) * k, r.y + p[1] * k, r.z + (p[2] * c - p[0] * s) * k]; };
  function smoke(p, n, life, s0, s1, col, a, rise = 1.7) { n = Math.max(3, Math.round(n * (q === 'low' ? .5 : 1))); for (let i = 0; i < n; i++) parts.loop([p[0] + rnd(-.25, .25), p[1], p[2] + rnd(-.25, .25)], [rnd(.1, .4), rise * rnd(.85, 1.15), rnd(-.15, .15)], life * rnd(.9, 1.1), s0, s1, 0, col, a, i / n + rnd(0, .06)); }
  function sparks(p, n, s) { if (q === 'low') n >>= 1; for (let i = 0; i < n; i++) parts.loop([p[0] + rnd(-.3, .3) * s, p[1], p[2] + rnd(-.3, .3) * s], [rnd(-.3, .5), rnd(1.4, 2.8), rnd(-.3, .3)], rnd(1.1, 2.2), .075, .02, 2, [3., 1.1, .22], .9, rnd()); }
  function rebuildSources() {
    sourcesDirty = false; parts.reset(); flames.reset(); const keep = seed; seed = 4711;
    for (const r of recs.values()) {
      const m = form(r, r.down ? 'ruin' : r.stage); if (!m) continue; if (r.down && r.fall >= 0 && r.fall < 1.0) continue; if (r.t < .75) continue;
      for (const f of m.nodes.fire) { const p = world(r, [f.x, f.y, f.z]); flames.fire(p, f.s); if (f.s > .6) { smoke([p[0], p[1] + f.s * 1.1, p[2]], 5, 3.2, .25 * f.s, 1.05 * f.s, SOOT, r.down ? .5 : .28, 1.9); sparks(p, 4, f.s); } }
      if (r.down) { smoke(world(r, [0, 1.2, 0]), 12, 6, .9, 3.4, [.06, .056, .055], .55, 1.9); continue; }
      const lv = r.dmg, sp = m.spots.map(s => world(r, s)); if (!lv) continue;
      const nf = [0, 1, 3, 5][lv], ns = [0, 2, 4, 6][lv], big = [0, .9, 1.2, 1.5][lv];
      for (let i = 0; i < ns && i < sp.length; i++) smoke(sp[i], lv > 1 ? 10 : 8, 4.4, .6 * big, 2.3 * big, SOOT, .62 + .12 * lv, 2.0);
      for (let i = 0; i < nf && i < sp.length; i++) { flames.fire(sp[i], big * (1.25 - i * .10)); sparks(sp[i], 3 + lv, big); }
    }
    seed = keep; parts.commit(); flames.commit();
  }
  function rec(b) {
    let r = recs.get(b.id); if (r) return r; const yaw = b.yaw ?? Math.atan2(-b.x, -b.z), y = heightAt(b.x, b.z);
    r = { id: b.id, team: b.team, race: b.race, x: b.x, y, z: b.z, yaw, stage: stageOf(b.tier), from: null, t: 9, fall: -1, down: !b.alive, dmg: 0, flash: 0, shield: b.invulnerable ? 1 : 0, char: 0, seed: (b.id * 7.31) % 19, visible: true }; recs.set(b.id, r);
    const p = new THREE.Mesh(pickGeo, pickMat); p.position.set(b.x, y, b.z); p.scale.y = 6; p.visible = false; p.userData.barracksId = b.id; p.updateMatrixWorld(); group.add(p); pickables.push(p); r.pick = p; sourcesDirty = true; return r;
  }
  function clear() { abbauen(); for (const p of pickables) p.removeFromParent(); pickables.length = 0; recs.clear(); rubble.clear(); parts.clear(); SCHNELL.uDampf.value.w = -99; sourcesDirty = true; }
  function setMatch(sim) { clear(); lastSim = sim; if (arena && sim) for (const b of sim.barracks) { const r = rec(b); for (const s of STAGES) halle(r, s); } }

  function push(m, r, sx, sy, ox, dy, clip, char, tilt = 0) {
    if (!m || m.mesh.count >= MAX) return; const i = m.mesh.count++; E.set(tilt, r.yaw, tilt * .6, 'YXZ'); M.compose(P.set(r.x + ox, r.y + dy, r.z), Q.setFromEuler(E), S3.set(sx, sy, sx)); m.mesh.setMatrixAt(i, M);
    const c = TEAM_CLOTH[r.team] || TEAM_CLOTH[0]; m.at.iTeam.setXYZW(i, c.r, c.g, c.b, char); m.at.iFx.setXYZW(i, r.shield, clip, r.seed, r.flash); m.warm = true;
  }
  function pushFlags(m, r, k, dy) {
    const f = kitOf(r.race)?.flags; if (!f || !flagsOn || !m) return; const c = TEAM_CLOTH[r.team] || TEAM_CLOTH[0], dim = 1 - .55 * r.char;
    for (const n of m.nodes.flag) { if (f.count >= f.n) return; const w = world(r, [n.x, n.y, n.z], k), i = f.count++, a = r.yaw + n.yaw; f.at.iPos.setXYZW(i, w[0], w[1] + dy, w[2], (r.seed * 3.1 + i * 1.7) % 20); f.at.iDir.setXYZW(i, Math.sin(a), 0, Math.cos(a), n.s * k); f.at.iCol.setXYZW(i, c.r * dim, c.g * dim, c.b * dim, n.name.includes('pennant') ? 1 : 0); }
  }

  let alle = false;   // auch Bauten außerhalb des Bildes aufstellen (Höhenbild der Flut)
  const alleBauen = (sim, t) => { alle = true; try { update(sim, t, 0); } finally { alle = false; } };
  function update(sim, t, dt) {
    if (!sim) return; if (sim !== lastSim) setMatch(sim); dt = Math.min(dt || 0, .1); time.value = t;
    for (const k of kits.values()) { for (const s of STAGES) if (k[s]) k[s].mesh.count = 0; if (k.flags) k.flags.count = 0; }
    if (camera) FR.setFromProjectionMatrix(M2.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); let np = 0, ns = 0;
    for (const b of sim.barracks) {
      const r = rec(b), st = stageOf(b.tier); if (!b.alive && !r.down) startFall(r); else if (b.alive && st !== r.stage && r.t >= BUILD_T) startUpgrade(r, st);
      const f = b.hp / b.maxHp, lv = b.alive ? f < .15 ? 3 : f < .30 ? 2 : f < .60 ? 1 : 0 : 0; if (lv !== r.dmg) { r.dmg = lv; sourcesDirty = true; }
      const ch = b.alive ? clamp((.75 - f) * .95, 0, .62) : .5; r.char += (ch - r.char) * Math.min(1, dt * 1.5); r.shield += ((b.invulnerable && b.alive ? 1 : 0) - r.shield) * Math.min(1, dt * 1.2); r.flash = Math.max(0, r.flash - dt * 4.5);
      const t0 = r.t; if (r.t < 9) r.t = Math.min(9, r.t + dt); if (t0 < .75 && r.t >= .75) sourcesDirty = true; if (r.fall >= 0 && r.fall < 9) { const a = r.fall; r.fall = Math.min(9, r.fall + dt); if (a < 1 && r.fall >= 1) sourcesDirty = true; }
      r.visible = true; if (camera && !alle) { SP.center.set(r.x, r.y + 5, r.z); SP.radius = 15; r.visible = FR.intersectsSphere(SP); } const fertig = zeichne(r); if (!r.visible) continue;
      if (r.shield > .01 && !r.down) { schutz.mesh.setMatrixAt(ns, M.compose(P.set(r.x, r.y + .08, r.z), Q.identity(), S3.set(7.4, 1, 7.4))); schutz.at.iK.setXY(ns++, r.shield, r.seed); }
      if (np < MAX) { patch.mesh.setMatrixAt(np, M.compose(P.set(r.x, r.y + .05, r.z), Q.setFromEuler(E.set(0, r.yaw, 0)), S3.set(8.6, 1, 8.6))); patch.at.iK.setXY(np++, 1, r.seed); }
      if (fertig) r.pick.scale.y = r.down ? 2.5 : Math.min(form(r, r.stage).h, 9);
      else if (r.down) {
        const ruin = model(r.race, 'ruin'), T = r.fall < 0 ? 9 : r.fall;
        if (T < FALL_T) {                                                 // sackt ein, kippt leicht, bebt
          const m = model(r.race, r.stage), k = T / FALL_T, d = k * k * (m ? m.h * 1.02 : 8), j = (1 - k) * .10 * Math.sin(T * 71); push(m, r, 1 + .05 * k, 1 - .12 * k, j, -d, 99, Math.max(r.char, .45 * k), .16 * k * k); if (k < .5) pushFlags(m, r, 1, -d);
        }
        const g = sm(.75, 1.7, T); if (g > 0) push(ruin, r, .92 + .08 * g, Math.max(.02, g), 0, 0, 99, .30); r.pick.scale.y = 2.5;
      } else {
        const m = model(r.race, r.stage); let k = 1, sy = 1, clip = 99;
        if (r.t < BUILD_T) { const u = r.t / BUILD_T, old = r.from && model(r.race, r.from); if (old && u < .42) { const e = u / .42; push(old, r, 1 - .10 * e * e, 1 - .30 * e * e, .04 * Math.sin(r.t * 80), 0, 99, r.char); }
          const v = sm(.12, .82, u); clip = v * ((m?.h || 9) + 2.4) - .6; const o = clamp((u - .25) / .75, 0, 1), pop = Math.sin(o * Math.PI * 1.5) * (1 - o); k = 1 + .055 * pop; sy = 1 + .10 * pop; if (u >= .82) clip = 99; }
        push(m, r, k, sy, 0, 0, clip, r.char); if (r.t > .8) pushFlags(m, r, k, 0); r.pick.scale.y = Math.min(m?.h || 6, 9);
      }
    }
    schutz.mesh.count = ns; schutz.mesh.visible = ns > 0; schutz.mesh.instanceMatrix.needsUpdate = schutz.at.iK.needsUpdate = true;
    patch.mesh.count = np; patch.mesh.visible = np > 0; patch.mesh.instanceMatrix.needsUpdate = patch.at.iK.needsUpdate = true;
    for (const k of kits.values()) { for (const s of STAGES) { const m = k[s]; if (!m) continue; m.mesh.visible = m.mesh.count > 0; if (m.mesh.count) m.mesh.instanceMatrix.needsUpdate = m.at.iTeam.needsUpdate = m.at.iFx.needsUpdate = true; }
      if (k.flags) { k.flags.mesh.geometry.instanceCount = k.flags.count; k.flags.mesh.visible = k.flags.count > 0; for (const a of ['iPos', 'iDir', 'iCol']) k.flags.at[a].needsUpdate = true; } }
    if (sourcesDirty) rebuildSources(); rubble.update(dt); { const d = SCHNELL.uDampf.value, a = time.value - d.w; SCHNELL.uDampfK.value = a < 0 ? 0 : sm(0, .35, a) * (1 - sm(2.2, 4.2, a)); }
    // Bilder der nächsten Stufe vorab auf die Grafikkarte, je Bild eines: kein Ruckler beim Ausbau
    if (renderer) { if (!warm.length && !warm.done) { for (const s of ['1', '2', 'ruin', '3']) for (const k of kits.values()) if (k[s]) warm.push(...k[s].tex); warm.done = true; } if (warm.length) { try { renderer.initTexture(warm.shift()); } catch (e) { warm.length = 0; } } }
  }
  function handle(e, sim) {
    if (e.type === 'barracksHit') { const r = recs.get(e.id); if (r && !r.down) { r.flash = Math.min(.8, r.flash + .35); const a = Math.atan2(e.x - r.x, e.z - r.z) || 0; if (rnd() < .5) parts.burst([r.x + Math.sin(a) * 4.4, r.y + rnd(.8, 2.4), r.z + Math.cos(a) * 4.4], [Math.sin(a) * 1.5, 1.4, Math.cos(a) * 1.5], .8, .3, 1.0, 1, DUST, .5); } }
    else if (e.type === 'barracksDown') { const r = recs.get(e.id); if (r) startFall(r); }
    // Ausbau und Schildende liest update() direkt aus sim.barracks
  }
  const api = { group, pickables, load,
    /** Kreis { x, z, r }, in dem keine Bruchsteine zu sehen sind (Bühne einer Szene), null hebt ihn auf */
    freihalten(o) { rubble.frei = o; },
    /** Bauten aus der Arena nehmen; vor dem Entladen der Arena mit null rufen */
    setArena(a) { if (a === arena) return; clear(); masse.clear(); lastSim = null; arena = a; },
    update, alleBauen, handle, setMatch, clear,
    muzzle(id, out = new THREE.Vector3(), nr = 0) { const r = recs.get(id); if (!r) return null; const m = form(r, r.stage), n = m?.nodes.muzzle; const p = n?.length ? n[nr % n.length] : { x: 0, y: (m?.h || 6) * .72, z: 1.2 }; const w = world(r, [p.x, p.y, p.z]); return out.set(w[0], w[1], w[2]); },
    top(id) { const r = recs.get(id); if (!r) return 0; return r.y + (r.down ? 2.5 : (form(r, r.stage)?.h || 6)); },
    setQuality(n) { q = n; for (const k of kits.values()) if (k.flags) k.flags.mesh.castShadow = n !== 'low'; sourcesDirty = true; },
    get races() { return [...kits.keys()]; }, recs };
  return api;
}
