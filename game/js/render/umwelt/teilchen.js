// Teilchen der Umwelt: was aufgewirbelt wird und liegen bleibt, stehender Dunst, Luft je Ecke. Bewegung komplett im Shader.
import * as THREE from 'three';
import { Pool, quad, clock, heightAt } from '../vfx/core.js';
import { uni, WELLE, LICHT, DREH } from './glsl.js'; import { AN } from '../arena/schnell.js';
const rnd = (a, b) => a + (b - a) * Math.random(), eins = { value: 1 }, col = (h, k = 1) => new THREE.Color(h).multiplyScalar(k);
export const ART = { GLUT: 0, KORN: 1, EIS: 2, BLATT: 3, FEDER: 4 };

// ---------- Loses: fliegt, springt, bleibt liegen, vergeht ----------
export class Loses {
  constructor(scene, cap) {
    this.p = new Pool(scene, { name: 'loses', geometry: quad(), capacity: cap, order: 13, layout: [['pA', 4], ['pB', 4], ['pC', 4], ['pD', 4]], uniforms: { ...uni, uGain: eins },
      vert: `varying vec2 vP; varying vec4 vC; varying vec3 vF; flat varying int vK; ${LICHT}
      void main(){ float t=uT-pA.w; vK=int(pC.x+.5); if(t<0.||t>pC.z){ gl_Position=vec4(2.,2.,2.,1.); return; }
        float g=vK==0?7.:vK<3?11.:vK==3?1.5:.9, hs=hash1(pC.y), b0=heightAt(pA.xz)+.03, h0=max(pA.y-b0,0.), zug=vK>2?1.1:.25;
        float vy=pB.y, t1=(vy+sqrt(vy*vy+2.*g*h0))/g, v2=vK<3?(g*t1-vy)*.34:0., t2=2.*v2/g; vec2 weg=pB.xz*(1.-exp(-zug*min(t,t1)))/zug; vec3 P=vec3(pA.x,0.,pA.z); P.xz+=weg; float land=ground(pA.xz+pB.xz*(1.-exp(-zug*t1))/zug), liegt=0.;
        if(t<t1||land<.5){ P.y=b0+h0+vy*t-.5*g*t*t; if(vK>2) P.xz+=vec2(sin(t*3.1+hs*40.),cos(t*2.6+hs*70.))*.22*min(t,1.); }
        else { float u=min(t-t1,t2); P.xz+=pB.xz*.33*u; liegt=t2>0.?smoothstep(.55,1.,u/max(t2,.001)):1.; P.y=heightAt(P.xz)+.03+v2*u-.5*g*u*u; }
        float w0=pC.w, cw=cos(w0),sw=sin(w0); if(dot(P.xz,P.xz)<${(DREH * DREH).toFixed(1)}&&liegt>0.){ vec2 q=vec2(P.x*cw-P.z*sw,P.x*sw+P.z*cw); P.xz=vec2(q.x*uUR_.x+q.y*uUR_.y,-q.x*uUR_.y+q.y*uUR_.x); } // liegt auf der Scheibe und dreht mit
        float a=hs*6.28+(1.-liegt)*t*(vK>2?2.2:9.)*(hs-.5)*2., rest=smoothstep(pC.z,pC.z-1.2,t); vec2 q=rot2(a)*(position.xy*(vK==0?vec2(1.):vK==1?vec2(1.,.72):vK==2?vec2(.42,1.):vK==3?vec2(1.,.5):vec2(1.,.36)));
        float kipp=vK==0?0.:(1.-liegt)*sin(t*(vK>2?3.:11.)+hs*9.); vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), o=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); vec3 luft=r*q.x+o*q.y*(1.-.75*abs(kipp)), flach=vec3(q.x,0.,q.y);
        float gr=pB.w*(vK==0?mix(1.,.6,liegt):1.)*(.55+.45*rest); vec4 mv=viewMatrix*vec4(P+mix(luft,flach,liegt)*gr,1.); mv.z+=.05; gl_Position=projectionMatrix*mv; vP=position.xy;
        float heiss=vK==0?exp(-t/pD.w):0.; vC=vec4(pD.rgb,rest); vF=vec3(heiss,.75+.35*sin(a*2.+kipp*2.),hs); vC.rgb*=vK==0?1.:1.; if(vK!=0) vC.rgb*=1.+uLicht(P,vec3(0.,1.,0.),.8)*.45; }`.replace(/uUR_/g, 'uUR').replace('void main', 'uniform vec2 uUR; void main'),
      frag: `varying vec2 vP; varying vec4 vC; varying vec3 vF; flat varying int vK; void main(){ float r=length(vP), a=0.; vec3 c;
        if(vK==0){ float k=vF.x*(.8+.2*sin(uT*14.+vF.z*60.)); a=smoothstep(1.,.45,r); c=mix(vec3(.035,.03,.028),vC.rgb*(1.+2.6*k*k)*smoothstep(1.1,.0,r*.8),smoothstep(.02,.35,k)); a*=mix(.75,1.,k); float s=a*vC.a; gl_FragColor=vec4(c*s,s*mix(1.,.55,k)); }
        else { float w=atan(vP.y,vP.x); if(vK==1) a=step(r,.74+.09*sin(w*2.+vF.z*30.)+.08*sin(w*5.+vF.z*9.)+.07*sin(w*7.+vF.z*51.)); else if(vK==2) a=step(abs(vP.x)+abs(vP.y)*.9,.95); else if(vK==3) a=step(abs(vP.y),(1.-vP.x*vP.x)*.95); else a=step(abs(vP.y),(1.-vP.x*vP.x)*(.8+.2*sin(vP.x*26.)));
          if(a<.5) discard; c=vC.rgb*vF.y*(vP.y>0.?1.12:.82); if(vK==2) c+=vec3(.5,.7,.9)*smoothstep(.2,0.,abs(vP.x))*.5; if(vK>2) c*=1.-.35*smoothstep(.12,0.,abs(vP.y)); gl_FragColor=vec4(c*vC.a,vC.a); } }` });
  }
  /** Schwall aus n Teilen; auf = Wurf nach oben, weit = nach außen, dx/dz Richtung */
  wurf(art, x, z, n, { auf = 4, weit = 3, r = .4, dx = 0, dz = 0, gr = .06, farbe, dauer = 7, kuehl = 1.6, h = .2, nach = 0 }) {
    const D = this.p.d, t = clock.value + nach; for (let i = 0; i < n; i++) {
      const w = rnd(0, 6.283), k = Math.sqrt(Math.random()), v = weit * rnd(.25, 1), L = dauer * rnd(.7, 1.25), o = this.p.alloc(t + L), px = x + Math.cos(w) * r * k, pz = z + Math.sin(w) * r * k, f = rnd(.75, 1.2);
      D[o] = px; D[o + 1] = heightAt(px, pz) + h * Math.random(); D[o + 2] = pz; D[o + 3] = t + Math.random() * .05; D[o + 4] = Math.cos(w) * v + dx * weit * .7; D[o + 5] = auf * rnd(.35, 1); D[o + 6] = Math.sin(w) * v + dz * weit * .7; D[o + 7] = gr * rnd(.6, 1.35);
      D[o + 8] = art; D[o + 9] = Math.random() * 97; D[o + 10] = L; D[o + 11] = Math.atan2(uni.uUR.value.y, uni.uUR.value.x); D[o + 12] = farbe.r * f; D[o + 13] = farbe.g * f; D[o + 14] = farbe.b * f; D[o + 15] = kuehl * rnd(.6, 1.4);
    }
  }
}

