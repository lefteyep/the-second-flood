// Gemeinsames der Flut: Aussehen, Uniforms, Rauschkarte (einmal beim Laden gerechnet).
import * as THREE from 'three';
import { uebersetzt } from '../shader.js';
const lin = h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };

/** Aussehen der Flut. Eine Karte kann jeden Wert ersetzen; die Regeln (Zeiten, Tempo der Front) stehen in sim/flut.js. */
export const STIL = {
  tief: '#26322e',          // Wasser im Weiß vor der Kamera
  truebe: '#7f8b7c',
  schaum: '#eef1ec',
  himmel: ['#c9cfca', '#7d8b92'], // Horizont und oben, wenn die Flut da ist
  voegel: 90,               // Schwarm, der von Norden nach Süden flieht (0 = keiner)
  truemmer: ['#4a3826', '#6a5136', '#31291f', '#5b2a22', '#2d3c55'], // Holz, Tuch, Schilde
};

export const uni = {
  uT: { value: 0 }, uMitte: { value: new THREE.Vector4() }, uWeiss: { value: 0 }, uN: { value: null },
  uTief: { value: new THREE.Vector3() }, uTruebe: { value: new THREE.Vector3() }, uSchaum: { value: new THREE.Vector3() }, uHor: { value: new THREE.Vector3() }, uOben: { value: new THREE.Vector3() },
  uSonne: { value: new THREE.Vector3(1, .82, .6) }, uSun: { value: new THREE.Vector3(-.66, .62, -.42).normalize() },
};
export function stilSetzen(s) { uni.uTief.value.copy(lin(s.tief)); uni.uTruebe.value.copy(lin(s.truebe)); uni.uSchaum.value.copy(lin(s.schaum)); uni.uHor.value.copy(lin(s.himmel[0])); uni.uOben.value.copy(lin(s.himmel[1])); }

export const KOPF = 'uniform float uT; uniform sampler2D uN; uniform vec3 uTief,uTruebe,uSchaum,uHor,uOben,uSonne,uSun;';

/** Kachelbare Karte 512: rg Steigung, b Schaumnetz, a Rauschen */
export async function backen(R) {
  const N = 512, rt = new THREE.WebGLRenderTarget(N, N, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8 }); rt.texture.name = 'flut:rauschen';
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 u;
  vec2 h(vec2 p,float n){ p=mod(p,n); return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
  float g(vec2 p,float n){ p*=n; vec2 i=floor(p),f=fract(p),w=f*f*f*(f*(f*6.-15.)+10.); float a=dot(h(i,n)-.5,f),b=dot(h(i+vec2(1,0),n)-.5,f-vec2(1,0)),c=dot(h(i+vec2(0,1),n)-.5,f-vec2(0,1)),d=dot(h(i+vec2(1,1),n)-.5,f-vec2(1,1)); return mix(mix(a,b,w.x),mix(c,d,w.x),w.y); }
  float f(vec2 p){ float s=0.,a=1.; for(int i=0;i<6;i++){ s+=a*g(p+float(i)*.137,4.*exp2(float(i))); a*=.52; } return s; }
  float zell(vec2 p,float n){ p+=vec2(g(p+.2,n*.5),g(p+.6,n*.5))*.05; p*=n; vec2 i=floor(p),q=fract(p); float a=9.,b=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 o=vec2(x,y),r=o+h(i+o,n)-q; float d=dot(r,r); if(d<a){ b=a; a=d; } else b=min(b,d); } return sqrt(b)-sqrt(a); }
  void main(){ float e=1./512., a=f(u), x=f(u+vec2(e,0.)), y=f(u+vec2(0.,e)); float z=(1.-smoothstep(0.,.30,zell(u,9.)))*.55+(1.-smoothstep(0.,.34,zell(u+.37,21.)))*.4+(1.-smoothstep(0.,.4,zell(u+.71,47.)))*.25; z*=.55+1.5*clamp(a+.35,0.,1.); gl_FragColor=vec4(clamp((a-x)*14.+.5,0.,1.),clamp((a-y)*14.+.5,0.,1.),clamp(z,0.,1.),clamp(a*1.05+.5,0.,1.)); }` });
  const s = new THREE.Scene(), o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.frustumCulled = false; s.add(o); await uebersetzt(R, [o]); const t = R.getRenderTarget(); R.setRenderTarget(rt); R.render(s, new THREE.Camera()); R.setRenderTarget(t); o.geometry.dispose(); m.dispose(); uni.uN.value = rt.texture;
  return rt;
}
