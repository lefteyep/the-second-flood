// Leuchtendes und Bewegtes: Nebelmeer, Schluchtnebel, Manaquelle, Runenring, Feuer, Dampf, Lichtflecken.
import * as THREE from 'three';
import { shared } from './materials.js';
const ADD = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation };
const sm = (o) => new THREE.ShaderMaterial({ ...o, uniforms: { ...shared, ...(o.uniforms || {}) } });
const WPOS = 'varying vec3 vW; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }';
const BANK = `varying vec3 vW; varying vec2 vU; uniform sampler2D uNoise; uniform float uTime;
  float sq(vec2 p){ vec2 q = abs(p); float h = 82.5 + 1.4*smoothstep(50.,66.,min(q.x,q.y)+40.); vec2 d = q-(h-8.); return length(max(d,0.)) + min(max(d.x,d.y),0.) - 8.; }
  float bank(vec2 p, float s){ vec2 t = vec2(uTime*.0042, uTime*.0027)*s; vec2 w = texture2D(uNoise, p*.006*s + t*.7).rb - .5; float a = texture2D(uNoise, p*.011*s + w*.16 + t).r, b = texture2D(uNoise, p*.027*s - w*.14 - t*1.6).r, c = texture2D(uNoise, p*.041*s + w*.25 + t*2.4).g; return a*.56 + b*.34 + c*.10; }
  vec3 skySea(vec2 p){ float f = bank(p,1.), g = bank(p*1.7+40.,1.), d = smoothstep(.25,.82,f), e = smoothstep(.40,.80,g); vec3 sky = mix(vec3(.085,.115,.165), vec3(.30,.35,.42), d); sky = mix(sky, vec3(.50,.52,.53), e*d*.6); float far = smoothstep(85.,190.,max(abs(p.x),abs(p.y))); return mix(sky, vec3(.34,.40,.48), far*.6); }`;
/** Grund: undurchsichtig, füllt alles unter der Insel. Innen leuchtend türkis, außen kühle Wolken. */
export function cloudSea() {
  const m = sm({ vertexShader: WPOS, fragmentShader: BANK + `
    void main(){ vec2 p = vW.xz; float r = length(p), in_ = 1.-smoothstep(38.,50.,r); float f = bank(p,1.), g = bank(p*1.7+40.,1.); float d = smoothstep(.25,.82,f), e = smoothstep(.40,.80,g);
      float ang = atan(p.y,p.x); float swirl = texture2D(uNoise, vec2(ang*.6366*.5 + r*.012 - uTime*.006, r*.022 + uTime*.004)).g; float hot = smoothstep(.45,.85, swirl*.55+f*.5);
      vec3 teal = mix(vec3(.018,.062,.095), vec3(.075,.27,.36), d) + vec3(.10,.46,.58)*hot*hot*.85 + vec3(.05,.22,.30)*exp(-abs(r-20.)*.16);
      vec3 sky = skySea(p);
      gl_FragColor = vec4(mix(sky, teal, in_), 1.); }` });
  const g = new THREE.PlaneGeometry(620, 620).rotateX(-Math.PI / 2); const o = new THREE.Mesh(g, m); o.position.y = -21; o.renderOrder = -5; return o;
}
/** ferne Gipfel, gehen nahtlos in das Wolkenmeer ueber */
export const peakMaterial = () => sm({ vertexShader: 'attribute vec4 aCol; varying vec3 vN, vW; varying vec4 vC; void main(){ vN = normal; vC = aCol; vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }', fragmentShader: BANK.replace('varying vec2 vU;', '') + `varying vec3 vN; varying vec4 vC;
  void main(){ vec3 N = normalize(mix(normalize(vN), normalize(cross(dFdx(vW),dFdy(vW))), .35)); float l = max(dot(N, normalize(vec3(-.45,.8,.35))),0.); float t = texture2D(uNoise, vW.xz*.06+vW.y*.04).g, t2 = texture2D(uNoise, vW.xz*.21+vW.y*.1).g; vec3 c = vec3(.105,.120,.140)*(.6+.55*t+.4*t2)*vC.rgb*2.; float snow = smoothstep(.62,.85,N.y+(t-.5)*.5)*smoothstep(-9.,1.,vW.y); c = mix(c, vec3(.42,.46,.50), snow*.7);
    c = c*(vec3(1.5,1.28,1.0)*l + vec3(.22,.29,.42))*vC.a; vec3 s = skySea(vW.xz); float h = vW.y + (bank(vW.xz*1.9,1.)-.5)*16.; c = mix(c, vec3(.17,.22,.29), .35); gl_FragColor = vec4(mix(s, c, smoothstep(-19.,-5.,h)*smoothstep(-20.8,-15.,vW.y)), 1.); }` });
