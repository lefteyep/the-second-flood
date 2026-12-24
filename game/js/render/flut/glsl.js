// Gemeinsames der Flut: Uniforms, Rauschkarte (einmal beim Laden gerechnet), Wellenschnitt, Seegang, Wasserstoff.
import * as THREE from 'three';
import { MAP } from '../../shared/map.js';
const lin = h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };

/** Aussehen der Flut. Eine Karte kann jeden Wert ersetzen; die Regeln (Zeiten, Tempo der Front) stehen in sim/flut.js. */
export const STIL = {
  hoehe: 1,                 // 1 = Kamm etwa 45 m
  pegel: 5.6,               // Wasserstand, wenn alles überflutet ist (m über dem Boden)
  tief: '#111715',          // Wasser in der Tiefe
  truebe: '#535c55',        // Schlick, gegen das Licht gesehen
  schaum: '#cfd6d4',        // Schaum und Gischt
  himmel: ['#8d9490', '#2b3236'], // Horizont und oben, wenn die Flut da ist
  licht: '#cfc9bb',         // Farbe, zu der die Sonne verblasst
  voegel: 90,               // Schwarm, der von Norden nach Süden flieht (0 = keiner)
  truemmer: ['#4a3826', '#6a5136', '#31291f', '#5b2a22', '#2d3c55'], // Holz, Tuch, Schilde
};

export const uni = {
  uT: { value: 0 }, uFront: { value: -999 }, uPegel: { value: 0 }, uKipp: { value: 0 }, uSee: { value: 1 }, uHoch: { value: 1 }, uFilm: { value: 1 }, uFluss: { value: 0 }, uBlitz: { value: 0 }, uBOrt: { value: new THREE.Vector3() },
  uMitte: { value: new THREE.Vector4() }, uWeiss: { value: 0 }, uN: { value: null }, uAbst: { value: null }, uA: { value: null }, uB: { value: null },
  uTief: { value: new THREE.Vector3() }, uTruebe: { value: new THREE.Vector3() }, uSchaum: { value: new THREE.Vector3() }, uHor: { value: new THREE.Vector3() }, uOben: { value: new THREE.Vector3() },
  uSonne: { value: new THREE.Vector3(1, .82, .6) }, uSun: { value: new THREE.Vector3(-.66, .62, -.42).normalize() },
};
export function stilSetzen(s) { uni.uTief.value.copy(lin(s.tief)); uni.uTruebe.value.copy(lin(s.truebe)); uni.uSchaum.value.copy(lin(s.schaum)); uni.uHor.value.copy(lin(s.himmel[0])); uni.uOben.value.copy(lin(s.himmel[1])); uni.uHoch.value = s.hoehe; }

// Schnitt durch die Welle: Abstand zur Front (+ = voraus), Höhe. Links weit hinten, rechts der Fuß. A steht, B bricht.
const A = [[-130, 0], [-95, 4], [-66, 13], [-44, 26], [-28, 36], [-17, 41.5], [-9, 44], [-3.5, 43], [-1.8, 38.5], [-4, 30], [-6.5, 20], [-5.5, 10], [0, 2], [7, -16]];
const B = [[-130, 0], [-95, 4], [-66, 13], [-44, 27], [-28, 38], [-14, 45], [0, 48.5], [14, 46], [23, 36], [14.5, 38.5], [-2, 32], [-11.5, 15], [-1, 2.6], [8, -16]];
export const NK = A.length;
const kurve = P => { let l = 0; return P.map(([z, y], i) => { if (i) l += Math.hypot(z - P[i - 1][0], y - P[i - 1][1]); return new THREE.Vector3(z, y, l); }); };
uni.uA.value = kurve(A); uni.uB.value = kurve(B);

