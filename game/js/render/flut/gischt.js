// Gischt, Tropfen, Trümmer. Alles rechnet der Vertexshader aus Zeit und Front, ohne Arbeit je Bild auf dem Prozessor.
import * as THREE from 'three';
import { uni, KOPF, FORM, STOFF, BODEN } from './glsl.js';
const MISCH = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
function viele(geo, n, attr, m, name, ordnung) { const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k of Object.keys(geo.attributes)) g.setAttribute(k, geo.attributes[k]); for (const [k, [a, s]] of Object.entries(attr)) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, s)); g.instanceCount = n; const o = new THREE.Mesh(g, m); o.name = 'flut:' + name; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = ordnung; o.userData.n = n; return o; }
const eck = () => new THREE.PlaneGeometry(2, 2);

/** Enger Umriss je Gischtflocke: 12 Ecken, 16 Alter. Ein Quadrat rechnet hier vier von fünf Bildpunkten, die nichts zeigen.
 *  Das Rauschen einer Flocke hängt nur an ihr selbst und die Schwelle steigt mit dem Alter, also passt der Umriss eines Alters für alles danach. */
const ECKEN = 12, ALTER = 16;
export function umriss(A, anzahl, dicht) {
  const N = 512, aus = new Uint8Array(anzahl * ECKEN * ALTER), M = 44, probe = [], st = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const x = (i + .5) / M * 2 - 1, y = (j + .5) / M * 2 - 1, r = Math.hypot(x, y); if (r < 1) probe.push([x, y, r * r, Math.floor((Math.atan2(y, x) / (2 * Math.PI) + 1) * ECKEN) % ECKEN, r]); }
  const les = (u, v) => dicht[(Math.floor((v - Math.floor(v)) * N) & 511) * N + (Math.floor((u - Math.floor(u)) * N) & 511)] / 255, weit = new Float32Array(ECKEN * ALTER), rand = 1.1 * 2 / M, eck = 1 / Math.cos(Math.PI / ECKEN);
  for (let n = 0; n < anzahl; n++) { const s = A[n * 4] * 7 + A[n * 4 + 1] * 3; weit.fill(0); const art = A[n * 4 + 3], ab = [.35, .3, .4, .45][art], stark = [.85, .78, .16, .8][art];
    for (const [x, y, r, e, l] of probe) { const d = (les(x * .13 + s, y * .13 + s) * .62 + les(x * .37 + s * 1.7, y * .37 + s * 1.7) * .42) * (1.28 - r * .8); for (let a = 0; a < ALTER; a++) { const c = a / ALTER; if (st(.36 + .24 * c, .62 + .2 * c, d + .01) * (1 - r) * stark * (1 - st(ab, 1, c)) < .010) break; const k = a * ECKEN + e; if (l > weit[k]) weit[k] = l; } }
    for (let a = 0; a < ALTER; a++) for (let e = 0; e < ECKEN; e++) { const m = Math.max(weit[a * ECKEN + e], weit[a * ECKEN + (e + ECKEN - 1) % ECKEN]); aus[(n * ALTER + a) * ECKEN + e] = m ? Math.min(255, Math.ceil(Math.min(1, m + rand) * eck / 1.04 * 255)) : 0; } }
  const t = new THREE.DataTexture(aus, ECKEN * ALTER, anzahl, THREE.RedFormat); t.unpackAlignment = 1; t.needsUpdate = true; t.name = 'flut:umriss'; return t;
}
const vieleck = () => { const g = new THREE.BufferGeometry(), P = [0, 0, -1], I = []; for (let e = 0; e < ECKEN; e++) { const w = e / ECKEN * 2 * Math.PI; P.push(Math.cos(w), Math.sin(w), e); I.push(0, e + 1, (e + 1) % ECKEN + 1); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g; };

/** art 0 Fuß, 1 Kamm, 2 Luft voraus, 3 Einschlag an einem Bau (iB = x, z, Radius) */
export function createGischt(anzahl, orte, dicht) {
  const teile = [[0, .32], [1, .42], [2, .06], [3, .20]], A = new Float32Array(anzahl * 4), B = new Float32Array(anzahl * 4); let i = 0;
  // gemischt ablegen, damit ein kleinerer instanceCount von allem etwas behält
  for (; i < anzahl; i++) { let r = (i * .618034) % 1, art = 0; for (const [a, k] of teile) { if (r < k) { art = a; break; } r -= k; } A.set([Math.random(), Math.random(), Math.random(), art], i * 4); if (art === 3) { const o = orte[Math.floor(Math.random() * orte.length)]; B.set([o[0], o[1], o[2], Math.random()], i * 4); } }
  const tu = umriss(A, anzahl, dicht), m = new THREE.ShaderMaterial({ uniforms: { ...uni, uUmriss: { value: tu } }, ...MISCH,
    vertexShader: `${KOPF} ${FORM} ${BODEN} uniform sampler2D uUmriss; attribute vec4 iA,iB; varying vec2 p; varying vec4 c; varying float s;
    void main(){ int art=int(iA.w+.5); float L=art==0?1.5+iA.z*1.3:art==1?2.2+iA.z*1.6:art==2?3.+iA.z*2.:2.6+iA.z*1.5, k, f=0., fa=0.; vec3 P; float gr, al, sl; s=iA.x*7.+iA.y*3.;
      if(art<3){ float z=uT/L+iA.y, r=floor(z); k=fract(z); float x=(h1(iA.x*37.+r*.731)*2.-1.); x=x*85.+x*x*x*60.; float h2=h1(iA.z*51.+r*.377); 
        if(art==0){ vec3 q=welle(x,.915,sl); P=q; P.y=max(P.y,.5); P.z+=2.+k*(1.+7.*h2)-3.*k*k*4.; P.y+=(3.+12.*h2)*k*(1.35-k)+1.; gr=mix(1.4,5.4,sqrt(k))*(.6+.8*h2); al=.85*smoothstep(0.,.08,k)*(1.-smoothstep(.35,1.,k)); }
        else if(art==1){ float b=bricht(x); bool ab=h1(iA.y*23.+r)<b*.62; vec3 q=welle(x,ab?.60+.02*h2:mix(.50,.57,h2),sl); P=q; if(ab){ P.z+=k*(1.+4.*h2); P.y-=1.+4.*k+17.*k*k; gr=mix(1.5,3.4,k)*(.6+.8*h2); fa=1.; } else { P.z+=mix(-17.,-6.,b)*k*(.5+h2); P.y+=(5.+7.*h2)*k-3.*k*k*b; gr=mix(1.6,7.5,k)*(.6+.8*h2); } al=.78*smoothstep(0.,.1,k)*(1.-smoothstep(.3,1.,k)); }
        else { P=vec3(x,2.+5.*h2,uFront+14.+30.*k*(.4+h2)); gr=mix(6.,15.,k); al=.16*smoothstep(0.,.25,k)*(1.-smoothstep(.4,1.,k)); }
        if(uFront<-130.) al*=art==2?0.:1.; }
      else { float t=(uFront-iB.y+iB.z)/19.-iA.z*.35; k=t/L; if(k<0.||k>1.){ gl_Position=vec4(2.,2.,2.,1.); return; } float w=(iA.x*2.-1.)*1.7, h=iA.y; P=vec3(iB.x+sin(w)*iB.z*(1.+k*1.6),0.,iB.y-cos(w)*iB.z+k*13.); P.y=max(uPegel,0.)*.6+(18.+22.*h)*k*(1.05-k)*1.3+2.; gr=mix(1.4,6.,sqrt(k))*(.7+.6*iB.w); al=.8*smoothstep(0.,.05,k)*(1.-smoothstep(.45,1.,k)); }
      p=position.z<0.?vec2(0.):position.xy*texelFetch(uUmriss,ivec2(int(position.z+.5)+12*int(clamp(k,0.,.999)*16.),gl_InstanceID),0).r*1.04; float w=s*5.+k*.7; mat2 R=mat2(cos(w),-sin(w),sin(w),cos(w)); vec4 mv=viewMatrix*vec4(P,1.); float dn=-mv.z; al*=smoothstep(2.,9.,dn); if(fa>.5) al*=.62; mv.xy+=fa>.5?p*gr*vec2(.75,2.5):R*p*gr; gl_Position=projectionMatrix*mv; c=vec4(k,al,clamp(P.y/40.,0.,1.),dn); }`,
    fragmentShader: `${KOPF} varying vec2 p; varying vec4 c; varying float s; void main(){ float r=dot(p,p); if(r>1.) discard; vec4 a=texture2D(uN,p*.13+s), b=texture2D(uN,p*.37+s*1.7); float d=a.a*.62+b.a*.42, k=smoothstep(.36+.24*c.x,.62+.2*c.x,d*(1.28-r*.8)); k*=(1.-r)*c.y; if(k<.006) discard; float l=.30+1.15*smoothstep(.25,.85,d*.75+p.y*.22+.12*b.a); vec3 o=uSchaum*(uSonne*(.42+.65*c.z)+uHor*.42)*l; o=mix(o,uHor*(.80+.25*uSonne),(1.-exp(-c.w*c.w*.0000085))*uFilm); gl_FragColor=vec4(o*k,k); }` });
  m.addEventListener('dispose', () => tu.dispose()); return viele(vieleck(), anzahl, { iA: [A, 4], iB: [B, 4] }, m, 'gischt', 30);
}

export function createTropfen(anzahl, orte) {
  const A = new Float32Array(anzahl * 4), B = new Float32Array(anzahl * 4); for (let i = 0; i < anzahl; i++) { A.set([Math.random(), Math.random(), Math.random(), i % 3 === 2 ? 1 : 0], i * 4); const o = orte[Math.floor(Math.random() * orte.length)]; B.set([o[0], o[1], o[2], Math.random()], i * 4); }
  const m = new THREE.ShaderMaterial({ uniforms: uni, ...MISCH,
    vertexShader: `${KOPF} ${FORM} attribute vec4 iA,iB; varying vec2 p; varying float al;
    void main(){ float t,L=1.3+iA.z*1.1,sl; vec3 P,W; if(iA.w<.5){ float z=uT/L+iA.y, r=floor(z); t=fract(z)*L; float x=(h1(iA.x*37.+r*.731)*2.-1.), h=h1(iA.z*51.+r*.377), oben=step(.6,h1(iA.x*11.+r)); x=x*80.+x*x*x*50.; vec3 q=welle(x,oben>.5?.565:.91,sl); W=vec3((h-.5)*7.,oben>.5?3.+4.*h:8.+13.*h,oben>.5?6.*h:4.+11.*h); P=q; P.y=max(P.y,.5); }
      else { t=(uFront-iB.y+iB.z)/19.-iA.z*.5; if(t<0.||t>L*1.8){ gl_Position=vec4(2.,2.,2.,1.); return; } float w=(iA.x*2.-1.)*1.8; W=vec3(sin(w)*9.,14.+17.*iA.y,3.+9.*iB.w); P=vec3(iB.x+sin(w)*iB.z,3.,iB.y-cos(w)*iB.z); L*=1.8; }
      P+=W*t; P.y-=.5*13.*t*t; W.y-=13.*t; vec4 mv=viewMatrix*vec4(P,1.); vec2 r=normalize((viewMatrix*vec4(W,0.)).xy+1e-3); float g=max(.05+.06*iA.x,-mv.z*.0009); mv.xy+=r*position.y*g*(1.+length(W)*.10)+vec2(-r.y,r.x)*position.x*g; al=smoothstep(0.,.06,t)*(1.-smoothstep(.6,1.,t/L))*smoothstep(1.5,5.,-mv.z); p=position.xy; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `${KOPF} varying vec2 p; varying float al; void main(){ float a=smoothstep(1.,.2,length(p))*al*.8; if(a<.01) discard; gl_FragColor=vec4(uSchaum*(uSonne*.9+uHor*.5)*a,a); }` });
  return viele(eck(), anzahl, { iA: [A, 4], iB: [B, 4] }, m, 'tropfen', 31);
}

/** Balken, Fässer und Schilde: reiten erst auf der Welle, treiben dann auf dem Wasser und bleiben beim Ablaufen kurz liegen */
export function createTruemmer(anzahl, farben) {
  const lege = teile => { const P = [], N = [], T = []; for (let [g, x, y, z, rz = 0, rx = 0, t = 0] of teile) { g = g.toNonIndexed(); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) T.push(t); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('tuch', new THREE.Float32BufferAttribute(T, 1)); return g; };
  const pfahl = [], stange = new THREE.PlaneGeometry(2.3, 1.7, 8, 3); for (let i = 0; i < 6; i++) { const l = 4.2 + .7 * Math.sin(i * 2.4); if (i !== 4) pfahl.push([new THREE.CylinderGeometry(.24, .27, l, 8), l / 2 - 2, 0, (i - 2.5) * .56, -Math.PI / 2], [new THREE.ConeGeometry(.24, .7, 8), l - 1.65, 0, (i - 2.5) * .56, -Math.PI / 2]); } pfahl.push([new THREE.BoxGeometry(.24, .2, 3.6), -.7, .28, 0], [new THREE.BoxGeometry(.24, .2, 3.2), 1.2, .28, .1]);
  stange.attributes.position.array.forEach((v, i, a) => { if (i % 3 === 2) a[i] = .16 * Math.sin(a[i - 2] * 3.1) * (1 + a[i - 2] * .4); });
  const formen = [new THREE.BoxGeometry(3.6, .16, .42, 6, 1, 1), new THREE.CylinderGeometry(.42, .42, 1.15, 12, 3), lege([[new THREE.CylinderGeometry(.86, .86, .10, 22, 1), 0, 0, 0, 0, 0, 1], [new THREE.TorusGeometry(.86, .07, 6, 22), 0, 0, 0, 0, Math.PI / 2], [new THREE.SphereGeometry(.24, 10, 6), 0, .08, 0]]), new THREE.BoxGeometry(1.7, .12, 1.3, 4, 1, 3), lege(pfahl), lege([[new THREE.CylinderGeometry(.07, .08, 5.2, 7), 0, 0, 0, -Math.PI / 2], [stange, 1.3, 0, .95, 0, Math.PI / 2, 1]])], g = new THREE.Group(); g.name = 'flut:truemmer';
  formen[0].attributes.position.array.forEach((v, i, a) => { if (i % 3 === 1) a[i] = v + .10 * Math.sin(a[i - 1] * 1.3); }); formen[1].attributes.position.array.forEach((v, i, a) => { if (i % 3 === 0) { const b = 1 + .16 * (1 - (a[i + 1] / .575) ** 2); a[i] *= b; a[i + 2] *= b; } }); formen.forEach(f => { f.computeVertexNormals(); if (!f.attributes.tuch) f.setAttribute('tuch', new THREE.Float32BufferAttribute(new Float32Array(f.attributes.position.count), 1)); });
  const m = new THREE.ShaderMaterial({ uniforms: uni, side: THREE.DoubleSide, vertexShader: `${KOPF} ${FORM} ${BODEN} attribute vec4 iA,iB; attribute float tuch; varying vec3 P,N; varying vec3 f; varying vec3 q; varying float tu;
    mat3 dreh(vec3 a,float w){ float c=cos(w),s=sin(w),o=1.-c; return mat3(o*a.x*a.x+c,o*a.x*a.y+a.z*s,o*a.z*a.x-a.y*s,o*a.x*a.y-a.z*s,o*a.y*a.y+c,o*a.y*a.z+a.x*s,o*a.z*a.x+a.y*s,o*a.y*a.z-a.x*s,o*a.z*a.z+c); }
    void main(){ float t=(uFront-iA.y)/19., sl; if(t<0.){ gl_Position=vec4(2.,2.,2.,1.); return; } float D=2.2+iB.x*3.4; vec3 o; float ruhe;
      if(t<D){ float k=t/D; o=welle(iA.x+(iB.y-.5)*9.*k,mix(.93,.62+.12*iB.y,k*k),sl); o.z+=.7; o.y=max(o.y,.4)+.5*sin(t*5.+iB.x*9.); ruhe=0.; }
      else { float d=t-D, w=uSee*uSee; vec2 r=vec2(iA.x+(iB.y-.5)*9.,iA.y+D*13.+2.2*min(d,9.)*(.5+iB.x)); r=mix(r,r*.86+vec2(sin(iB.z*6.28),cos(iB.z*6.28))*3.,smoothstep(0.,9.,d)); float b=length(r)<46.?-40.:hoehe(r); o=vec3(r.x,max(see(r)-.05,b+.12),r.y); if(d<1.2) o.y-=(1.2-d)*2.; ruhe=min(d/3.,1.); }
      vec3 ax=normalize(vec3(iB.y-.5,iB.z-.5,iB.x-.45)); mat3 A=dreh(ax,mix(t*(3.+4.*iB.x),.22*sin(uT*1.1+iB.x*9.)*uSee,ruhe)), Y=dreh(vec3(0.,1.,0.),iB.z*6.28+t*.1); vec3 v=Y*(A*(position*(1.05+.6*iB.w))); P=o+v; N=Y*(A*normal); q=position; tu=tuch; f=vec3(iA.z,iA.w,iB.w); gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`,
    fragmentShader: `${KOPF} uniform vec3 uF[5]; varying vec3 P,N,f,q; varying float tu; void main(){ vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.), V=normalize(cameraPosition-P); float h=texture2D(uN,q.xz*vec2(.12,.9)+q.y*.3+f.z).a; vec3 c=mix(uF[int(f.x+.5)],uF[f.z>.5?4:3],tu)*(.26+.72*h); vec3 o=c*(uSonne*max(dot(n,uSun),0.)*2.2+uHor*(.75+.4*n.y)); o+=uSonne*.35*pow(max(dot(n,normalize(V+uSun)),0.),40.); gl_FragColor=vec4(o,1.); }` });
  m.uniforms = { ...uni, uF: { value: farben.map(h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); }) } };
  const teil = [.30, .15, .17, .12, .14, .12]; formen.forEach((geo, j) => { const n = Math.ceil(anzahl * teil[j]), A = new Float32Array(n * 4), B = new Float32Array(n * 4); for (let i = 0; i < n; i++) { let x, z; do { x = (Math.random() * 2 - 1) * 88; z = (Math.random() * 2 - 1) * 86; } while (Math.hypot(x, z) > 18 && Math.hypot(x, z) < 45); A.set([x, z, Math.floor(Math.random() * 3), 0], i * 4); B.set([Math.random(), Math.random(), Math.random(), Math.random()], i * 4); } g.add(viele(geo, n, { iA: [A, 4], iB: [B, 4] }, m, 'truemmer' + j, 2)); });
  return g;
}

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