// ---------- Dunst: quillt am Boden nach außen und steht noch eine Weile ----------
const RAUCH = `float wolke(vec2 p, float s, float k){ float n=fbm(p*1.35+s*17.)*.62+fbm(p*3.1-s*9.)*.38; return smoothstep(1.,.15,length(p))*smoothstep(k,k+.42,n); }`;
export class Dunst {
  constructor(scene, cap) {
    this.p = new Pool(scene, { name: 'dunst', geometry: quad(), capacity: cap, order: 22, layout: [['pA', 4], ['pB', 4], ['pC', 4], ['pD', 4]], uniforms: { ...uni, uGain: eins },
      vert: `varying vec2 vP; varying vec4 vC; varying vec2 vS; varying float vH; ${LICHT} ${WELLE}
      void main(){ float t=uT-pA.w, k=t/pC.y; if(t<0.||k>=1.){ gl_Position=vec4(2.,2.,2.,1.); return; } float e=1.-exp(-t*2.4); vec3 P=pA.xyz; P.xz+=pB.xz*e/2.4+vec2(.28,.12)*t; P.y+=pB.y*t; float R=mix(pB.w,pC.x,1.-exp(-t*1.5));
        vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), o=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); vP=position.xy; float tb=o.y*R*.62; P.y+=max(tb-.30,0.); vH=P.y-pA.y+.35+position.y*tb; P+=r*position.x*R+o*position.y*R*.62; // hebt die Wolke an, damit der Boden sie nicht gerade abschneidet
        gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
        vS=vec2(pC.z,k); vC=vec4(pD.rgb*(1.+uLicht(pA.xyz+vec3(0.,.6,0.),vec3(0.,1.,0.),1.)*.32),pD.a*smoothstep(0.,.08,k)*pow(1.-k,1.4)); }`,
      frag: `varying vec2 vP; varying vec4 vC; varying vec2 vS; varying float vH; ${RAUCH} void main(){ float a=smoothstep(.02,.45,vH)*wolke(vP+vec2(vS.y*.3,-vS.y*.5),vS.x,.22+.25*vS.y)*smoothstep(1.,.55,length(vP))*vC.a; if(a<.004) discard; float o=fbm(vP*1.8+vS.x*5.); gl_FragColor=vec4(vC.rgb*(.72+.5*o+.22*vP.y)*a,a); }` });
  }
  ring(x, z, n, R, farbe, a, { dauer = 4, dx = 0, dz = 0, nach = 0, hoch = .12, gross = 1 } = {}) {
    const D = this.p.d, t = clock.value + nach; for (let i = 0; i < n; i++) { const w = (i + Math.random()) / n * 6.283, L = dauer * rnd(.7, 1.3), o = this.p.alloc(t + L), v = R * rnd(1.1, 2.1), px = x + Math.cos(w) * R * .15, pz = z + Math.sin(w) * R * .15;
      D[o] = px; D[o + 1] = heightAt(px, pz) + .35; D[o + 2] = pz; D[o + 3] = t; D[o + 4] = Math.cos(w) * v + dx * R; D[o + 5] = hoch * rnd(.5, 1.5); D[o + 6] = Math.sin(w) * v + dz * R; D[o + 7] = .35 * gross; D[o + 8] = (.9 + R * .22) * gross * rnd(.75, 1.25); D[o + 9] = L; D[o + 10] = Math.random(); D[o + 11] = 0; D[o + 12] = farbe.r; D[o + 13] = farbe.g; D[o + 14] = farbe.b; D[o + 15] = a * rnd(.6, 1.1); }
  }
}