export const KOPF = /* glsl */`
uniform float uT,uFront,uPegel,uKipp,uSee,uHoch,uFilm,uFluss,uBlitz; uniform sampler2D uN,uAbst; uniform vec3 uTief,uTruebe,uSchaum,uHor,uOben,uSonne,uSun;
float h1(float n){ return fract(sin(n*91.3458)*47453.5453); }`;
const q = MAP.plateau;
export const BODEN = `float hoehe(vec2 p){ vec2 d=abs(p)-${q.c.toFixed(1)}; float l=(d.x>0.&&d.y>0.)?0.:length(d), t=clamp(1.-(l-${q.r.toFixed(1)})/${q.ramp.toFixed(1)},0.,1.); return ${q.h.toFixed(1)}*t*t*(3.-2.*t); }`;
/** Vertex: Seegang und Wellenschnitt */
export const FORM = /* glsl */`
uniform vec3 uA[${NK}], uB[${NK}];
float rau(vec2 p){ return textureLod(uN,p,0.).a; }
/** Sog in die Schlucht: das Wasser fällt zum Ring hin ab, mit einer Spiralrippe */
float trichter(vec2 w){ float r=length(w), t=exp(-pow((r-29.)/9.5,2.)), a=atan(w.y,w.x); return t*(10.5+1.1*sin(a*3.+r*.55-uT*2.6))+.5*exp(-pow((r-29.)/24.,2.))*4.; }
/** Höhe des offenen Wassers */
float see(vec2 w){ vec2 f=vec2(.15,1.)*uT; float n=rau((w-f*7.)*.0042)+.55*rau((w*vec2(1.,1.25)-f*5.)*.0098+.3)+.26*rau((w-f*3.)*.026+.7); return uPegel+(n/1.81-.5)*7.5*uSee+.45*uSee*sin(w.y*.21-uT*1.7+w.x*.06)-uFluss*trichter(w); }
vec3 schnitt(float v,float k){ float f=clamp(v,0.,.99999)*${(NK - 1).toFixed(1)}; int i=int(f); float t=f-float(i); int a=max(i-1,0),b=min(i+2,${NK - 1}); vec3 p0=mix(uA[a],uB[a],k),p1=mix(uA[i],uB[i],k),p2=mix(uA[i+1],uB[i+1],k),p3=mix(uA[b],uB[b],k); return .5*((2.*p1)+(p2-p0)*t+(2.*p0-5.*p1+4.*p2-p3)*t*t+(3.*p1-p0-3.*p2+p3)*t*t*t); }
float bricht(float x){ return clamp(uKipp*1.5-.5*rau(vec2(x*.0031,uT*.004))+.0,0.,1.); }
/** Punkt der Welle: x quer, v entlang des Schnitts; s = Bogenlänge */
vec3 welle(float x,float v,out float s){
  float fern=smoothstep(90.,260.,abs(x)), g=rau(vec2(x*.0023+.13,uT*.0035)), m=rau(vec2(x*.0085+.4,uT*.011)), k=bricht(x); vec3 p=schnitt(v,k); s=p.z;
  float vorn=smoothstep(.30,.62,v), auf=clamp(p.y/40.,0.,1.2), h=uHoch*(.58+.62*g+.42*(m-.5)*vorn);
  float hinten=1.-smoothstep(.0,.20,v), z=uFront+p.x+(m-.5)*7.*vorn+((g-.5)*52.+(m-.5)*20.)*auf*vorn+(g-.5)*(6.+60.*fern);
  float y=p.y>0.?p.y*h:p.y;
  // Wasser wird die Wand hinaufgezogen: schräge Rippen, Beulen, brodelnder Fuß
  vec2 u=vec2(x+s*.22*sin(x*.021+1.),s); float rip=rau(vec2(u.x*.019,u.y*.0065-uT*.05))-.5, fein=rau(vec2(u.x*.052+.2,u.y*.024-uT*.13))-.5, fuss=smoothstep(.78,.92,v), kamm=smoothstep(.38,.50,v)*(1.-smoothstep(.60,.70,v)), block=rau(vec2(x*.024,s*.021-uT*.17))*.62+rau(vec2(x*.071+.3,s*.05-uT*.33))*.38-.5;
  float a=(rip*13.+fein*3.4)*vorn*(1.-kamm*.88)+(rip*3.+block*13.+1.)*fuss+(fein*1.5+rip*1.2)*kamm; z+=a*(1.-.55*kamm); y+=a*(.18+.75*kamm+.30*fuss)*smoothstep(-6.,3.,p.y);
  vec2 w=vec2(x,z); y+=mix(max(see(w)*(1.-vorn),0.),see(w),hinten); return vec3(x,y,z); }`;
