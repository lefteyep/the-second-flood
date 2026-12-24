// Lichtkarte: alle bewegten Lichter werden einmal je Bild von oben in eine kleine Karte gemalt. Jeder Stoff liest sie mit zwei Zugriffen,
// egal wie viele Lichter brennen. Linke Hälfte: Farbe mal Stärke, a = 1/Reichweite². Rechte Hälfte: Weg zum Licht (x, z), Höhe des Lichts, Gewicht.
import * as THREE from 'three';
import { LK } from './schalter.js';

export const MAX = 64, NS = 4, NO = 12;    // Lichter, Lichter mit Schatten, Figuren je Licht
export const uLK = { uLK: { value: null }, uLO: { value: new THREE.Vector4(0, 0, .01, 0) }, uLP: { value: new THREE.Vector2(1, 1) } }; // Karte; Mitte x, z, 1/Größe, an; halber Bildpunkt
/** uKraft: di = Licht auf mattem Stoff, sp = Glanz. Für ein einzelnes Licht dieselbe Rechnung wie vorher die Schleife, bei mehreren zählt die gewichtete Richtung */
export const KRAFT = `
uniform sampler2D uLK; uniform vec4 uLO; uniform vec2 uLP;
void uKraft(vec3 P, vec3 N, vec3 V, float wrap, float rau, out vec3 di, out vec3 sp){ di=sp=vec3(0.); vec2 u=(P.xz-uLO.xy)*uLO.z+.5; if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.)))) return;
  u.x=clamp(u.x,uLP.x,1.-uLP.x)*.5; vec4 r=textureLod(uLK,u+vec2(.5,0.),0.); if(r.w<.002) return; vec4 c=textureLod(uLK,u,0.); vec3 d=vec3(r.x,r.z,r.y)/r.w; d.y-=P.y; float i=c.a/r.w, qh=dot(d.xz,d.xz)*i, q=qh+d.y*d.y*i, k=1.-min(q,1.), h=1.-min(qh,.98);
  c.rgb*=k*k/(h*h)*(1.+9.*qh)/(1.+9.*q); vec3 L=d/sqrt(dot(d,d)+.01); di=c.rgb*max((dot(N,L)+wrap)/(1.+wrap),0.); di/=1.+.16*max(di.r,max(di.g,di.b));
  float e=mix(90.,7.,rau); sp=c.rgb*(1.+9.*q)*pow(max(dot(N,normalize(L+V)),0.),e)*mix(1.5,.10,rau); sp/=1.+.05*max(sp.r,max(sp.g,sp.b)); }`;

