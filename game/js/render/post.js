// Bild: HDR mit Kantenglättung -> Umgebungsschatten -> dezentes Leuchten -> ACES, Farbstimmung, Schärfe, Vignette.
import * as THREE from 'three';

const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const pass = (fs, uniforms, extra) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;\n' + fs, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra });
const U = v => ({ value: v });

export const QUALITY = {
  low:    { samples: 2, ao: 0,  bloom: 4, maxDpr: 1,   scale: 0.80, sharpen: 0.60, pixel: 1.4e6 },
  medium: { samples: 2, ao: 6,  bloom: 5, maxDpr: 1.5, scale: 0.80, sharpen: 0.60, pixel: 2.2e6 },
  high:   { samples: 4, ao: 11, bloom: 6, maxDpr: 2,   scale: 1.0,  sharpen: 0.50, pixel: 4.2e6 }   // pixel = Rechenauflösung zum Start, danach zählt die gemessene Zeit,
};
const STEPS = [1, 0.88, 0.76, 0.66, 0.56];

export function createPost(renderer, { quality = 'high' } = {}) {
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.BufferGeometry(), null);
  quad.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  quad.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); quad.frustumCulled = false;
  const draw = (m, rt) => { quad.material = m; renderer.setRenderTarget(rt); renderer.render(quad, cam); };
  const hdr = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o });

  // Umgebungsschatten aus der Tiefe, halbe Auflösung
  const aoMat = pass(`
    uniform sampler2D tDepth; uniform mat4 iproj; uniform vec2 px; uniform float radius, projY; uniform int taps;
    vec3 P(vec2 c){ float z = textureLod(tDepth, c, 0.).r; vec4 q = iproj * vec4(vec3(c, z)*2.-1., 1.); return q.xyz/q.w; }
    void main(){
      float z0 = textureLod(tDepth, u, 0.).r; if (z0 >= .99999) { gl_FragColor = vec4(1., 1e4, 0., 1.); return; }
      vec3 p = P(u);
      vec3 l = P(u-vec2(px.x,0.)), r = P(u+vec2(px.x,0.)), d = P(u-vec2(0.,px.y)), t = P(u+vec2(0.,px.y));
      vec3 dx = abs(r.z-p.z) < abs(p.z-l.z) ? r-p : p-l, dy = abs(t.z-p.z) < abs(p.z-d.z) ? t-p : p-d;
      vec3 n = normalize(cross(dx, dy));
      float phi = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
      float rs = radius * projY / -p.z, o = 0.;
      vec2 asp = vec2(px.x/px.y, 1.);
      for (int i = 0; i < 12; i++) { if (i >= taps) break;
        float a = (float(i)+.5)/float(taps), th = a * 17.6 + phi;
        vec3 v = P(u + vec2(cos(th), sin(th)) * asp * rs * a) - p;
        float vv = dot(v,v), vn = dot(v,n) - .012 * -p.z * .06;
        float fall = max(radius*radius - vv, 0.) / (radius*radius);
        o += fall * fall * max(vn, 0.) / (sqrt(vv) + .02);
      }
      o = clamp(1. - o * 2.6 / float(taps), 0., 1.);
      gl_FragColor = vec4(o, -p.z, 0., 1.);
    }`, { tDepth: U(null), iproj: U(new THREE.Matrix4()), px: U(new THREE.Vector2()), radius: U(1.05), projY: U(1), taps: U(11) });
  const aoBlur = pass(`
    uniform sampler2D t; uniform vec2 dir;
    void main(){ vec2 c = textureLod(t, u, 0.).rg; float s = c.r, w = 1.;
      for (int i = -3; i <= 3; i++) { if (i == 0) continue; vec2 q = textureLod(t, u + dir*float(i), 0.).rg;
        float k = exp(-float(i*i)*.16) * max(0., 1. - abs(q.g-c.g)*2.2); s += q.r*k; w += k; }
      gl_FragColor = vec4(s/w, c.g, 0., 1.); }`, { t: U(null), dir: U(new THREE.Vector2()) });
  // Leuchten: Verkleinern mit weicher Schwelle, dann Zelt nach oben
  const down = pass(`
    uniform sampler2D t; uniform vec2 px; uniform float first;
    vec3 s(vec2 o){ vec3 c = min(textureLod(t, u + o*px, 0.).rgb, vec3(24.));
      if (first > .5) { float l = max(c.r, max(c.g, c.b)); float k = max(l - 1.15, 0.); k = k*k/(k+.6); c *= k / max(l, 1e-4); c /= 1. + .12*max(c.r,max(c.g,c.b)); } return c; }
    void main(){ vec3 c = s(vec2(0.))*.125;
      c += (s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.125;
      c += (s(vec2(-2.,-2.))+s(vec2(2.,-2.))+s(vec2(-2.,2.))+s(vec2(2.,2.)))*.03125;
      c += (s(vec2(-2.,0.))+s(vec2(2.,0.))+s(vec2(0.,-2.))+s(vec2(0.,2.)))*.0625;
      gl_FragColor = vec4(c, 1.); }`, { t: U(null), px: U(new THREE.Vector2()), first: U(0) });
  const up = pass(`
    uniform sampler2D t; uniform vec2 px; uniform float k;
    void main(){ vec3 c = textureLod(t,u,0.).rgb*4.;
      c += (textureLod(t,u+vec2(px.x,0.),0.).rgb+textureLod(t,u-vec2(px.x,0.),0.).rgb+textureLod(t,u+vec2(0.,px.y),0.).rgb+textureLod(t,u-vec2(0.,px.y),0.).rgb)*2.;
      c += textureLod(t,u+px,0.).rgb+textureLod(t,u-px,0.).rgb+textureLod(t,u+vec2(px.x,-px.y),0.).rgb+textureLod(t,u+vec2(-px.x,px.y),0.).rgb;
      gl_FragColor = vec4(c/16.*k, 1.); }`, { t: U(null), px: U(new THREE.Vector2()), k: U(1) }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
  const final = pass(`
    uniform sampler2D t, tBloom, tAO; uniform vec2 px; uniform float aoOn, bloom, exposure, sharpen, vignette, fade;
    vec3 aces(vec3 c){
      const mat3 A = mat3(.59719,.076,.0284, .35458,.90834,.13383, .04823,.01566,.83777), B = mat3(1.60475,-.10208,-.00327, -.53108,1.10813,-.07276, -.07367,-.00605,1.07602);
      c = A*c; vec3 a = c*(c+.0245786)-.000090537, b = c*(.983729*c+.4329510)+.238081; return clamp(B*(a/b),0.,1.); }
    vec3 col(vec2 q){ return textureLod(t,q,0.).rgb; }
    float lum(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }
    void main(){
      vec3 c = col(u);
      // Schärfe im zusammengedrückten Raum, begrenzt: kein Saum
      vec3 a = col(u+vec2(px.x,0.)), b = col(u-vec2(px.x,0.)), d = col(u+vec2(0.,px.y)), e = col(u-vec2(0.,px.y));
      float lc = lum(c), k = lc/(1.+lc), m = 0.; vec4 n = vec4(lum(a),lum(b),lum(d),lum(e)); n = n/(1.+n);
      float mn = min(k,min(min(n.x,n.y),min(n.z,n.w))), mx = max(k,max(max(n.x,n.y),max(n.z,n.w)));
      float sk = clamp(k + (k - dot(n,vec4(.25))) * sharpen * 4., mix(mn,k,.35), mix(mx,k,.35)); sk = clamp(sk, 0., .985);
      c *= (sk/(1.-sk)) / max(lc, 1e-4) ;
      if (aoOn > .5) { float ao = textureLod(tAO,u,0.).r; ao = mix(ao, 1., smoothstep(.9,2.4,lc)); c *= mix(vec3(1.), mix(vec3(.10,.12,.17), vec3(1.), ao), .85); }
      c += textureLod(tBloom,u,0.).rgb * bloom;
      c = aces(c * exposure);
      c = pow(c, vec3(1./2.2));
      float l = lum(c);
      c = mix(vec3(l), c, 1.07);                                                    // Sättigung
      c += (vec3(-.014,.002,.026)*(1.-smoothstep(0.,.42,l)) + vec3(.024,.008,-.026)*smoothstep(.45,1.,l));   // Tiefen kühl, Lichter warm
      c = clamp(c,0.,1.); c = mix(c, c*c*(3.-2.*c), .36);                             // etwas Kontrast
      vec2 v = u-.5; c *= 1. - vignette * smoothstep(.18,.62,dot(v,v)*1.35);
      c += (fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.;
      gl_FragColor = vec4(c*fade, 1.); }`,
    { t: U(null), tBloom: U(null), tAO: U(null), px: U(new THREE.Vector2()), aoOn: U(1), bloom: U(0.4), exposure: U(1), sharpen: U(0.3), vignette: U(0.42), fade: U(1) });

  let q = QUALITY[quality], W = 1, H = 1, rw = 0, rh = 0, step = 0, main = null, aoA, aoB, chain = [];
  const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true;
  function drop() { for (const r of [main, aoA, aoB, ...chain]) if (r) { r.depthTexture?.dispose(); r.dispose(); } main = aoA = aoB = null; chain = []; }
  function build() {
    const s = q.scale * STEPS[step], w = Math.max(16, Math.round(W * s)), h = Math.max(16, Math.round(H * s));
    if (main && w === rw && h === rh && main.samples === q.samples && !!aoA === q.ao > 0 && chain.length === q.bloom) return;
    drop(); rw = w; rh = h;
    const depth = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    main = hdr(w, h, { depthBuffer: true, depthTexture: depth, samples: q.samples });
    if (q.ao) { const o = { format: THREE.RGFormat, minFilter: THREE.LinearFilter }; aoA = hdr(w / 2, h / 2, o); aoB = hdr(w / 2, h / 2, o); }
    let bw = w, bh = h; for (let i = 0; i < q.bloom; i++) { bw = Math.max(2, bw >> 1); bh = Math.max(2, bh >> 1); chain.push(hdr(bw, bh)); }
  }
  // selbsttätige Auflösung: hält 60 Bilder pro Sekunde
  let avg = 16.6, hold = 0, okTime = 0, need = 6, skip = 0;
  const post = {
    dynamic: true, exposure: 1.00, bloom: 0.40, vignette: 0.34, fade: 1,
    get target() { return main; }, get scale() { return q.scale * STEPS[step]; }, get width() { return rw; }, get height() { return rh; },
    setQuality(name) { q = QUALITY[name] || QUALITY.high; step = 0; build(); },
    setSize(w, h) { W = w; H = h; build(); },
    settings() { return q; },
    /** ms = Abstand zweier Bilder, cpu = eigene Rechenzeit in ms */
    adapt(ms, cpu) {
      if (!post.dynamic || !(ms > 0) || ms > 250) { skip = 5; return; }      // Tab war weg
      if (skip-- > 0) return; skip = 0;
      avg += (ms - avg) * 0.06; hold += ms / 1000;
      if (hold < 1.2) return;
      if (avg > 18.6 && cpu < 12 && step < STEPS.length - 1) { step++; build(); hold = 0; avg = 16.6; okTime = 0; need = Math.min(60, need * 1.8); return; }
      okTime = avg < 17.4 ? okTime + ms / 1000 : 0;
      if (okTime > need && step > 0) { step--; build(); hold = 0; okTime = 0; avg = 16.6; }
    },
    render(scene, camera, dest = null) {
      const autoClear = renderer.autoClear; renderer.autoClear = true;
      renderer.setRenderTarget(main); renderer.render(scene, camera);
      if (q.ao) {
        const a = aoMat.uniforms; a.tDepth.value = main.depthTexture; a.iproj.value.copy(camera.projectionMatrixInverse); a.px.value.set(1 / rw, 1 / rh);
        a.projY.value = camera.projectionMatrix.elements[5] * 0.5; a.taps.value = q.ao; draw(aoMat, aoA);
        aoBlur.uniforms.t.value = aoA.texture; aoBlur.uniforms.dir.value.set(1 / aoA.width, 0); draw(aoBlur, aoB);
        aoBlur.uniforms.t.value = aoB.texture; aoBlur.uniforms.dir.value.set(0, 1 / aoA.height); draw(aoBlur, aoA);
      }
      let src = main; for (let i = 0; i < chain.length; i++) { const d = down.uniforms; d.t.value = src.texture; d.px.value.set(1 / src.width, 1 / src.height); d.first.value = i ? 0 : 1; draw(down, chain[i]); src = chain[i]; }
      renderer.autoClear = false;
      for (let i = chain.length - 1; i > 0; i--) { const d = up.uniforms; d.t.value = chain[i].texture; d.px.value.set(1 / chain[i].width, 1 / chain[i].height); d.k.value = 0.62; draw(up, chain[i - 1]); }
      renderer.autoClear = true;
      const c = final.uniforms; c.t.value = main.texture; c.tBloom.value = chain[0].texture; c.tAO.value = q.ao ? aoA.texture : white; c.aoOn.value = q.ao ? 1 : 0;
      c.px.value.set(1 / rw, 1 / rh); c.bloom.value = post.bloom; c.exposure.value = post.exposure; c.sharpen.value = q.sharpen * .55; c.vignette.value = post.vignette; c.fade.value = post.fade;
      draw(final, dest);
      renderer.autoClear = autoClear;
    },
    dispose: drop,
  };
  return post;
}