/** Fragment: Himmel im Wasser und Wasserstoff */
export const STOFF = /* glsl */`
vec3 himmel(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uHor,uOben,smoothstep(0.,.5,y)); float w=texture2D(uN,d.xz/(y+.25)*.11+uT*.002).a; return c*(.72+.55*w)+uSonne*.06*pow(max(dot(normalize(d+1e-4),uSun),0.),7.); }
/** P Ort, N Normale, V zum Auge, F Schaum 0..1, D dünn (Licht scheint durch) 0..1, S im Schatten der Welle 0..1 */
vec3 wasser(vec3 P,vec3 N,vec3 V,float F,float D,float S,float mulde){
  float nv=max(dot(N,V),0.), fr=.03+.97*pow(1.-nv,5.); vec3 r=reflect(-V,N); r.y=abs(r.y)*.96+.04; vec3 sp=himmel(r)*mix(1.,.55,S);
  float hin=max(dot(-V,uSun),0.); vec3 c=uTief*(.7+.5*mulde)+uTruebe*vec3(.82,1.05,.93)*(uSonne*D*(1.05+4.2*pow(hin,2.5))+uBlitz*vec3(.86,.95,1.)*D*3.4)+uTruebe*uSonne*(.10*max(N.y,0.))+uTruebe*uHor*(.16+.55*max(N.y,0.)+.42*max(dot(N,normalize(vec3(-.75,.15,.65))),0.))*(.35+.9*mulde);
  c=mix(c,sp,min(fr,.72)); c+=uSonne*pow(max(dot(N,normalize(V+uSun)),0.),120.)*.75*(1.-S)*(1.-F);
  float l=.5+.5*dot(N,uSun); vec3 s=uSchaum*(uSonne*(l*l*1.05*mix(1.,.34,S)+.30*D)+uHor*(.40+.26*N.y+.30*max(dot(N,normalize(vec3(-.75,.15,.65))),0.)))*(.52+.62*mulde); s+=uSchaum*vec3(.86,.94,1.)*uBlitz*(.16+.75*D+.22*max(N.y,0.))*(.5+.6*mulde);
  return mix(c,s,F); }
/** Offenes Wasser: Normale n, Schaum F, Mulden mu, dünn D; schub = Strömung, zuf = Schaum an Bauten und Rändern */
void offen(vec3 P,vec3 N,float zuf,out vec3 n,out float F,out float mu,out float D){
  vec2 f=vec2(.15,1.)*uT*uSee; vec4 a=texture2D(uN,(P.xz-f*6.)*.021), b=texture2D(uN,(P.xz-f*4.)*vec2(.052,.071)+.4), c=texture2D(uN,(P.xz+vec2(uT*.7,-uT*.4))*.17); float r=length(P.xz);
  if(uFluss>.01){ float p0=fract(uT*.28), p1=fract(uT*.28+.5), w=abs(1.-2.*p0); vec2 z=P.xz/max(r,1.)*(r>30.?1.:-1.)+vec2(-P.z,P.x)/max(r,1.)*.35; vec2 u0=P.xz+z*p0*7., u1=P.xz+z*p1*7.+17.; vec4 a2=mix(texture2D(uN,u0*.033),texture2D(uN,u1*.033),w), b2=mix(texture2D(uN,u0*.085),texture2D(uN,u1*.085),w); a=mix(a,a2,uFluss); b=mix(b,b2,uFluss); } // Sog in die Schlucht: zwei versetzte Phasen, damit nichts endlos gedehnt wird
  float nah=exp(-distance(P,cameraPosition)*.008); vec2 g=(a.rg-.5)*.9+(b.rg-.5)*.8+(c.rg-.5)*.55*nah; n=normalize(N+vec3(g.x,0.,g.y)*(.35+.75*uSee));
  vec2 st=vec2(P.x-.15*P.z,P.z+.15*P.x-uT*uSee*5.5); float warp=texture2D(uN,st*.0055).a, w2=texture2D(uN,st*.013+.4).a, strich=texture2D(uN,vec2(st.x*.024+warp*1.0+w2*.22,st.y*.0085)).a*.56+texture2D(uN,vec2(st.x*.085+warp*1.7+w2*.5,st.y*.021)+.3).a*.44, gross=mix(strich,texture2D(uN,(P.xz-f*5.5)*vec2(.0075,.0115)+.17).a,uFluss); float netz=b.b*.62+c.b*.38, korn=b.a*.55+c.a*.45, fl=mix(smoothstep(.525,.625,gross+(netz-.35)*.18),smoothstep(.50,.72,gross*.62+a.a*.42),uFluss)*(.45+.55*uSee);
  F=fl*(.50+.85*korn)+netz*(.10+.26*uSee+.45*fl)+zuf*(.55+.6*netz)+smoothstep(.02,.16,1.-N.y)*.30*uSee; if(uFluss>.01){ float an=atan(P.z,P.x)*.31831, ld=clamp(log2(distance(P,cameraPosition)*.02),0.,5.); float sp=textureLod(uN,vec2(an+r*.021,r*.040+an*.5+uT*.10),ld).a*.6+textureLod(uN,vec2(an*3.+r*.06,r*.13+an*1.5+uT*.24),ld).a*.4; F+=uFluss*exp(-pow((r-29.)/13.,2.))*smoothstep(.44,.66,sp)*(.6+.5*netz); } // Schaumspiralen im Sog
  F=clamp(smoothstep(.34,1.05,F),0.,1.)*.94; mu=a.a*.45+b.a*.35+c.a*.35; D=.045*a.a*uSee; }
vec3 dunst(vec3 c,vec3 P,float weit){ float d=distance(P,cameraPosition), k=1.-exp(-d*d*weit); return mix(c,uHor*(.80+.25*uSonne),k*uFilm); }`;