/** drei durchscheinende Lagen in der Schlucht und um die Insel */
export function mistLayers() {
  const grp = new THREE.Group(), geo = new THREE.PlaneGeometry(360, 360).rotateX(-Math.PI / 2);
  [[-14.5, 1.0, .62], [-9.5, 1.35, .40], [-5.8, 1.8, .22]].forEach(([y, s, a], i) => {
    const m = sm({ transparent: true, depthWrite: false, uniforms: { uS: { value: s }, uA: { value: a }, uD: { value: -y } }, vertexShader: WPOS, fragmentShader: BANK + `uniform float uS, uA, uD;
      void main(){ vec2 p = vW.xz; float r = length(p); float wall = 43.2 - uD*.30 - 1.3; float inn = (1.-smoothstep(wall-5., wall, r)) * smoothstep(15.5+uD*.12, 20.5+uD*.12, r); float o = sq(p); float outm = smoothstep(1.5+uD*.1, 9.+uD*.2, o) * (1.-smoothstep(110.,185.,max(abs(p.x),abs(p.y))));
        float k = inn + outm; if (k < .003) discard; float f = bank(p + uS*31., uS); float al = smoothstep(.47,.80,f) * uA; vec3 c = mix(vec3(.30,.35,.42), vec3(.15,.33,.41), step(r,50.)) * (.7+.75*smoothstep(.5,.85,f)); gl_FragColor = vec4(c, al*k); }` });
    const o = new THREE.Mesh(geo, m); o.position.y = y; o.renderOrder = 2 + i; grp.add(o); }); return grp;
}
export function fountainWater() {
  const m = sm({ vertexShader: WPOS, fragmentShader: `varying vec2 vU; varying vec3 vW; uniform sampler2D uNoise; uniform float uTime, uGlow;
    void main(){ vec2 p = (vU-.5)*2.; float r = length(p), a = atan(p.y,p.x); vec2 q = p*.55; float w1 = texture2D(uNoise, q*.30 + vec2(uTime*.018, -uTime*.013)).g, w2 = texture2D(uNoise, q*.52 + vec2(-uTime*.025, uTime*.021) + w1*.12).g;
      float ca = pow(1.-abs(w1-w2)*2.6 > 0. ? 1.-abs(w1-w2)*2.6 : 0., 5.); float sw = texture2D(uNoise, vec2(a*.4775 + log(r+.15)*.8 - uTime*.03, r*.35)).r; float rip = sin(r*30. - uTime*3.2 + w1*5.)*.5+.5;
      vec3 c = mix(vec3(.02,.24,.55), vec3(.005,.060,.20), smoothstep(.15,.95,r)); c += vec3(.08,.45,.80)*ca*.55 + vec3(.05,.30,.55)*smoothstep(.45,.8,sw)*(1.-r) + vec3(.25,.75,1.)*pow(rip,8.)*.22*(1.-r) + vec3(.20,.75,1.2)*exp(-r*r*9.)*.7; c += vec3(.3,.8,1.)*smoothstep(.90,1.,r)*(.35+.4*w2);
      gl_FragColor = vec4(c*uGlow, 1.); }` });
  const o = new THREE.Mesh(new THREE.CircleGeometry(2.76, 48).rotateX(-Math.PI / 2), m); o.position.y = .50; return o;
}
export const crystalMaterial = () => sm({ vertexShader: 'varying vec3 vN, vP; varying float vH; void main(){ vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.); vP = w.xyz; vH = position.y; gl_Position = projectionMatrix*viewMatrix*w; }',
  fragmentShader: `varying vec3 vN, vP; varying float vH; uniform sampler2D uNoise; uniform float uTime, uGlow; void main(){ vec3 V = normalize(cameraPosition-vP), N = normalize(vN); float f = pow(1.-max(dot(N,V),0.),2.2), l = max(dot(N, normalize(vec3(-.45,.8,.35))),0.); float s = pow(max(dot(reflect(-V,N), normalize(vec3(-.45,.8,.35))),0.),18.);
    float v = texture2D(uNoise, vP.xy*.35 + vP.zy*.21 + vec2(0.,-uTime*.03)).g; vec3 c = mix(vec3(.010,.13,.48), vec3(.16,.80,1.55), smoothstep(.2,1.,l*.95+v*.22)); c += vec3(.20,.75,1.4)*f*.6 + vec3(1.6,1.9,2.2)*s + vec3(.10,.55,.95)*smoothstep(.55,.8,v)*.45; c += vec3(.15,.6,1.)*exp(-max(vH-.4,0.)*1.6)*.35; gl_FragColor = vec4(c*(.92+.12*sin(uTime*1.7))*uGlow, 1.); }` });
