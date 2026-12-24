// Alles nach dem Zeichnen der Szene: Eckenschatten, Dunst, Leuchten, feine Linien, Farben, Hochrechnen auf die Leinwand.
// Gleiche Formeln wie bisher im Arena-Baustein, aber weiche Dinge kleiner gerechnet:
//   1/2: Tiefe, Eckenschatten   1/4: Sonnenstrahlen und Wolkenschatten   1/4 bis 1/16: Leuchten   volle innere Auflösung: ein einziger Durchgang
import * as THREE from 'three';
import { createHochrechnen } from './hochrechnen.js';
import { sanftMerken, sanftAus, BODEN, SANFTWAHL } from './sanft.js';
import { uDampf, uDampfK } from '../arena/schnell.js';
import { HDR, TEIL } from '../hdr.js';
import { LK, STAERKE } from '../lichtkraft/schalter.js';
import { jetzt } from '../lichtkraft/karte.js';
import { createRueckblick } from '../lichtkraft/nass.js';
import { SPAR } from '../lichtsparen.js';

const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', w = value => ({ value });
const pass = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending });
const IGN = 'float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));';
// vf = halbe Bildgröße in 1 m Abstand; Punkt vor der Kamera aus Bildort und Abstand
// Die Bildpuffer liegen in der größten erlaubten Auflösung bereit, benutzt wird nur die Ecke links unten: ein Stufenwechsel legt nichts neu an.
// g = benutzte Bildpunkte, l = (benutzter Anteil, letzter gültiger Ort) für weiches Lesen
const nutze = (t, b, h) => { t.viewport.set(0, 0, b, h); t.g.value.set(b, h); t.l.value.set(b / t.width, h / t.height, (b - .5) / t.width, (h - .5) / t.height); };
const LIES = 'vec3 lies(sampler2D t,vec4 l,vec2 u){ return texture2D(t,clamp(u*l.xy,vec2(0.),l.zw)).rgb; }';
const ORT = 'uniform vec2 vf; vec3 punkt(vec2 u,float z){ return vec3((u*2.-1.)*vf,-1.)*z; }';

