// Der fliehende Vogelschwarm und das Weiß, wenn die Welle die Kamera nimmt.
import * as THREE from 'three';
import { uni, KOPF } from './glsl.js';
const MISCH = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
function viele(geo, n, attr, m, name, ordnung) { const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k of Object.keys(geo.attributes)) g.setAttribute(k, geo.attributes[k]); for (const [k, [a, s]] of Object.entries(attr)) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, s)); g.instanceCount = n; const o = new THREE.Mesh(g, m); o.name = 'flut:' + name; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = ordnung; return o; }
const eck = () => new THREE.PlaneGeometry(2, 2);

/** Vögel fliehen nach Süden, dicht über dem Schlachtfeld und immer durch das Bild */
export function createVoegel(n) {
  // Rumpf, Schwanz und zwei Flügel mit Knick; Spannweite 2, Blick nach -z
  const g = new THREE.BufferGeometry(), P = [0, 0, -.46, .07, 0, -.1, 0, 0, .28, -.07, 0, -.1, .12, 0, .46, -.12, 0, .46]; for (const s of [1, -1]) P.push(s * .05, 0, -.20, s * .05, 0, .10, s * .46, 0, -.30, s * .48, 0, -.04, s * 1, 0, -.02, s * .74, 0, -.17);
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex([0, 3, 1, 1, 3, 2, 2, 5, 4, 6, 7, 8, 7, 9, 8, 8, 9, 11, 9, 10, 11, 12, 14, 13, 13, 14, 15, 14, 17, 15, 15, 17, 16]);
  const A = new Float32Array(Math.max(1, n) * 4); for (let i = 0; i < n; i++) A.set([Math.random() * 2 - 1, Math.random(), Math.random(), Math.random()], i * 4);
  const m = new THREE.ShaderMaterial({ uniforms: uni, side: THREE.DoubleSide, vertexShader: `${KOPF} uniform vec4 uMitte; attribute vec4 iA; varying float l; void main(){ float d=uMitte.w, s=uMitte.z-1.5-iA.y*9.-abs(iA.x)*2.5, v=d*.55+4.; vec3 P=vec3(uMitte.x+iA.x*d*.75+sin(s*1.3+iA.z*20.)*.8,d*(.12+.34*iA.z)+sin(s*2.+iA.w*9.)*.4,uMitte.y-d*1.0+s*v*.42); if(s<0.||P.z>uMitte.y+d*1.2){ gl_Position=vec4(2.,2.,2.,1.); return; }
    float f=sin(uT*(13.+5.*iA.w)+iA.z*30.), k=.32+.12*iA.w; vec3 p=position; float ax=abs(p.x); p.y+=(ax*.55+max(ax-.46,0.)*.9)*f; p.x*=1.-.16*abs(f); p.z=-p.z; float w=(iA.w-.5)*.5; p.xz=mat2(cos(w),-sin(w),sin(w),cos(w))*p.xz; l=.5+.5*f*sign(position.x); gl_Position=projectionMatrix*viewMatrix*vec4(P+p*k*(.42+d*.022),1.); }`,
    fragmentShader: `${KOPF} varying float l; void main(){ gl_FragColor=vec4(mix(vec3(.018,.018,.02),vec3(.10,.10,.105),l)*(.4+uSonne),1.); }` });
  const o = viele(g, n, { iA: [A, 4] }, m, 'voegel', 5); return o;
}
/** Die Welle nimmt die Kamera: Schaum über dem ganzen Bild, der danach abläuft */
export function createWeiss() {
  const m = new THREE.ShaderMaterial({ uniforms: uni, ...MISCH, depthTest: false, vertexShader: 'varying vec2 p; void main(){ p=position.xy; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `${KOPF} uniform float uWeiss; varying vec2 p; void main(){ vec2 q=p*vec2(1.6,.9); vec4 a=texture2D(uN,q*.16+vec2(uT*.05,uT*.42)), b=texture2D(uN,q*.43+vec2(-uT*.08,uT*.75)); float d=a.a*.62+b.a*.42, k=smoothstep(1.-uWeiss*1.3,1.25-uWeiss*.95,d+.15); vec3 c=mix(uTief*2.2+uTruebe*.30,uSchaum*(uSonne*.42+uHor*.55),smoothstep(.36,.80,d+.10*p.y)); gl_FragColor=vec4(c*k,k); }` });
  const o = new THREE.Mesh(eck(), m); o.name = 'flut:weiss'; o.frustumCulled = false; o.renderOrder = 99; return o;
}
