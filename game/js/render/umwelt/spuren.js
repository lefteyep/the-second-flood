// Spurenkarte: eine Draufsicht der Arena, in die Einschläge Ruß, Glut, Reif und Nässe malen. Verblasst von selbst.
import * as THREE from 'three';
import { MAP } from '../../shared/map.js';
import { uni, DREH, RAUSCH } from './glsl.js';
const N = 24, TAKT = .1; // Flecken je Bild, Sekunden zwischen zwei Verblass-Schritten
export function createSpuren(R, groesse) {
  const rt = new THREE.WebGLRenderTarget(groesse, groesse, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); rt.texture.name = 'spurenkarte'; uni.uUT.value = rt.texture;
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sz = new THREE.Scene(), leer = new THREE.Color(0), altF = new THREE.Color();
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = new THREE.InstancedBufferAttribute(new Float32Array(N * 2 * 4), 4), B = new THREE.InstancedBufferAttribute(new Float32Array(N * 2 * 4), 4); g.setAttribute('sA', A); g.setAttribute('sB', B); g.instanceCount = 0;
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    vertexShader: `attribute vec4 sA,sB; varying vec2 p,w; varying vec4 c; varying float s; flat varying float in_; void main(){ p=position.xy; w=sA.xy+p*sA.z; s=abs(sA.w); in_=sA.w; c=sB; gl_Position=vec4(w/${MAP.half.toFixed(1)},0.,1.); }`,
    fragmentShader: `varying vec2 p,w; varying vec4 c; varying float s; flat varying float in_; ${RAUSCH} void main(){ float l=dot(w,w); if(in_>0.?l>${(DREH * DREH).toFixed(1)}:l<${(DREH * DREH).toFixed(1)}) discard;
      float r=length(p), a=atan(p.y,p.x), z=uV(vec2(cos(a),sin(a))*3.1+s*7.)*.55+uV(vec2(cos(a),sin(a))*8.3+s*3.)*.45, q=r/(.52+.48*z); vec4 o=c*vec4(smoothstep(1.,.25,q),smoothstep(.72,.1,q),smoothstep(1.02,.5,q)*(.75+.25*z),smoothstep(1.,.3,q)); if(max(max(o.r,o.g),max(o.b,o.a))<.004) discard; gl_FragColor=o; }` });
  const flecken = new THREE.Mesh(g, m); flecken.frustumCulled = false; sz.add(flecken);
  const sz2 = new THREE.Scene(), ab = new THREE.ShaderMaterial({ uniforms: { k: { value: new THREE.Vector4() } }, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.ReverseSubtractEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'uniform vec4 k; void main(){ gl_FragColor=k; }' });
  const voll = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), ab); voll.frustumCulled = false; sz2.add(voll);
  let n = 0, uhr = 0, schritt = 0, lebt = 0;
  const malen = (s, c) => { const t = R.getRenderTarget(), a = R.autoClear; R.autoClear = false; R.setRenderTarget(rt); R.render(s, c); R.setRenderTarget(t); R.autoClear = a; };
  const S = {
    leeren() { const t = R.getRenderTarget(); R.getClearColor(altF); const a = R.getClearAlpha(); R.setRenderTarget(rt); R.setClearColor(leer, 0); R.clear(true, false, false); R.setClearColor(altF, a); R.setRenderTarget(t); n = 0; lebt = 0; },
    /** Fleck am Weltpunkt; russ, glut, frost, nass je 0..1 */
    fleck(x, z, r, russ, glut, frost, nass) {
      const c = uni.uUR.value.x, s = uni.uUR.value.y, l = Math.hypot(x, z), z0 = .001 + Math.random();
      const put = (X, Z, drin) => { if (n >= N * 2) return; A.setXYZW(n, X, Z, r, drin ? z0 : -z0); B.setXYZW(n, russ, glut, frost, nass); n++; };
      if (l - r < DREH) put(x * c - z * s, x * s + z * c, true); if (l + r > DREH) put(x, z, false); lebt = 75;
    },
    update(dt) {
      if (n) { g.instanceCount = n; A.needsUpdate = B.needsUpdate = true; malen(sz, cam); n = 0; }
      if (lebt <= 0) return; lebt -= dt; uhr += dt; if (uhr < TAKT) return; uhr = Math.min(uhr - TAKT, TAKT); schritt++;
      // Ruß etwa 50 s, Glut 5 s, Reif 13 s, Nässe 25 s
      ab.uniforms.k.value.set(schritt % 2 ? 0 : 1.01 / 255, 5.01 / 255, 2.01 / 255, 1.01 / 255); malen(sz2, cam);
    },
    dispose() { rt.dispose(); g.dispose(); m.dispose(); ab.dispose(); voll.geometry.dispose(); if (uni.uUT.value === rt.texture) uni.uUT.value = null; },
  };
  S.leeren(); return S;
}