function runeTexture() {        // 24 eckige Zeichen
  const c = document.createElement('canvas'); c.width = 1536; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 1536, 64); g.strokeStyle = '#fff'; g.lineWidth = 6; g.lineCap = 'square'; g.lineJoin = 'miter'; let s = 77; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let k = 0; k < 24; k++) { const x = k * 64 + 14; g.beginPath(); g.moveTo(x + (r() < .5 ? 0 : 18), 8); g.lineTo(x + (r() < .5 ? 0 : 18), 56); for (let j = 0; j < 3; j++) { const a = 8 + 16 * (r() * 4 | 0), b = 8 + 16 * (r() * 4 | 0); g.moveTo(x + 36 * (r() < .5 ? 0 : .5), a); g.lineTo(x + 36, b); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.flipY = false; return t;
}
export function runeRing() {
  const U = { uOn: { value: 0 }, uTurn: { value: 0 }, uRune: { value: runeTexture() } };
  const m = sm({ ...ADD, uniforms: U, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'varying vec3 vL; void main(){ vL = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vL; uniform sampler2D uRune, uNoise; uniform float uTime, uOn, uTurn; void main(){ float r = length(vL.xz), a = atan(vL.z, vL.x)/6.2831853+.5; float s = fract(a*8.)-.5, arc = 1.-smoothstep(.435,.455,abs(s)); float y = (r-13.08)/.64; float x = a*88.; vec2 q = vec2(x/24., 1.-clamp(y,0.,1.)); float gl = textureGrad(uRune, q, dFdx(vec2(r/24.*3.6,y)), dFdy(vec2(r/24.*3.6,y))).r * step(0.,y)*step(y,1.);
      float e = exp(-pow((r-12.95)*9.,2.)) + exp(-pow((r-13.84)*9.,2.)); float halo = exp(-pow((r-13.4)*1.15,2.)); float run = .65+.35*sin(a*50.265 - uTime*6.); float fl = .8+.2*texture2D(uNoise, vec2(a*3., uTime*.05)).r;
      vec3 c = vec3(.10,.58,1.15); float idle = .16 + .05*sin(uTime*1.1 + a*25.); float k = idle + uOn*(1.5 + 1.2*uTurn*run); gl_FragColor = vec4(c * fl * ((gl*1.25*k + e*k*1.1)*arc + halo*uOn*(.16+.18*uTurn)*arc), 1.); }` });
  const o = new THREE.Mesh(new THREE.RingGeometry(11.6, 15.2, 160, 1).rotateX(-Math.PI / 2), m); o.position.y = .035; o.renderOrder = 1; return { mesh: o, U };
}
/** Tafeln, die zur Kamera schauen. rows: [x,y,z,breite,hoehe,phase] */
function boards(rows, material, extra) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('iP', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(0, 4))), 4)); g.setAttribute('iQ', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => [r[4], r[5], r[6] || 0, r[7] || 0])), 4)); g.instanceCount = rows.length; const m = new THREE.Mesh(g, material); m.frustumCulled = false; return Object.assign(m, extra);
}
export const flames = rows => boards(rows, sm({ ...ADD, vertexShader: `attribute vec4 iP, iQ; varying vec2 vU; varying float vF, vB; void main(){ vU = uv; vF = iQ.y; vB = iQ.z; vec4 c = viewMatrix*modelMatrix*vec4(iP.xyz,1.); vec3 up = normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz*vec3(1.,1.,0.)+vec3(0.,.35,0.)); c.xyz += vec3(position.x*iP.w,0.,0.) + up*position.y*iQ.x + vec3(0.,0.,.35); gl_Position = projectionMatrix*c; }`,
  fragmentShader: `varying vec2 vU; varying float vF, vB; uniform sampler2D uNoise; uniform float uTime; void main(){ vec2 p = vU; float t = uTime*.62 + vF*7.; float n = texture2D(uNoise, vec2(p.x*.16+vF, p.y*.13 - t*.42)).g, n2 = texture2D(uNoise, vec2(p.x*.33-vF, p.y*.28 - t*.85)).g; p.x += (n-.5)*.62*p.y + (n2-.5)*.22*p.y; float x = abs(p.x-.5)*2.; float w = (1.-p.y)*smoothstep(-.12,.16,p.y); w = pow(max(w,0.),.62)*.80;
    float d = w - x - (n2-.38)*.62*p.y; float f = smoothstep(0.,.34,d) * smoothstep(0.,.10,vU.y+.03); vec3 c = mix(vec3(1.5,.22,.02), vec3(2.3,.95,.16), smoothstep(.12,.5,d)); c = mix(c, vec3(3.0,2.1,.85), smoothstep(.42,.85,d+.25*(1.-p.y))); if (vB > .5) c = vec3(c.b*.55, c.g*.85, c.r*.75+.2); gl_FragColor = vec4(c*f, 1.); }` }), { renderOrder: 6 });
export const sparks = rows => boards(rows, sm({ ...ADD, vertexShader: `attribute vec4 iP, iQ; varying vec2 vU; varying float vA; varying vec3 vC; uniform float uTime; void main(){ vU = uv*2.-1.; float l = fract(uTime*iQ.x + iQ.y); vec3 p = iP.xyz; float h = iQ.z; p += vec3(sin(uTime*1.3+iQ.y*40.)*.35*l, l*h, cos(uTime*1.1+iQ.y*31.)*.35*l); vA = smoothstep(0.,.1,l)*(1.-l); vC = iQ.w > .5 ? vec3(.25,.95,1.9) : vec3(2.4,.85,.2); vec4 c = viewMatrix*modelMatrix*vec4(p,1.); c.xy += (position.xy-vec2(0.,.5))*iP.w*(1.-.5*l); gl_Position = projectionMatrix*c; }`,
  fragmentShader: 'varying vec2 vU; varying float vA; varying vec3 vC; void main(){ float d = dot(vU,vU); gl_FragColor = vec4(vC*vA*max(1.-d,0.)*(.6+2.*max(.4-d,0.)),1.); }' }), { renderOrder: 7 });
/** weiche Lichtflecken am Boden (Feuer, Laternen). rows: [x,y,z,radius,staerke,phase,art] */
export function glows(rows) {
  const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(2, 2, 6, 6).rotateX(-Math.PI / 2); g.index = p.index; g.setAttribute('position', p.attributes.position); g.setAttribute('iP', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(0, 4))), 4)); g.setAttribute('iQ', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => [r[4], r[5], r[6] || 0, 0])), 4)); g.instanceCount = rows.length;
  const m = sm({ ...ADD, depthTest: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, vertexShader: 'attribute vec4 iP, iQ; varying vec2 vU; varying vec4 vQ; void main(){ vU = position.xz; vQ = iQ; gl_Position = projectionMatrix*viewMatrix*modelMatrix*vec4(iP.xyz + position*iP.w, 1.); }', fragmentShader: 'varying vec2 vU; varying vec4 vQ; uniform float uTime; void main(){ float d = dot(vU,vU), f = max(1.-d,0.); f = f*f*f; float fl = .82 + .12*sin(uTime*8.3+vQ.y*9.) + .06*sin(uTime*17.1+vQ.y*5.); gl_FragColor = vec4((vQ.z > .5 ? vec3(.06,.30,.55) : vec3(.30,.135,.045))*f*vQ.x*fl, 1.); }' });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1; return o;
}
export function steam(rows) {
  const U = { uOn: { value: 0 } }; const o = boards(rows, sm({ transparent: true, depthWrite: false, uniforms: U, vertexShader: `attribute vec4 iP, iQ; varying vec2 vU; varying float vA, vS; uniform float uTime, uOn; void main(){ float l = fract(uTime*iQ.x + iQ.y); vS = iQ.y; vec3 p = iP.xyz; vec2 out_ = normalize(iP.xz); p.xz += out_*l*1.2*iQ.z + vec2(sin(iQ.y*50.),cos(iQ.y*37.))*l*.9; p.y += l*(2.6+iQ.z); vA = smoothstep(0.,.12,l)*pow(1.-l,1.5)*uOn; float s = iP.w*(.35+l*1.25), a = iQ.y*20.+l*.9; vec2 q = position.xy-vec2(0.,.5); vU = uv*2.-1.; q = mat2(cos(a),sin(a),-sin(a),cos(a))*q; vec4 c = viewMatrix*modelMatrix*vec4(p,1.); c.xy += q*s; gl_Position = projectionMatrix*c; }`,
    fragmentShader: 'varying vec2 vU; varying float vA, vS; uniform sampler2D uNoise; void main(){ if (vA < .004) discard; float n = texture2D(uNoise, vU*.17+vS*3.).g, d = length(vU)+(n-.5)*.9; float a = (1.-smoothstep(.15,.95,d))*vA*1.05; gl_FragColor = vec4(vec3(.62,.68,.74)*(.65+.6*n+.25*vU.y), a); }' }), { renderOrder: 8, visible: false }); return { mesh: o, U };
}
/** Schein um den Kristall */
export function halo(x, y, z, s, col) {
  const m = sm({ ...ADD, depthTest: false, uniforms: { uC: { value: new THREE.Color(...col) }, uSz: { value: s } }, vertexShader: 'varying vec2 vU; uniform float uSz; void main(){ vU = uv*2.-1.; vec4 c = modelViewMatrix*vec4(0.,0.,0.,1.); c.xy += position.xy*uSz; gl_Position = projectionMatrix*c; }', fragmentShader: 'varying vec2 vU; uniform vec3 uC; uniform float uTime, uGlow; void main(){ float d = length(vU); float f = max(1.-d,0.); gl_FragColor = vec4(uC*(f*f*f*.10+f*f*.05)*(.92+.08*sin(uTime*1.9))*uGlow, 1.); }' });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.position.set(x, y, z); o.renderOrder = 9; return o;
}
export function bannerTexture() { // R Zeichen, G Borte, B Stoff vorhanden
  const c = document.createElement('canvas'); c.width = 256; c.height = 480; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 256, 480); const shape = i => { g.beginPath(); g.moveTo(i, i * .4); g.lineTo(256 - i, i * .4); g.lineTo(256 - i, 400 - i); g.lineTo(192, 440 - i * 1.2); g.lineTo(128, 392 - i); g.lineTo(64, 440 - i * 1.2); g.lineTo(i, 400 - i); g.closePath(); };
  g.globalCompositeOperation = 'lighter'; g.fillStyle = '#00f'; shape(2); g.fill(); g.strokeStyle = '#0f0'; g.lineWidth = 9; shape(16); g.stroke(); g.lineWidth = 3; shape(28); g.stroke();
  g.strokeStyle = '#f00'; g.fillStyle = '#f00'; g.translate(128, 190); g.lineWidth = 11; g.beginPath(); g.arc(0, 0, 58, 0, 7); g.stroke(); g.lineWidth = 5; g.beginPath(); g.arc(0, 0, 24, 0, 7); g.stroke();   // Rad der Drehbrücke
  for (let k = 0; k < 4; k++) { g.save(); g.rotate(k * Math.PI / 2 + Math.PI / 4); g.fillRect(-7, 24, 14, 58); g.beginPath(); g.moveTo(-17, 78); g.lineTo(17, 78); g.lineTo(0, 104); g.fill(); g.restore(); g.save(); g.rotate(k * Math.PI / 2); g.beginPath(); g.moveTo(-10, 62); g.lineTo(10, 62); g.lineTo(0, 78); g.fill(); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.anisotropy = 8; return t;
}