/** Kachelbare Karte 512: rg Steigung, b Schaumnetz, a Rauschen */
export function backen(R) {
  const N = 512, rt = new THREE.WebGLRenderTarget(N, N, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8 }); rt.texture.name = 'flut:rauschen';
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 u;
  vec2 h(vec2 p,float n){ p=mod(p,n); return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
  float g(vec2 p,float n){ p*=n; vec2 i=floor(p),f=fract(p),w=f*f*f*(f*(f*6.-15.)+10.); float a=dot(h(i,n)-.5,f),b=dot(h(i+vec2(1,0),n)-.5,f-vec2(1,0)),c=dot(h(i+vec2(0,1),n)-.5,f-vec2(0,1)),d=dot(h(i+vec2(1,1),n)-.5,f-vec2(1,1)); return mix(mix(a,b,w.x),mix(c,d,w.x),w.y); }
  float f(vec2 p){ float s=0.,a=1.; for(int i=0;i<6;i++){ s+=a*g(p+float(i)*.137,4.*exp2(float(i))); a*=.52; } return s; }
  float zell(vec2 p,float n){ p+=vec2(g(p+.2,n*.5),g(p+.6,n*.5))*.05; p*=n; vec2 i=floor(p),q=fract(p); float a=9.,b=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 o=vec2(x,y),r=o+h(i+o,n)-q; float d=dot(r,r); if(d<a){ b=a; a=d; } else b=min(b,d); } return sqrt(b)-sqrt(a); }
  void main(){ float e=1./512., a=f(u), x=f(u+vec2(e,0.)), y=f(u+vec2(0.,e)); float z=(1.-smoothstep(0.,.30,zell(u,9.)))*.55+(1.-smoothstep(0.,.34,zell(u+.37,21.)))*.4+(1.-smoothstep(0.,.4,zell(u+.71,47.)))*.25; z*=.55+1.5*clamp(a+.35,0.,1.); gl_FragColor=vec4(clamp((a-x)*14.+.5,0.,1.),clamp((a-y)*14.+.5,0.,1.),clamp(z,0.,1.),clamp(a*1.05+.5,0.,1.)); }` });
  const s = new THREE.Scene(), o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.frustumCulled = false; s.add(o); const t = R.getRenderTarget(); R.setRenderTarget(rt); R.render(s, new THREE.Camera()); R.setRenderTarget(t); o.geometry.dispose(); m.dispose(); uni.uN.value = rt.texture;
  const px = new Uint8Array(N * N * 4); R.readRenderTargetPixels(rt, 0, 0, N, N, px); rt.dicht = new Uint8Array(N * N); for (let i = 0; i < N * N; i++) rt.dicht[i] = px[i * 4 + 3]; return rt; // Kanal a auch für den Prozessor: Umriss der Gischt
}
/** Abstand zum nächsten Hindernis (0..8 m), Karte über der Arena */
export function abstand(kreise) {
  const N = 256, d = new Uint8Array(N * N), G = 220; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = ((i + .5) / N - .5) * G, z = ((j + .5) / N - .5) * G; let m = 8; for (const [a, b, r] of kreise) m = Math.min(m, Math.hypot(x - a, z - b) - r); d[j * N + i] = Math.max(0, Math.min(255, m / 8 * 255)); }
  const t = new THREE.DataTexture(d, N, N, THREE.RedFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; t.name = 'flut:abstand'; uni.uAbst.value = t; return t;
}