// ---------- Luft je Ecke ----------
// Volk: zwei Sorten. Farbe, Größe, Fall (m/s, negativ = steigt), Art 0 Punkt/Funkeln 1 Flocke 2 Blatt/Feder 3 Seelenlicht
const LUFT = {
  Human: [['#fff3dc', 1.6, .030, .18, 0, .84], ['#eef3fa', .62, .060, .32, 2, .16]],
  Orc: [['#ff7a22', 3.0, .034, -.75, 0, .55], ['#4a4038', .55, .050, .30, 1, .45]],
  Elf: [['#ffd27a', 1.7, .032, -.05, 0, .5], ['#c8622a', .75, .100, .55, 2, .5]],
  Undead: [['#9fd8c8', 1.5, .060, -.12, 3, .22], ['#8f86a8', .60, .046, .22, 1, .78]],
  Tideshell: [['#e6fbff', 1.7, .030, .10, 0, .6], ['#cfe3e6', .60, .055, .12, 1, .4]],
  Bronzehorn: [['#ffd890', 1.6, .030, .05, 0, .4], ['#e8e4da', .70, .055, .30, 1, .6]],
  Dunefang: [['#ffd9a0', 1.5, .028, .02, 0, .35], ['#c9a473', .62, .050, .10, 1, .65]],
  Mitte: [['#ffe2a6', 1.35, .026, .04, 0, .85], ['#d9cdb8', .50, .040, .10, 1, .15]],
};
const BOX = [46, 8.5, 36];
export function createLuft(scene, n, ecken) {
  const V = [...ecken.map(e => LUFT[e] || LUFT.Human), LUFT.Mitte], fa = [], we = []; for (const v of V) for (const [f, k, g, fall, art, teil] of v) { const c = col(f, k); fa.push(new THREE.Vector4(c.r, c.g, c.b, teil)); we.push(new THREE.Vector3(g, fall, art)); }
  const g = new THREE.InstancedBufferGeometry(), q = quad(); g.index = q.index; g.setAttribute('position', q.attributes.position); const s = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) s[i] = Math.random(); g.setAttribute('pS', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...uni, uT: clock, uZ: { value: new THREE.Vector3() }, uF: { value: fa }, uW: { value: we } },
    vertexShader: `attribute vec4 pS; uniform float uT; uniform vec3 uZ; uniform vec4 uF[10]; uniform vec3 uW[10]; varying vec2 vP; varying vec4 vC; flat varying int vA; ${LICHT} ${WELLE}
    void main(){ vec3 B=vec3(${BOX.map(x => x.toFixed(1)).join()}); vec3 o0=uZ+(fract(pS.xyz-uZ/B)-.5)*B; float mitte=max(abs(o0.x),abs(o0.z)); int e=dot(o0.xz,o0.xz)<900.+500.*pS.w?4:(o0.x<0.?(o0.z<0.?0:3):(o0.z<0.?1:2)); int k=e*2+(pS.w*.999>uF[e*2].w?1:0); vec4 f=uF[k]; vec3 w=uW[k]; float h=fract(pS.w*53.7), tm=uT*(.7+.6*h);
      vec3 q=vec3(pS.x*B.x+tm*.42+sin(tm*.7+h*40.)*.5,pS.y*B.y-tm*w.y,pS.z*B.z+tm*.17+cos(tm*.6+h*30.)*.5); if(w.z>2.5) q.xz+=vec2(sin(tm*.5+h*20.),cos(tm*.37+h*50.))*1.6;
      vec3 P; P.xz=uZ.xz+(fract((q.xz-uZ.xz)/B.xz)-.5)*B.xz; float y=fract(q.y/B.y); P.y=y*B.y-.3; vec2 st=uStoss(P.xz); P.xz+=st*1.6; P.y+=length(st)*.8;
      vec3 d=(P-vec3(uZ.x,P.y,uZ.z))/B; float a=smoothstep(.5,.40,max(abs(d.x),abs(d.z)))*smoothstep(0.,.12,y)*smoothstep(1.,.7,y); vA=int(w.z+.5); float fl=vA==0?.35+.65*pow(.5+.5*sin(uT*(2.+3.*h)+h*90.),3.):vA==3?.6+.4*sin(uT*1.7+h*60.):1.; float gr=w.x*(.6+.9*h)*(vA==3?2.6:1.);
      float dr=uT*(1.+h*2.)*(vA==2?1.3:.4)+h*50., cw=cos(dr), sw=sin(dr); vec2 p=position.xy*(vA==2?vec2(1.,.42*(.35+.65*abs(sin(dr*1.7)))):vec2(1.)); p=mat2(cw,-sw,sw,cw)*p; vec4 mv=viewMatrix*vec4(P,1.); float weit=-mv.z; mv.xy+=p*(vA==0?clamp(gr,weit*.00075,weit*.0021):min(max(gr,weit*.00075),weit*.004)); a*=smoothstep(3.,7.5,weit); /* nah an der Kamera keine Scheiben */ gl_Position=projectionMatrix*mv; vP=position.xy;
      vec3 li=uUN>0?uLicht(P,vec3(0.,1.,0.),1.)*.3:vec3(0.); vC=vec4(f.rgb*fl*(vA==0||vA==3?vec3(1.):vec3(1.)+li*2.)+(vA==0?li*.35:vec3(0.)),a*(vA==0?.85:vA==3?.55:.8)); }`,
    fragmentShader: `varying vec2 vP; varying vec4 vC; flat varying int vA; void main(){ float r=length(vP), a; if(vA==0){ a=max(exp(-r*r*7.)-.0009,0.)*.7; gl_FragColor=vec4(vC.rgb*a*vC.a,a*vC.a*.25); } else if(vA==3){ a=exp(-r*r*4.)*.55+smoothstep(.34,.12,r); a*=smoothstep(1.,.7,r); gl_FragColor=vec4(vC.rgb*a*vC.a,a*vC.a*.15); } else { a=vA==1?smoothstep(1.,.6,length(vP*vec2(1.,1.5)+vec2(.12*sin(vP.y*7.),.16*sin(vP.x*5.+1.)))+.1*sin(vP.x*9.+vP.y*6.)):step(abs(vP.y),1.-vP.x*vP.x); if(a<.01) discard; a*=vC.a; gl_FragColor=vec4(vC.rgb*(.8+.3*vP.y)*a,a); } }` });
  const o = new THREE.Mesh(g, m); o.name = 'umwelt:luft'; o.frustumCulled = false; o.renderOrder = 24; o.matrixAutoUpdate = false; scene.add(o);
  return { mesh: o, material: m, menge(k) { g.instanceCount = Math.round(n * k); o.visible = k > 0; }, update(at) { m.uniforms.uZ.value.set(at.x, 0, at.z - at.d * .06); }, dispose() { o.removeFromParent(); g.dispose(); m.dispose(); } };
}