export function createLichtkarte(R, groesse) {
  const rt = new THREE.WebGLRenderTarget(groesse * 2, groesse, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); rt.texture.name = 'lichtkarte'; uLK.uLK.value = rt.texture; uLK.uLP.value.set(.5 / groesse, .5 / groesse);
  const inst = n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n); a.setUsage(THREE.DynamicDrawUsage); return a; }, A = inst(4), B = inst(4), C = inst(2);
  const geo = (pos, idx) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.setAttribute('lA', A); g.setAttribute('lB', B); g.setAttribute('lC', C); g.instanceCount = 0; return g; };
  const g = geo([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0, -1, -1, 1, 1, -1, 1, 1, 1, 1, -1, 1, 1], [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]), gl = geo([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], [0, 1, 2, 0, 2, 3]);
  const uO = { value: Array.from({ length: NS * NO }, () => new THREE.Vector4()) }, plus = { depthTest: false, depthWrite: false, transparent: true, toneMapped: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor };
  const m = new THREE.ShaderMaterial({ ...plus, uniforms: { ...uLK, uO, hb: { value: groesse } }, vertexShader: `attribute vec4 lA,lB; attribute vec2 lC; uniform vec4 uLO; varying vec2 w; flat varying vec4 a,b; flat varying vec3 c; void main(){ w=position.xy*lA.w; a=lA; b=lB; c=vec3(lC,position.z); vec2 u=(lA.xz+w-uLO.xy)*uLO.z+.5; gl_Position=vec4((u.x*.5+position.z*.5)*2.-1.,u.y*2.-1.,0.,1.); }`,
    fragmentShader: `varying vec2 w; flat varying vec4 a,b; flat varying vec3 c; uniform vec4 uO[${NS * NO}]; uniform float hb; void main(){ if((gl_FragCoord.x>hb)!=(c.z>.5)) discard; float q=dot(w,w)/(a.w*a.w); if(q>=1.) discard; float k=(1.-q)*(1.-q)/(1.+9.*q);
      // Schatten: Strecke vom Boden zum Licht gegen Kreise um die Figuren; je weiter hinter der Figur, desto weicher
      ${LK.schatten ? `if(c.x>-.5){ vec2 L=-w; float ll=dot(L,L)+1e-4; int s=int(c.x+.5)*${NO}; for(int i=0;i<${NO};i++){ vec4 o=uO[s+i]; if(o.z<=0.) break; vec2 z=o.xy-w; float t=clamp(dot(z,L)/ll,0.,1.), f=length(z), e=length(z-L*t), p=.05+.13*f; k*=1.-.80*(1.-smoothstep(o.z-p,o.z+p,e))*smoothstep(o.z*.75,o.z*1.5,f)*smoothstep(o.w+.35,o.w-.35,c.y*t)*smoothstep(1.,.96,t); } }` : ''}
      float g=dot(b.rgb,vec3(.4,.4,.2))*k+1e-5*k; gl_FragColor=c.z<.5?vec4(b.rgb*k,g/(a.w*a.w)):vec4(-w*g,a.y*g,g); }` });
  // Lichthof: geschlossene Lösung der Streuung eines Punktlichts entlang des Sehstrahls bis zur nächsten Oberfläche
  const uh = { ti: { value: null }, nf: { value: new THREE.Vector2() }, vf: { value: new THREE.Vector2() }, sicht: { value: new THREE.Matrix4() }, proj: { value: new THREE.Matrix4() }, gr: { value: new THREE.Vector4() } };
  const mh = new THREE.ShaderMaterial({ ...plus, uniforms: uh, vertexShader: `attribute vec4 lA,lB; uniform mat4 sicht,proj; varying vec2 v; flat varying vec4 m; flat varying vec3 f; void main(){ float r=lA.w*.42; vec4 p=sicht*vec4(lA.xyz,1.); m=vec4(p.xyz,r); f=lB.rgb*lB.a; p.xy+=position.xy*r*1.12; gl_Position=proj*p; if(lB.a<=0.) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader: `uniform highp sampler2D ti; uniform vec2 nf,vf; uniform vec4 gr; flat varying vec4 m; flat varying vec3 f; void main(){ float t=texelFetch(ti,min(ivec2(gl_FragCoord.xy*gr.z),ivec2(gr.xy*gr.z)-1),0).r, z=nf.x*nf.y/(nf.y-t*(nf.y-nf.x)); vec3 d=vec3((gl_FragCoord.xy/gr.xy*2.-1.)*vf,-1.); float l=length(d); d/=l;
      float b=-dot(d,m.xyz), v2=max(dot(m.xyz,m.xyz)-b*b,.0), w=1.-v2/(m.w*m.w); if(w<=0.) discard; float v=sqrt(v2+.05), s=z*l; gl_FragColor=vec4(f*w*w*w*max(atan((s+b)/v)-atan(b/v),0.)/v*.016,1.); }` });
  const sz = new THREE.Scene(), szh = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), netz = new THREE.Mesh(g, m), hof = new THREE.Mesh(gl, mh); netz.frustumCulled = hof.frustumCulled = false; sz.add(netz); szh.add(hof);
  const leer = new THREE.Color(0), alt = new THREE.Color(), wer = []; let n = 0, ns = 0, war = true;
  const K = {
    rt, get zahl() { return n; },
    beginn() { n = 0; ns = 0; },
    /** f = Farbe mal Stärke, hof = Stärke des Lichthofs, boden = Höhe des Bodens, figuren = [x, z, radius, höhe, ...] wenn das Licht Schatten wirft */
    lampe(x, y, z, r, f0, f1, f2, hof, boden = 0, figuren = null) {
      if (n >= MAX) return; let s = -1;
      if (figuren && ns < NS) { wer.length = 0; for (let i = 0; i < figuren.length; i += 4) { const a = figuren[i] - x, b = figuren[i + 1] - z, d = Math.hypot(a, b); if (d < r && d > figuren[i + 2] * 1.25) wer.push([d, a, b, figuren[i + 2], figuren[i + 3]]); } wer.sort((a, b) => a[0] - b[0]); s = ns++; for (let i = 0; i < NO; i++) { const q = wer[i], o = uO.value[s * NO + i]; if (q) o.set(q[1], q[2], q[3], q[4]); else o.set(0, 0, 0, 0); } }
      A.setXYZW(n, x, y, z, r); B.setXYZW(n, f0, f1, f2, hof); C.setXY(n, s, Math.max(.4, y - boden) + .9); n++;
    },
    get schattenFrei() { return ns < NS; },
    male(x, z, weit) {
      const px = weit * 2 / groesse; uLK.uLO.value.set(Math.round(x / px) * px, Math.round(z / px) * px, .5 / weit, n ? 1 : 0); g.instanceCount = gl.instanceCount = n; if (!n && !war) return; war = n > 0;
      A.needsUpdate = B.needsUpdate = C.needsUpdate = true; const t = R.getRenderTarget(), ac = R.autoClear, a = R.getClearAlpha(); R.getClearColor(alt); R.autoClear = false; R.setRenderTarget(rt); R.setClearColor(leer, 0); R.clear(true, false, false); if (n) R.render(sz, cam); R.setClearColor(alt, a); R.autoClear = ac; R.setRenderTarget(t);
    },
    /** Lichthöfe in das verkleinerte Leuchtbild; teil = so viele Bildpunkte des großen Bildes je Bildpunkt hier */
    hoefe(ziel, tiefe, cam3, nf, vf, teil) { if (!n || !LK.luft) return; uh.ti.value = tiefe; uh.nf.value.copy(nf); uh.vf.value.copy(vf); uh.sicht.value.copy(cam3.matrixWorldInverse); uh.proj.value.copy(cam3.projectionMatrix); uh.gr.value.set(ziel.g.value.x, ziel.g.value.y, teil, 0); const ac = R.autoClear; R.autoClear = false; R.setRenderTarget(ziel); R.render(szh, cam); R.autoClear = ac; },
    /** hinter dem Ladebild einmal wirklich zeichnen: beide Shader entstehen sonst erst beim ersten Zauber. Der Lichthof in ein Ziel wie das Leuchtbild (bild.js, rgb) */
    vorwaermen() { K.beginn(); K.lampe(0, 1, 0, 2, .01, .01, .01, .01); K.male(0, 0, 10); if (LK.luft) { const t = R.getRenderTarget(), ac = R.autoClear, z = new THREE.WebGLRenderTarget(4, 4, { format: THREE.RGBFormat, type: THREE.UnsignedInt101111Type, depthBuffer: false }); R.autoClear = false; R.setRenderTarget(z); R.render(szh, cam); R.autoClear = ac; R.setRenderTarget(t); z.dispose(); } K.beginn(); K.male(0, 0, 10); },
    dispose() { rt.dispose(); g.dispose(); gl.dispose(); m.dispose(); mh.dispose(); if (uLK.uLK.value === rt.texture) uLK.uLK.value = null; if (jetzt.karte === K) jetzt.karte = null; },
  };
  jetzt.karte = K; return K;
}
/** die Karte der laufenden Partie, die Nachbearbeitung holt sich hier die Lichthöfe; auge = Helligkeit des ganzen Bildes */
export const jetzt = { karte: null, auge: { value: 1 } };