/** sun, U = Licht und Regler des Arena-Bausteins, NOISE/TON = seine Formeln, lite = Stufe niedrig */
export function createBild(R, { sun, U, NOISE, TON, lite = false }) {
  const N = lite ? 8 : 12, S = lite ? 8 : 14;
  const mass = t => { t.g = w(new THREE.Vector2(4, 4)); t.l = w(new THREE.Vector4(1, 1, 1, 1)); return t; }, ziel = (o = {}) => mass(new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, ...o })), hart = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, rgb = { format: THREE.RGBFormat, type: THREE.UnsignedInt101111Type };
  // 11 Bit je Farbe statt 16: halbe Datenmenge bei der Kantenglättung
  const main = mass(new THREE.WebGLRenderTarget(4, 4, { ...rgb, samples: lite ? 2 : 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) }));
  const tief = ziel({ ...hart, format: THREE.RedFormat, type: THREE.FloatType }), ecke = [0, 1].map(() => ziel({ ...hart, format: THREE.RGFormat })), dunst = [0, 1].map(() => ziel(hart)), raum = ziel(hart), sicht = [0, 1].map(() => ziel({ format: THREE.RedFormat, type: THREE.UnsignedByteType }));
  const bl = (LK.glanz ? [4, 8, 16, 32, 64] : [4, 8, 16]).map(d => ({ d, a: ziel(rgb), b: ziel(rgb) })), hoch = createHochrechnen(R), rueck = LK.nass && !lite ? createRueckblick(ziel, pass) : null;
  const nf = w(new THREE.Vector2()), vf = w(new THREE.Vector2()), iv = w(new THREE.Matrix4()), p2 = () => w(new THREE.Vector2());

  const mTief = pass('uniform highp sampler2D t; uniform ivec2 g; uniform vec2 nf; void main(){ gl_FragColor=vec4(nf.x*nf.y/(nf.y-texelFetch(t,min(ivec2(gl_FragCoord.xy)*2,g-1),0).r*(nf.y-nf.x)),0.,0.,1.); }', { t: w(main.depthTexture), g: main.g, nf });
  // spar: unter -7 m zählen Eckenschatten im Bild nicht mehr, dort gar nicht rechnen
  const wyE = w(new THREE.Vector4());
  const ecken = spar => pass(`uniform highp sampler2D t; uniform float ph; uniform vec4 wy; uniform ivec2 g; ${ORT} float hol(ivec2 q){ return texelFetch(t,clamp(q,ivec2(0),g-1),0).r; }
    void main(){ vec2 p=1./vec2(g); ivec2 i=ivec2(gl_FragCoord.xy); float z=hol(i); if(z>200.${spar ? '||dot(wy,vec4(punkt(v,z),1.))<-7.6' : ''}){ gl_FragColor=vec4(1.,z,0.,1.); return; }
      vec3 P=punkt(v,z), l=P-punkt(v-vec2(p.x,0.),hol(i-ivec2(1,0))), r=punkt(v+vec2(p.x,0.),hol(i+ivec2(1,0)))-P, d=P-punkt(v-vec2(0.,p.y),hol(i-ivec2(0,1))), u=punkt(v+vec2(0.,p.y),hol(i+ivec2(0,1)))-P; vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(d.z)<abs(u.z)?d:u));
      ${IGN} float ao=0.; vec2 sk=vec2(p.x/p.y,1.)*ph/z;
      for(int j=0;j<${N};j++){ float k=(float(j)+ign)/${N}., a=(float(j)+ign)*2.39996; vec2 q=v+vec2(cos(a),sin(a))*(1.15*k*k+.05)*sk; vec3 w=punkt(q,hol(ivec2(floor(q/p))))-P; float L=length(w)+1e-4; ao+=max(dot(w,n)/L-.12,0.)*smoothstep(1.5,.2,L); }
      gl_FragColor=vec4(clamp(1.-ao*${(3 / N).toFixed(4)},0.,1.),z,0.,1.); }`, { t: w(tief.texture), g: tief.g, ph: w(1), wy: wyE, vf }), mEcke = ecken(false), mEckeS = ecken(true);
  // Sonnenstrahlen im Dunst (r), Abstand (g), Wolkenschatten (b)
  // spar: über 1 m Höhe wiegt der Dunst fast nichts (0,02). Endet der Blick auf dem Boden der Arena, genügen dafür weniger Schritte; in die Schlucht hinab bleibt alles wie es war
  const strahlen = spar => pass(`uniform highp sampler2D t; uniform highp sampler2DShadow sch; uniform mat4 sm,iv; uniform ivec2 g; uniform float uT; ${ORT} ${NOISE}
    void main(){ float z=texelFetch(t,min(ivec2(gl_FragCoord.xy)*2,g-1),0).r; vec3 W=(iv*vec4(punkt(v,z),1.)).xyz, E=iv[3].xyz, D=W-E; ${IGN}
      float h=clamp((9.-E.y)/D.y,0.,1.); int n=${spar ? `W.y>-.4?${S / 2}:${S}` : S}; vec3 A=E+D*h, T=(W-A)/float(n); float s=0.;
      for(int i=0;i<${S};i++){ if(i>=n) break; vec3 q=A+T*(float(i)+ign); vec4 c=sm*vec4(q,1.); vec3 k=c.xyz/c.w; float lit=any(lessThan(k.xy,vec2(0.)))||any(greaterThan(k.xy,vec2(1.)))?1.:texture(sch,vec3(k.xy,k.z-.0006)); float n=q.y<1.?vn(q*.35+vec3(uT*.12,0.,uT*.07)):.5; s+=lit*(.02+.98*smoothstep(1.,-9.,q.y))*(.15+1.7*n)*smoothstep(62.,46.,length(q.xz)); }
      vec2 o=W.xz+vec2(W.y*1.06,W.y*.68); gl_FragColor=vec4(s/float(n)*min(length(W-A),22.)*.055,z,smoothstep(.40,.62,fb(vec3(o*.040+vec2(uT*.022,uT*.012),2.))),1.); }`, { t: w(tief.texture), g: tief.g, sch: w(null), sm: w(sun.shadow.matrix), uT: U.t, iv, vf }), mDunst = strahlen(false), mDunstS = strahlen(true);
  const wisch = 'vec4 m=texelFetch(t,i,0); vec2 s=vec2(m.r,1.)*.25; for(int k=1;k<5;k++) for(int j=-1;j<2;j+=2){ vec2 q=texelFetch(t,clamp(i+r*k*j,ivec2(0),g-1),0).rg; float w=.22*exp(-float(k*k)/10.)*exp(-abs(q.g-m.g)*6.); s+=vec2(q.r,1.)*w; }';
  const mWisch = pass(`uniform highp sampler2D t; uniform ivec2 r,g; void main(){ ivec2 i=ivec2(gl_FragCoord.xy); ${wisch} gl_FragColor=vec4(s.r/s.g,m.gb,1.); }`, { t: w(null), g: w(null), r: w(new THREE.Vector2()) });
  // zweite Wischrichtung der Eckenschatten holt den Dunst gleich mit: r Ecken, g Strahlen, b Abstand, a Wolken
  const HOL = (n, t, aus, tz) => `${aus} ${n}(vec2 u,float z){ ivec2 g=g${t}; vec2 q=u*vec2(g)-.5, f=fract(q); ivec2 i=ivec2(floor(q)); vec4 s=vec4(0.); for(int j=0;j<4;j++){ ivec2 o=ivec2(j&1,j>>1); vec4 k=texelFetch(${t},clamp(i+o,ivec2(0),g-1),0); float w=(o.x==0?1.-f.x:f.x)*(o.y==0?1.-f.y:f.y)*(.02+exp(-abs(k.${tz}-z)*5.)); s+=vec4(${tz === 'b' ? 'k.rga' : 'k.rbb'},1.)*w; } return s.xyz/s.w; }`;
  const mRaum = pass(`uniform highp sampler2D t,du; uniform ivec2 g,gdu; ${HOL('hol', 'du', 'vec3', 'g')} void main(){ ivec2 i=ivec2(gl_FragCoord.xy), r=ivec2(0,1); ${wisch} vec3 d=hol(v,m.g); gl_FragColor=vec4(s.r/s.g,d.x,m.g,d.y); }`, { t: w(ecke[1].texture), g: ecke[1].g, du: w(dunst[0].texture), gdu: dunst[0].g });
  // Verdeckter Boden für weiche Ringe (sanft.js): liegt die Tiefe deutlich vor dem Boden, steht dort etwas; danach in zwei Schritten verwischt
  const mSicht = pass(`uniform highp sampler2D t; uniform mat4 iv; uniform ivec2 g; ${ORT} ${BODEN}
    void main(){ vec3 E=iv[3].xyz, D=(iv*vec4(punkt(v,1.),0.)).xyz; float b=-E.y/D.y; b=(boden((E+D*b).xz)-E.y)/D.y; b=(boden((E+D*b).xz)-E.y)/D.y; ivec2 i=ivec2(gl_FragCoord.xy)*4; float s=0.;
      for(int j=0;j<4;j++){ float d=b-texelFetch(t,min(i+ivec2(j&1,j>>1)*2,g-1),0).r; s+=smoothstep(.12,.4,d)*smoothstep(6.,3.5,d); } gl_FragColor=vec4(D.y<-.05?s*.25:0.); }`, { t: w(tief.texture), g: tief.g, iv, vf });
  const mSichtW = pass(`${LIES} uniform sampler2D t; uniform vec4 l; uniform vec2 p; void main(){ float s=0.,k=0.; for(int j=-4;j<5;j++){ float f=float(j)*.25, w=exp(-2.6*f*f); s+=lies(t,l,v+p*f).r*w; k+=w; } gl_FragColor=vec4(s/k); }`, { t: w(null), l: w(null), p: p2() });
  // Leuchten
  // Lichtkraft: Feuer, Zauber, Gold sind satt und leuchten ab .55; Weiß in der Sonne ist genauso hell, soll es aber nicht: Blasses erst ab 1.15, so hell werden Stoffe nicht (DECKEL in umwelt/stoffe.js).
  // Heller Teil mit weichem Knie, einzelne flackernde Punkte zählen weniger; die Stufen werden von grob nach fein aufaddiert, das große Bild liest nur noch eine
  const mHell = LK.glanz ? pass(LIES + 'uniform sampler2D t; uniform vec4 l; uniform vec2 p; uniform float uSt; void main(){ vec3 c=vec3(0.); float s=0.; for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){ vec3 k=min(lies(t,l,v+vec2(x,y)*p),vec3(12.)); float w=1./(1.+.30*max(k.r,max(k.g,k.b))); c+=k*w; s+=w; } c/=s; float m=max(c.r,max(c.g,c.b)), a=mix(1.15,.55,smoothstep(.58,.78,1.-min(c.r,min(c.g,c.b))/max(m,1e-3))), q=clamp(m-a,0.,.8); gl_FragColor=vec4(c*max(q*q/1.6,m-a-.4)/max(m,1e-3)*uSt,1.); }', { t: w(main.texture), l: main.l, p: p2(), uSt: STAERKE }) : pass(LIES + 'uniform sampler2D t; uniform vec4 l; uniform vec2 p; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)c+=min(lies(t,l,v+vec2(x,y)*p),vec3(6.)); c/=9.; gl_FragColor=vec4(max(c-.62,0.)*1.5,1.); }', { t: w(main.texture), l: main.l, p: p2() });
  // Licht oberhalb von Weiß für die HDR-Leinwand: dieselbe Auswahl wie beim Leuchten (Sattes früh, Blasses spät), in der Farbe des Lichts, höchstens doppelt so hoch kodiert wie Weiß. Entsteht erst, wenn HDR an ist
  let mHdr = null; const hdrStoff = () => mHdr ||= pass(LIES + 'uniform sampler2D t,a; uniform vec4 l,la; uniform vec2 p; uniform float uBe,uAuge,uHk; float ko(){ return (fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.; } void main(){ vec3 c=vec3(0.); for(int x=0;x<2;x++)for(int y=0;y<2;y++)c+=min(lies(t,l,v+(vec2(x,y)-.5)*p),vec3(12.)); c=c*.25*uBe*uAuge+lies(a,la,v); float m=max(c.r,max(c.g,c.b)), s=smoothstep(.45,.75,1.-min(c.r,min(c.g,c.b))/max(m,1e-3)), e=pow(1.+1.1*uHk*max(m-mix(1.7,1.,s),0.),.4545)-1.; e=e<.01?0.:min(e,.98); gl_FragColor=vec4(c/max(m,1e-3)*e+(e>0.?ko():0.),1.); }', { t: w(main.texture), l: main.l, a: w(bl[0].a.texture), la: bl[0].a.l, p: p2(), uBe: U.belichtung || w(1), uAuge: jetzt.auge, uHk: HDR.kraft });
  const mAuf = LK.glanz ? pass(LIES + 'uniform sampler2D t; uniform vec4 l; uniform vec2 p; uniform float k; void main(){ gl_FragColor=vec4((lies(t,l,v+p)+lies(t,l,v-p)+lies(t,l,v+vec2(p.x,-p.y))+lies(t,l,v+vec2(-p.x,p.y)))*.25*k,1.); }', { t: w(null), l: w(null), p: p2(), k: w(1) }) : null; if (mAuf) { mAuf.transparent = true; mAuf.blending = THREE.CustomBlending; mAuf.blendSrc = mAuf.blendDst = THREE.OneFactor; }
  const G = i => .2 * Math.exp(-i * i / 9), paar = i => { const a = G(i), b = G(i + 1); return [(i + b / (a + b)).toFixed(5), (a + b).toFixed(6)]; }, [g1, w1] = paar(1), [g2, w2] = paar(3), w5 = G(5).toFixed(6), gs = (.2 + 2 * [1, 2, 3, 4, 5].reduce((s, i) => s + G(i), 0)).toFixed(6);
  const zwei = o => `(lies(t,l,v+p*${o})+lies(t,l,v-p*${o}))`;
  const mWeich = pass(`${LIES} uniform sampler2D t; uniform vec4 l; uniform vec2 p; void main(){ gl_FragColor=vec4((lies(t,l,v)*.2+${zwei(g1)}*${w1}+${zwei(g2)}*${w2}+${zwei('5.')}*${w5})/${gs},1.); }`, { t: w(null), l: w(null), p: p2() });   // Quelle gleich groß
  const mKlein = pass(`${LIES} uniform sampler2D t; uniform vec4 l; uniform vec2 p; void main(){ gl_FragColor=vec4((lies(t,l,v)*.2+${[1, 2, 3, 4, 5].map(i => zwei(i + '.') + '*' + G(i).toFixed(6)).join('+')})/${gs},1.); }`, { t: w(null), l: w(null), p: p2() });   // Quelle doppelt so groß: verkleinert im selben Schritt
  // Der einzige Durchgang in voller innerer Auflösung
  const KREIS = i => { const a = i * .3927 + .2, r = i & 1 ? 2.3 : 1.1; return `ivec2(floor(gl_FragCoord.xy+vec2(${(Math.cos(a) * r).toFixed(5)},${(Math.sin(a) * r).toFixed(5)})))`; }, GEGEN = i => KREIS(i).replace('xy+vec2(', 'xy-vec2(');
  const linie = l => l.map(i => `d=(roh(${KREIS(i)})+roh(${GEGEN(i)})-2.*m)*zz; a+=max(-d,0.); b+=max(d,0.);`).join(' ');
  const mOut = pass(`uniform sampler2D t,a,b,c; uniform highp sampler2D ti,ra; uniform ivec2 g,gra; uniform vec4 la,lb,lc; ${LIES} uniform float uKo,uTo,fx; uniform vec2 nf; uniform vec4 an,wx,wy,wz; uniform float uDk; uniform vec4 uDa; uniform float uBe,uHi; uniform vec4 uNa,uMo; uniform sampler2D tSi; uniform float uAuge; ${ORT} ${TON} ${HOL('hol', 'ra', 'vec3', 'b')}
    float roh(ivec2 q){ return texelFetch(ti,clamp(q,ivec2(0),g-1),0).r; }
    // Flächen ohne Kante sind nach dem äußeren Ring fertig
    vec2 kontur(float m,float z){ float zz=z*z*.5,a=0.,b=0.,d; ${linie([1, 3, 5, 7])} if(a+b>.012){ ${linie([0, 2, 4, 6])} } a*=.125; b*=.125; return vec2(smoothstep(.02,.50,a),smoothstep(.01,.12,b)*(1.-smoothstep(.15,.6,b))); }
    vec3 s(vec3 x){ return mix(x*12.92,1.055*pow(max(x,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,x)); }
    void main(){ ivec2 i=ivec2(gl_FragCoord.xy); vec3 k=texelFetch(t,i,0).rgb; float m=texelFetch(ti,i,0).r, z=nf.x*nf.y/(nf.y-m*(nf.y-nf.x)), y=dot(wy,vec4(punkt(v,z),1.));
      if(fx>.5){ vec3 r=hol(v,z); float hell=smoothstep(.75,1.6,max(k.r,max(k.g,k.b))), ao=mix(1.,r.x,smoothstep(-7.,-2.,y)*(1.-hell)*an.x); k*=mix(vec3(ao),vec3(1.),vec3(.10,.03,.0)*(1.-ao)); k*=mix(vec3(1.),vec3(.60,.70,.86),r.z*(1.-hell)*.60*an.z); k+=vec3(1.,.76,.47)*r.y*(1.-.6*r.z)*.40*an.y; }
      float st=uKo*smoothstep(75.,30.,z)*smoothstep(-6.,-1.5,y)*(1.-smoothstep(.9,1.8,max(k.r,k.g))); if(uDk>0.){ vec4 P=vec4(punkt(v,z),1.); st*=1.-uDk*smoothstep(uDa.z,uDa.z*.6,length(vec2(dot(wx,P),dot(wz,P))-uDa.xy)); } if(st>.002){ vec2 e=kontur(m,z)*st; k*=1.-.52*e.x; k*=1.+.26*e.y*(1.-e.x); }
      // Himmelslicht über der Arena: links kühl, rechts warm, kräftige Farben bleiben, in den Höfen schwächer
      if(uHi>0.){ vec4 P=vec4(punkt(v,z),1.); vec2 q=vec2(dot(wx,P),dot(wz,P)); float st=uHi*mix(1.,.35,smoothstep(18.,46.,max(abs(q.x),abs(q.y)))), mx=max(k.r,max(k.g,k.b)), sa=(mx-min(k.r,min(k.g,k.b)))/(mx+.01); k*=mix(vec3(1.),mix(vec3(.83,.98,1.19),vec3(1.25,1.01,.72),smoothstep(-17.,17.,q.x*.9-q.y*.42)),st*(1.-.75*smoothstep(.45,.85,sa))); }
      if(uBe!=1.){ k*=uBe; k=mix(k,.6+.5*(1.-exp(-(max(k,.6)-.6)/.5)),step(.6,k)); }
      // Nacht der Hirschkarte: dunkel, wo das eigene Team nichts sieht, hell in den zwei Mondkreisen. uNa: Stärke, Radius, Mond an, Meter je Sichtkarte
      float nl=1.; if(uNa.x>0.){ vec4 P=vec4(punkt(v,z),1.); vec2 q=vec2(dot(wx,P),dot(wz,P)); q.y+=clamp(y,0.,9.)*.56; float si=texture2D(tSi,q/uNa.w+.5).r, L=uNa.z*smoothstep(uNa.y+2.4,uNa.y-2.6,min(distance(q,uMo.xy),distance(q,uMo.zw))), h=smoothstep(.95,1.9,max(k.r,max(k.g,k.b))), g=dot(k,vec3(.3,.59,.11));
        float fe=smoothstep(120.,185.,z); vec3 du=mix(vec3(g),k,.62*(1.-fe))*mix(vec3(1.),vec3(.60,.80,1.08),fe)*mix(vec3(.17,.215,.32),vec3(.42,.52,.72),si), mo=mix(vec3(g),k,.8)*vec3(.96,1.08,1.30); vec3 n=mix(du,mo,L); vec2 e=kontur(m,z); n+=vec3(.16,.21,.30)*e.y*smoothstep(75.,30.,z)*(.35+.65*si); k=mix(k,mix(n,k,h*.8),uNa.x); nl=mix(1.,mix(.35,1.,max(L,h)),uNa.x); }
      ${LK.glanz ? `// Leuchten im linearen Licht, danach eine Schulter: unter .80 bleibt alles gleich, darüber laufen helle Farben weich zu, statt abzureißen
      k=k*uAuge+lies(a,la,v)*nl; { float p=max(k.r,max(k.g,k.b)); if(p>.80){ float n=1.-.04/(p-.60); vec3 e=mix(k,1.-.04/(max(k,.80)-.60),step(.80,k)); k=mix(k*n/p,e,.7); k=mix(k,vec3(n),1.-1./(.035*(p-n)+1.)); } } k=s(k);` : `k=s(k); vec3 gl=lies(a,la,v)*.35+lies(b,lb,v)*.35+lies(c,lc,v)*.45; k+=gl*nl*.55*(1.-min(k,1.)*.5);`} float r=length((v-.5)*vec2(1.7,1.6));
      if(uTo>.5) k=farbton(k,r); else { k*=1.04; k*=1.-.26*(1.-min(k,1.)); k*=1.+vec3(-.030,0.,.035)*(1.-min(dot(k,vec3(.333))*2.2,1.)); k*=vec3(1.035,1.,.955); float l=dot(k,vec3(.333)); k=l+(k-l)*1.04; k*=1.-.30*smoothstep(.55,1.15,r); } gl_FragColor=vec4(k,1.); }`,
    { uAuge: jetzt.auge, g: main.g, gra: raum.g, la: bl[0].a.l, lb: bl[1].a.l, lc: bl[2].a.l, t: w(main.texture), ti: w(main.depthTexture), ra: w(raum.texture), a: w(bl[0].a.texture), b: w(bl[1].a.texture), c: w(bl[2].a.texture), uKo: U.kontur, uTo: U.ton, fx: U.fx, an: U.an, nf, vf, wx: w(new THREE.Vector4()), wy: w(new THREE.Vector4()), wz: w(new THREE.Vector4()), uBe: U.belichtung || w(1), uDa: uDampf, uDk: uDampfK, uHi: U.himmel || w(0), uNa: w(new THREE.Vector4()), uMo: w(new THREE.Vector4()), tSi: w(null) });

  const sicht4 = new THREE.Vector4();
  const AUF = [1.0, .95, .85, .75]; // Anteil der jeweils gröberen Stufe
  const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad);
  const draw = (m, t) => { quad.material = m; R.setRenderTarget(t); R.render(qs, qc); };
  const ziele = [main, tief, raum, ...sicht, ...ecke, ...dunst, ...bl.flatMap(q => [q.a, q.b]), ...(rueck ? [rueck.ziel] : [])];
  return {
    main, hoch, /** alle Durchgänge nach der Szene: [Stoff, geht auf die Leinwand] */ get durchgaenge() { return [...this.stoffe.map(m => [m, false]), [mOut, true], [hoch.stoff, true]]; }, stoffe: [mTief, mEcke, mEckeS, mDunst, mDunstS, mWisch, mRaum, mSicht, mSichtW, mHell, mWeich, mKlein, mOut, ...(mAuf ? [mAuf] : []), ...(rueck ? [rueck.stoff] : [])],
    /** b, h = innere Auflösung, B, H = Leinwand, mb, mh = größte innere Auflösung: nur wenn sie sich ändert, entstehen neue Bildpuffer */
    groesse(b, h, B = b, H = h, mb = b, mh = h) {
      const z = (t, d) => { t.setSize(Math.max(1, Math.ceil(mb / d)), Math.max(1, Math.ceil(mh / d))); nutze(t, Math.max(1, Math.ceil(b / d)), Math.max(1, Math.ceil(h / d))); };
      z(main, 1); z(tief, 2); z(raum, 2); ecke.forEach(t => z(t, 2)); sicht.forEach(t => z(t, 8)); dunst.forEach(t => z(t, 4)); bl.forEach(q => { z(q.a, q.d); z(q.b, q.d); }); if (rueck) z(rueck.ziel, 4); hoch.groesse(b, h, B, H, mb, mh);
    },
    /** nach dem Zeichnen der Szene in main; aus = Ziel, null = Leinwand */
    zeichne(cam, aus = null) {
      const t = Math.tan(cam.fov * Math.PI / 360), e = cam.matrixWorld.elements; nf.value.set(cam.near, cam.far); vf.value.set(t * cam.aspect, t); iv.value.copy(cam.matrixWorld);
      mHell.uniforms.p.value.set(1.3 / main.g.value.x, 1.3 / main.g.value.y); draw(mHell, bl[0].a); let src = bl[0].a;
      for (const q of bl) { const m = src === q.a ? mWeich : mKlein; m.uniforms.t.value = src.texture; m.uniforms.l.value = src.l.value; m.uniforms.p.value.set(1 / q.a.g.value.x, 0); draw(m, q.b); mWeich.uniforms.t.value = q.b.texture; mWeich.uniforms.l.value = q.b.l.value; mWeich.uniforms.p.value.set(0, 1 / q.a.g.value.y); draw(mWeich, q.a); src = q.a; }
      if (mAuf) { const ac = R.autoClear; R.autoClear = false; for (let i = bl.length - 1; i--;) { const q = bl[i + 1].a, u = mAuf.uniforms; u.t.value = q.texture; u.l.value = q.l.value; u.p.value.set(.5 / q.g.value.x, .5 / q.g.value.y); u.k.value = AUF[i]; draw(mAuf, bl[i].a); } R.autoClear = ac; }
      jetzt.karte?.hoefe(bl[0].a, main.depthTexture, cam, nf.value, vf.value, 4); rueck?.male(draw, main, cam, nf.value);
      if (U.fx.value) {
        draw(mTief, tief); const mE = SPAR.ecken ? mEckeS : mEcke, mD = SPAR.dunst ? mDunstS : mDunst; mE.uniforms.ph.value = .5 / t; wyE.value.set(e[1], e[5], e[9], e[13]); draw(mE, ecke[0]); const x = mWisch.uniforms; x.g.value = ecke[0].g.value; x.t.value = ecke[0].texture; x.r.value.set(1, 0); draw(mWisch, ecke[1]);
        mD.uniforms.sch.value = sun.shadow.map.depthTexture; draw(mD, dunst[0]); x.g.value = dunst[0].g.value; x.t.value = dunst[0].texture; draw(mWisch, dunst[1]); x.t.value = dunst[1].texture; x.r.value.set(0, 1); draw(mWisch, dunst[0]); draw(mRaum, raum);
        if (SANFTWAHL.an) { const u = mSichtW.uniforms, k = Math.min(.12, 1.05 * .5 / t * Math.max(.05, e[9]) / Math.max(4, e[13])); draw(mSicht, sicht[0]); u.t.value = sicht[0].texture; u.l.value = sicht[0].l.value; u.p.value.set(k / cam.aspect, 0); draw(mSichtW, sicht[1]); u.t.value = sicht[1].texture; u.p.value.set(0, k); draw(mSichtW, sicht[0]); sanftMerken(sicht[0], cam); } else sanftAus();      // k: 1 m am Boden in der Bildmitte
      } else sanftAus();
      mOut.uniforms.wx.value.set(e[0], e[4], e[8], e[12]); mOut.uniforms.wy.value.set(e[1], e[5], e[9], e[13]); mOut.uniforms.wz.value.set(e[2], e[6], e[10], e[14]);
      if (HDR.nimm && !aus) { const c = R.domElement, b = Math.ceil(c.width / TEIL), h = Math.ceil(c.height / TEIL), m = hdrStoff(); m.uniforms.p.value.set(.5 / b, .5 / h); R.getViewport(sicht4); R.setRenderTarget(null); R.setViewport(0, 0, b, h); draw(m, null); HDR.nimm(b, h); R.setViewport(sicht4); }
      draw(mOut, hoch.ziel || aus); hoch.zeige(aus);
    },
    dispose() { sanftAus(); main.depthTexture.dispose(); for (const t of ziele) t.dispose(); for (const m of [mTief, mEcke, mEckeS, mDunst, mDunstS, mWisch, mRaum, mSicht, mSichtW, mHell, mWeich, mKlein, mOut]) m.dispose(); mAuf?.dispose(); mHdr?.dispose(); rueck?.stoff.dispose(); quad.geometry.dispose(); hoch.dispose(); },
  };
}
