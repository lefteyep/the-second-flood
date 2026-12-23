// Wasser der Sonnenuhr: echte Wellenrechnung auf kleinem Raster. Ringe laufen, prallen am Rand und am Sockel ab und klingen aus.
import * as THREE from 'three';
import { uni, LICHT } from './glsl.js';
const N = 160, HALB = 2.8, TAKT = 1 / 60, ND = 8;
export function createBecken(R) {
  const o = { type: THREE.HalfFloatType, format: THREE.RGFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
  let a = new THREE.WebGLRenderTarget(N, N, o), b = new THREE.WebGLRenderTarget(N, N, o);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sz = new THREE.Scene(), tr = Array.from({ length: ND }, () => new THREE.Vector4()), warte = [];
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { t: { value: null }, tr: { value: tr }, nt: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `varying vec2 v; uniform sampler2D t; uniform vec4 tr[${ND}]; uniform int nt; const float px=${(1 / N).toFixed(6)};
      vec2 g(vec2 q,vec2 s){ float r=length(q-.5)*${(HALB * 2).toFixed(2)}; return r>2.72||r<.66?s:texture2D(t,q).rg; } // Wand wirft zurück
      void main(){ vec2 s=texture2D(t,v).rg; float r=length(v-.5)*${(HALB * 2).toFixed(2)}; if(r>2.78||r<.6){ gl_FragColor=vec4(0.); return; }
      float l=g(v+vec2(px,0.),s).r+g(v-vec2(px,0.),s).r+g(v+vec2(0.,px),s).r+g(v-vec2(0.,px),s).r-4.*s.r; float w=(s.g+l*.42)*.9945, h=(s.r+w)*.9992; vec2 p=(v-.5)*${(HALB * 2).toFixed(2)};
      for(int i=0;i<${ND};i++){ if(i>=nt) break; vec2 d=p-tr[i].xy; float q=dot(d,d)/(tr[i].z*tr[i].z); h+=tr[i].w*(1.-q)*exp(-q*1.6); } gl_FragColor=vec4(clamp(h,-.5,.5),w,0.,1.); }` });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; sz.add(q);
  const U = { uBK: { value: a.texture }, uBL: { value: Array.from({ length: 8 }, () => new THREE.Vector4()) } };
  let uhr = 0, wach = 0, tropf = 1; const leer = () => { const t = R.getRenderTarget(); for (const x of [a, b]) { R.setRenderTarget(x); R.setClearColor(0x000000, 0); R.clear(true, false, false); } R.setRenderTarget(t); };
  { const c = R.getClearColor(new THREE.Color()), al = R.getClearAlpha(); leer(); R.setClearColor(c, al); }
  const B = {
    /** hängt sich an den Wasserstoff der Arena */
    patch(s) {
      if (s.userData.umwelt || !s.fragmentShader.includes('float welle(vec2 x)') || !s.fragmentShader.includes('vec3 nn=normalize(')) return false; s.userData.umwelt = 'wasser'; Object.assign(s.uniforms, uni, U);
      s.vertexShader = s.vertexShader.replace('varying vec3 p,c;', 'varying vec3 p,c,uW;').replace('p=position;', 'p=position; uW=(modelMatrix*vec4(position,1.)).xyz;');
      s.fragmentShader = `varying vec3 uW; uniform sampler2D uBK; ${LICHT}\n` + s.fragmentShader.replace('vec3 nn=normalize(', `vec2 bu=p.xz/${(HALB * 2).toFixed(2)}+.5; float bp=${(1 / N).toFixed(6)}, bh=texture2D(uBK,bu).r; vec2 bg=vec2(texture2D(uBK,bu+vec2(bp,0.)).r-texture2D(uBK,bu-vec2(bp,0.)).r,texture2D(uBK,bu+vec2(0.,bp)).r-texture2D(uBK,bu-vec2(0.,bp)).r); g+=bg*15.; vec3 nn=normalize(`)
        .replace('gl_FragColor=vec4(k,1.);', `k*=1.+clamp(dot(bg,-normalize(s.xz))*26.,-.55,1.1); k+=vec3(.30,.36,.38)*smoothstep(.03,.16,bh+length(bg)*1.2)*.7; // Schaum auf hohen Kämmen
        if(uUN>0){ vec3 V=normalize(cameraPosition-uW), N=vec3(0.,1.,0.); N=normalize(vec3(nn.x*1.6,1.,nn.z*1.6)); k+=uLicht(uW,N,.5)*(k*.8+.012)+uGlanz(uW,N,V,.22)*.35; } gl_FragColor=vec4(k,1.);`);
      s.needsUpdate = true; return true;
    },
    /** Störung in Beckenkoordinaten */
    tropfen(x, z, r, h) { if (warte.length < 40) warte.push([x, z, r, h]); wach = 14; },
    update(dt) {
      if ((tropf -= dt) < 0) { tropf = .7 + Math.random() * 1.6; const w = Math.random() * 6.28, r = 1 + Math.random() * 1.5; B.tropfen(Math.cos(w) * r, Math.sin(w) * r, .11, .035); }
      if (wach <= 0) return; wach -= dt; uhr += Math.min(dt, .05); const t = R.getRenderTarget();
      for (let k = 0; uhr >= TAKT && k < 3; k++) { uhr -= TAKT; const n = Math.min(ND, warte.length); for (let i = 0; i < n; i++) tr[i].fromArray(warte[i]); warte.splice(0, n); m.uniforms.nt.value = n; m.uniforms.t.value = a.texture; R.setRenderTarget(b); R.render(sz, cam);[a, b] = [b, a]; U.uBK.value = a.texture; }
      R.setRenderTarget(t);
    },
    dispose() { a.dispose(); b.dispose(); m.dispose(); q.geometry.dispose(); },
  };
  return B;
}