// ---------- Bodennebel je Ecke: liegt still, weicht dem Druck aus ----------
const NEBEL = { Human: ['#b9c4cf', .13], Orc: ['#8a6a4c', .10], Elf: ['#c79a72', .11], Undead: ['#77719a', .22], Tideshell: ['#a9c6cc', .20], Bronzehorn: ['#b8a88c', .11], Dunefang: ['#c4a074', .16] };
/** Achteck um den Kreis mit Radius .96, weiter außen ist der Nebel unsichtbar dünn: ein Viertel weniger Fläche als das Viereck */
function achteck() { const r = .96 / Math.cos(Math.PI / 8), p = [0, 0, 0], i = []; for (let k = 0; k < 8; k++) { const w = (k + .5) * Math.PI / 4; p.push(Math.cos(w) * r, Math.sin(w) * r, 0); i.push(0, k + 1, (k + 1) % 8 + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(i); return g; }
export function createNebel(scene, n, ecken) {
  const g = new THREE.InstancedBufferGeometry(), q = AN.nebel ? achteck() : quad(); g.index = q.index; g.setAttribute('position', q.attributes.position); const A = new Float32Array(n * 4 * 4), B = new Float32Array(n * 4 * 4); let i = 0;
  ecken.forEach((e, t) => { const [f, a] = NEBEL[e] || NEBEL.Human, c = col(f), sx = t === 0 || t === 3 ? -1 : 1, sz = t < 2 ? -1 : 1; for (let k = 0; k < n; k++, i++) { const x = sx * rnd(38, 77), z = sz * rnd(38, 77); A.set([x, heightAt(x, z) + .5, z, rnd(3, 6.5)], i * 4); B.set([c.r, c.g, c.b, a * rnd(.6, 1.2)], i * 4); } });
  g.setAttribute('nA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('nB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = n * 4;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...uni, uT: clock },
    vertexShader: `attribute vec4 nA,nB; uniform float uT; varying vec2 vP; varying vec4 vC; varying float vS; varying float vH; ${LICHT} ${WELLE} void main(){ vec3 P=nA.xyz; float s=nA.x*.37+nA.z*.71; P.xz+=vec2(sin(uT*.07+s),cos(uT*.06+s*1.7))*2.5; vec2 st=uStoss(P.xz); P.xz+=st*3.; vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), o=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); float tb=o.y*nA.w*.36; P.y+=max(tb-.35,0.); vH=P.y-nA.y+.5+position.y*tb; vP=position.xy; vS=s; vC=vec4(nB.rgb*(1.+uLicht(P+vec3(0.,.5,0.),vec3(0.,1.,0.),1.)*.4),nB.a*(1.-min(length(st),.8))); gl_Position=projectionMatrix*viewMatrix*vec4(P+r*position.x*nA.w+o*position.y*nA.w*.36,1.); }`,
    fragmentShader: `uniform float uT; varying vec2 vP; varying vec4 vC; varying float vS; varying float vH; float h2(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); } float v2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
    void main(){ float r=length(vP); if(r>1.) discard; vec2 q=vP*vec2(2.2,1.1)+vS*9.+vec2(uT*.06,0.); float n=v2(q)*.6+v2(q*2.3+uT*.04)*.4, a=smoothstep(.02,.7,vH)*smoothstep(1.,.1,r)*smoothstep(.25,.75,n)*vC.a; gl_FragColor=vec4(vC.rgb*(.8+.4*n)*a,a); }` });
  const o = new THREE.Mesh(g, m); o.name = 'umwelt:nebel'; o.frustumCulled = false; o.renderOrder = 21; o.matrixAutoUpdate = false; scene.add(o); return { mesh: o, dispose() { o.removeFromParent(); g.dispose(); m.dispose(); } };
}
