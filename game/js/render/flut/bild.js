// Das Aussehen des Wassers: Oberfläche und Gischt über der Rechnung aus fluss.js
import * as THREE from 'three';
import { FELD, LAUF, FLACH } from './fluss.js';

/** Kachelbilder: w = Wellen (Neigung x, Neigung z, Höhe), l = Schaum (Netz, Bläschen, Klumpen), t = Tropfenwolke */
/** Kachelbilder rechnen, teilbar an den yield-Stellen (luft.js) */
export function* kachelteile() {
  const n = 512; let z = 12345; const rnd = () => (z = (z * 16807) % 2147483647) / 2147483647;
  const tex = (d, w = n) => { const t = new THREE.DataTexture(d, w, w, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t; };
  // Wellen: viele Richtungen, spitze Kämme durch waagrechtes Schieben
  const m = 256, W = []; for (let i = 0; i < 54; i++) { const k = 2 + 34 * Math.pow(rnd(), 1.7), a = rnd() * 6.283, x = Math.round(k * Math.cos(a)), y = Math.round(k * Math.sin(a)), l = Math.hypot(x, y); if (l < 1) continue; W.push([x, y, l, 1 / Math.pow(l, 1.15), rnd() * 6.283]); }
  const h = new Float32Array(m * m); for (const [x, y, l, a, p] of W) { yield; for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const f = (x * i + y * j) / m * 6.28319 + p, s = Math.sin(f); h[j * m + i] += a * (1 - Math.abs(s) * 1.3 + .35 * s); } }
  let lo = 1e9, hi = -1e9; for (const v of h) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < h.length; i++) h[i] = (h[i] - lo) / (hi - lo);
  const wd = new Uint8Array(m * m * 4), at = (i, j) => h[((j + m) % m) * m + (i + m) % m];
  yield; for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const k = (j * m + i) * 4, c = v => Math.max(0, Math.min(255, 127.5 + v * 1100)); wd[k] = c(at(i + 1, j) - at(i - 1, j)); wd[k + 1] = c(at(i, j + 1) - at(i, j - 1)); wd[k + 2] = at(i, j) * 255; wd[k + 3] = 255; }
  // Rauschen und Zellen, kachelbar
  const gitter = (g, s) => { let y = s; const r = () => (y = (y * 48271) % 2147483647) / 2147483647; return Float32Array.from({ length: g * g * 2 }, r); };
  const rausch = (g, s) => { const G = gitter(g, s); return (x, y) => { x = (x % 1 + 1) % 1 * g; y = (y % 1 + 1) % 1 * g; const i = x | 0, j = y | 0, a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), q = (p, r) => G[((r % g) * g + p % g) * 2]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; }; };
  const zelle = (g, s) => { const G = gitter(g, s); return (x, y) => { x = (x % 1 + 1) % 1 * g; y = (y % 1 + 1) % 1 * g; const i = x | 0, j = y | 0; let a = 9, b = 9; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const k = (((j + v + g) % g) * g + (i + u + g) % g) * 2, d = Math.hypot(i + u + G[k] - x, j + v + G[k + 1] - y); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return b - a; }; };
  const N1 = rausch(5, 11), N2 = rausch(11, 23), N3 = rausch(23, 37), N4 = rausch(47, 41), N5 = rausch(97, 43), fb = (x, y) => .42 * N1(x, y) + .27 * N2(x, y) + .16 * N3(x, y) + .1 * N4(x, y) + .05 * N5(x, y);
  const NZ = new Float32Array(n * n), KL = new Float32Array(n * n);
  const Z1 = zelle(9, 51), Z2 = zelle(21, 61), Z3 = zelle(48, 71), ld = new Uint8Array(n * n * 4), sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  for (let j = 0; j < n; j++) { if (j % 4 === 0) yield; for (let i = 0; i < n; i++) {
    const x = i / n, y = j / n, wx = .20 * (N2(x, y) - .5) + .075 * (N3(x, y) - .5) + .02 * (N4(x, y) - .5), wy = .20 * (N2(x + .37, y + .61) - .5) + .075 * (N3(x + .21, y + .83) - .5) + .02 * (N4(x + .4, y + .7) - .5), f = fb(x + wx, y + wy);
    const a = 1 - sm(0, .34, Z1(x + wx, y + wy)), b = 1 - sm(0, .42, Z2(x + wx * .7, y + wy * .7)), c = 1 - sm(0, .5, Z3(x, y));
    // Fäden reißen ab und werden ungleich dick, dazwischen liegen geschlossene Fetzen: kein gleichmäßiges Netz
    const riss = sm(.40, .66, .6 * N2(x + .53, y + .19) + .4 * N3(x + .11, y + .47)), riss2 = sm(.38, .70, .5 * N3(x + .71, y + .33) + .5 * N1(x + .2, y + .9)), fetzen = sm(.50, .70, f) * (.55 + .45 * sm(.3, .6, N4(x + wx, y + wy)));
    const netz = Math.min(1, Math.max(a * a * .9 * riss, b * .62 * riss2 * (.35 + 1.1 * f)) * (.55 + .8 * f) + .14 * c * f + .62 * fetzen), k = (j * n + i) * 4;
    NZ[j * n + i] = netz; ld[k + 2] = (KL[j * n + i] = sm(.24, .76, f)) * 255;
  } }
  // r Netz, b Klumpen, g und a Neigung der Schaumdecke (Klumpen und Netz zusammen)
  yield; { const q = (i, j) => { const k = ((j + n) % n) * n + (i + n) % n; return KL[k] * 1.6 + NZ[k] * .55; }, c = v => Math.max(0, Math.min(255, 127.5 + v * 500)); for (let j = 0; j < n; j++) { if (j % 64 === 0) yield; for (let i = 0; i < n; i++) { const k = j * n + i; ld[k * 4] = NZ[k] * 255; ld[k * 4 + 1] = c(q(i + 1, j) - q(i - 1, j)); ld[k * 4 + 3] = c(q(i, j + 1) - q(i, j - 1)); } } }
  // Tropfenwolke: viele kleine Tropfen, dichter in der Mitte
  yield; const tn = 128, td = new Uint8Array(tn * tn * 4), A = new Float32Array(tn * tn); for (let q = 0; q < 1100; q++) { const r = Math.pow(rnd(), .8) * .46, w = rnd() * 6.283, cx = (.5 + r * Math.cos(w)) * tn, cy = (.5 + r * Math.sin(w)) * tn, g = .45 + 1.9 * Math.pow(rnd(), 4), st = .35 + .65 * rnd(); for (let y = Math.max(0, cy - g * 2 | 0); y < Math.min(tn, cy + g * 2 + 1); y++) for (let x = Math.max(0, cx - g * 2 | 0); x < Math.min(tn, cx + g * 2 + 1); x++) { const d = Math.hypot(x - cx, y - cy) / g; A[y * tn + x] = Math.max(A[y * tn + x], st * Math.max(0, 1 - d * d * .8)); } }
  const N6 = rausch(9, 77); for (let j = 0; j < tn; j++) for (let i = 0; i < tn; i++) { const r = Math.hypot(i / tn - .5, j / tn - .5) * 2, k = (j * tn + i) * 4, d = Math.max(0, 1 - r); td[k] = td[k + 1] = td[k + 2] = 255; td[k + 3] = 255 * Math.min(1, A[j * tn + i] * Math.min(1, d * 3) + .15 * d * d * N6(i / tn, j / tn)); }
  const t = tex(td, tn); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return { w: tex(wd, m), l: tex(ld), t };
}

/** Farben des Wassers, linear: Tiefe, aufgewirbelt, Schaum; Glanz = Stärke des Spiegelbilds */
const FARBE = `const vec3 TIEF=vec3(.015,.036,.038),LUFT=vec3(.112,.140,.122),SCHAUM=vec3(.71,.745,.755);const float GLANZ=1.7;const vec3 DURCH=vec3(.030,.128,.104);`;
const LICHT = FARBE + /* glsl */`
uniform vec3 sonne,sonnenfarbe,oben,horizont;
vec3 himmel(vec3 r){float h=clamp(r.y,0.,1.);vec3 c=mix(horizont,oben,pow(h,.55));float d=max(dot(r,sonne),0.);return c+sonnenfarbe*(.10*pow(d,6.)+.35*pow(d,60.));}`;
const LESEN = /* glsl */`
uniform sampler2D zeig,neige,schaum,zug,kw,kl;uniform sampler2D boden,nahe;uniform float gewicht,offen;const float L=${FELD.L.toFixed(1)};
// zwei wandernde Bilder überblendet: Ort p in Metern, Kachelgröße k in Metern
const mat2 DA=mat2(.83,-.56,.56,.83),DB=mat2(.62,.78,-.78,.62);   // Wellenbilder gegeneinander verdreht, sonst liegt ein Gitter im Wasser
vec4 zieh(sampler2D t,vec2 p,vec4 z,float k){vec2 m=k*vec2(1.,1.35);return mix(texture(t,(p-z.xy)/m),texture(t,(p-z.zw)/m+.37),gewicht);}
vec4 dreh(sampler2D t,vec2 p,vec4 z,float k,mat2 M){vec4 a=mix(texture(t,M*(p-z.xy)/k),texture(t,M*(p-z.zw)/k+.37),gewicht);return vec4((a.xy-.5)*M+.5,a.zw);}`;

export function createWasserbild(fluss, kacheln, licht) {
  const L = FELD.L, uni = { ...fluss.uni, kw: { value: kacheln.w }, kl: { value: kacheln.l }, kt: { value: kacheln.t }, zeit: { value: 0 }, ...licht };
  // Netz: über der Karte eng, draußen immer weiter
  const linie = (a, b) => { const o = []; let x = -L / 2, d = .8; while (x > a) { x -= d; d = x < -330 || a > -500 ? d * 1.09 : Math.min(d * 1.02, 1.6); o.unshift(Math.max(x, a)); } const n = 520; for (let i = 0; i <= n; i++) o.push(-L / 2 + L * i / n); x = L / 2; d = .8; while (x < b) { x += d; d *= 1.09; o.push(Math.min(x, b)); } return o; };
  const X = linie(-420, 420), Z = linie(-520, 200), geo = new THREE.BufferGeometry(), po = new Float32Array(X.length * Z.length * 3);
  Z.forEach((z, j) => X.forEach((x, i) => { const k = (j * X.length + i) * 3; po[k] = x; po[k + 2] = z; }));
  geo.setAttribute('position', new THREE.BufferAttribute(po, 3));
  // In Kacheln geteilt: die Karte rechnet nur die Ecken, die im Bild liegen; alle Kacheln teilen sich dieselben Ecken
  const FELDER = 48, teile = [];
  for (let v = 0; v < Z.length - 1; v += FELDER) for (let u = 0; u < X.length - 1; u += FELDER) {
    const nx = Math.min(FELDER, X.length - 1 - u), nz = Math.min(FELDER, Z.length - 1 - v), ix = new Uint32Array(nx * nz * 6); let k = 0;
    for (let j = v; j < v + nz; j++) for (let i = u; i < u + nx; i++) { const a = j * X.length + i, b = a + 1, c = a + X.length, d = c + 1; ix[k++] = a; ix[k++] = c; ix[k++] = b; ix[k++] = b; ix[k++] = c; ix[k++] = d; }
    const g = new THREE.BufferGeometry(), x0 = X[u] - 5, x1 = X[u + nx] + 5, z0 = Z[v] - 5, z1 = Z[v + nz] + 5;   // 5 m Rand: der Kamm eilt seinen Ecken voraus
    g.setAttribute('position', geo.attributes.position); g.setIndex(new THREE.BufferAttribute(ix, 1));
    g.boundingBox = new THREE.Box3(new THREE.Vector3(x0, -26, z0), new THREE.Vector3(x1, 14, z1)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); teile.push(g);
  }
  const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: uni, transparent: true, depthWrite: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, premultipliedAlpha: true,
    vertexShader: LESEN + LAUF + FLACH + /* glsl */`
out vec3 wp;out vec2 pp;out vec4 zz;out float kipp;out float wand;out vec4 gr;out vec2 gn;out vec3 li;out vec4 gw;
uniform highp sampler2DShadow sonnenkarte;uniform mat4 sonnenort;uniform vec4 sonnenwerte;uniform vec3 sonne;
// Licht je Ecke statt je Bildpunkt: li.x Sonne auf der Oberfläche, li.y Sonne, die durch das Wasser kommt, li.z Himmel im Spiegelbild (0 = dort steht ein Haus)
float schatten(vec3 P){if(sonnenwerte.x<.5)return 1.;vec3 c=(sonnenort*vec4(P,1.)).xyz;c.z+=sonnenwerte.y;vec2 rand=min(c.xy,1.-c.xy);if(min(rand.x,rand.y)<=0.||c.z>1.)return 1.;
  float r=sonnenwerte.z,h=.2*(texture(sonnenkarte,vec3(c.xy,c.z))+texture(sonnenkarte,vec3(c.xy+vec2(r,.4*r),c.z))+texture(sonnenkarte,vec3(c.xy+vec2(-.4*r,r),c.z))+texture(sonnenkarte,vec3(c.xy-vec2(r,.4*r),c.z))+texture(sonnenkarte,vec3(c.xy-vec2(-.4*r,r),c.z)));
  return mix(1.,h,smoothstep(0.,.03,min(rand.x,rand.y)));}
vec3 beleuchte(vec3 P,float roh){float k=schatten(P),innen=0.,wand=0.,t=1.1,haus=0.;
  // zur Sonne hin: Wasserberge und Häuser aus den Höhenbildern, auch wo die Schattenkarte nicht hinreicht
  for(int i=0;i<5;i++){vec3 Q=P+sonne*t;vec2 q=Q.xz/L+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)break;vec4 w=textureLod(zeig,q,0.);float ho=sonne.y*t,d=w.y>.1?w.x-roh-ho:-9.,e=textureLod(boden,q,0.).x-Q.y;innen+=.55*t*clamp(d*1.5+.3,0.,1.);wand=max(wand,max((d-.25)/t,(e-.3)/t));t*=1.85;}
  vec3 R=reflect(normalize(P-cameraPosition),vec3(0.,1.,0.));t=1.6;for(int i=0;i<3;i++){vec3 Q=P+R*t;haus=max(haus,smoothstep(-.6,1.2,textureLod(boden,Q.xz/L+.5,0.).x-Q.y));t*=2.3;}
  return vec3(k*(1.-smoothstep(0.,.2,wand)),k*exp(-innen*.55),1.-haus);}
vec4 grob(vec2 p,vec4 z,vec2 m,float lod){return mix(textureLod(kl,(p-z.xy)/m,lod),textureLod(kl,(p-z.zw)/m+.37,lod),gewicht);}
void main(){vec2 p=position.xz;pp=p;vec4 c,n,f,z=vec4(0.);kipp=0.;wand=0.;float roh=0.;
  if(p.y<-L*.5){vec2 a=zufluss(p),b=zufluss(p+vec2(0.,.8));c=vec4(a.x>0.?a.x-1.5:-1.8,a.x,0.,a.y);if(a.x<=0.)c.x=-3.;n=vec4(0.,(b.x-a.x)/.8,0.,a.x>.1&&front(p.x)-p.y<4.?6.:0.);f=vec4(front(p.x)-p.y<9.?1.:.25,1.,.4,front(p.x)-p.y<6.?1.:0.);}
  else{vec2 q=p/L+.5;c=textureLod(zeig,q,0.);roh=c.x;
    // an den Kasernen: die Höhe nur vom Wasser daneben nehmen, nie von der Wand
    {float hoch=-9.;vec2 e=vec2(2.2/L,0.);for(int i=0;i<4;i++){vec2 d=i==0?e:i==1?-e:i==2?e.yx:-e.yx;hoch=max(hoch,textureLod(boden,q+d,0.).x);}
      if(max(hoch,textureLod(boden,q,0.).x)>5.){float su=0.,ge=0.;for(int j=-3;j<=3;j++)for(int i=-3;i<=3;i++){vec2 o=q+vec2(i,j)*1.6/L;if(textureLod(boden,o,0.).x>3.6)continue;vec4 t=textureLod(zeig,o,0.);if(t.y<.02)continue;float w=1./(1.+float(i*i+j*j));su+=flach(t.x,t.y,o)*w;ge+=w;}
        c.x=ge>0.?su/ge:2.5;wand=1.;}}
    if(wand<.5)c.x=flach(c.x,c.y,q);n=textureLod(neige,q,0.);f=textureLod(schaum,q,0.);z=textureLod(zug,q,0.);}
  zz=z;vec3 P=vec3(p.x,c.x,p.y);
  // beim Ablaufen sinkt der Spiegel in der Schlucht tiefer als die Rechnung reicht: am Rand entsteht der Wasserfall
  if(s>72.5&&abs(p.x)<48.&&abs(p.y)<48.)P.y-=17.*smoothstep(72.5,80.,s)*smoothstep(-2.,-5.,texelFetch(boden,clamp(ivec2((p/L+.5)*${FELD.N}.),ivec2(0),ivec2(${FELD.N - 1})),0).x);
  if(c.y>0.){
    // Verwirbelung: wo es bricht, wird die Oberfläche klumpig
    float a=clamp(f.a,0.,1.2)*smoothstep(0.,1.5,c.y),k=.6*zieh(kl,p,z,13.).b+.4*zieh(kl,p.yx*vec2(.83,-1.)+17.,z.yxwz*vec4(.83,-1.,.83,-1.),29.).b-.5,k2=zieh(kl,p,z,5.).b-.5;
    P.y+=(1.-.8*wand)*a*(1.5*k+.5*k2)+smoothstep(.2,2.,c.y)*(.45*(zieh(kw,p,z,17.).b-.5)*(1.+.06*length(c.zw)));
    // Überschlag: der Kamm eilt voraus, der Fuß bleibt zurück
    float st=smoothstep(2.5,6.,n.a)*smoothstep(12.,7.,front(p.x)-p.y)*step(s,67.5);if(st>0.){vec2 r=normalize(c.zw+vec2(0.,.001));float vor=P.y;vec2 q=clamp((p+r*3.)/L+.5,0.,1.);float fuss=p.y<-L*.5?0.:max(textureLod(zeig,q,0.).x,-1.);float t=clamp((vor-fuss)/max(n.a,1.),0.,1.);
      kipp=st*t;P.xz+=r*st*(2.0*t*t-.6*(1.-t))*(.75+.6*(k+.5));P.y-=st*.3*t*t;}
  }
  // die groben Schaumbilder (23, 31, 61 m) ändern sich langsam: an den Ecken lesen statt in jedem Bildpunkt
  {vec2 g=p.y<-L*.5?p-vec2(0.,(s-50.)*17.):p;g.y-=.8*c.x;float zug2=smoothstep(5.,13.,length(c.zw))*(1.-clamp(f.a,0.,1.));vec4 a=grob(g,z,23.*vec2(1.,1.35),2.8);
   gr=vec4(a.b,grob(g,z,31.*mix(vec2(1.),vec2(.92,1.5),zug2),2.4).b,grob(g,z,61.*vec2(1.,1.35),1.4).b,0.);gn=a.ga;}
  // Dünung (27 m) und die Nähe der Häuser ebenso
  {bool au=p.y<-L*.5;vec2 g=au?p-vec2(0.,(s-50.)*17.):p;g.y-=.8*(au?c.x:roh);gw=vec4(mix(textureLod(kw,(g-z.xy)/(27.*vec2(1.,1.35)),1.6).xy,textureLod(kw,(g-z.zw)/(27.*vec2(1.,1.35))+.37,1.6).xy,gewicht),au?vec2(0.):textureLod(nahe,p/L+.5,0.).gb);}
  li=c.y>0.?beleuchte(P,roh):vec3(1.);wp=P;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
    fragmentShader: LESEN + LAUF + LICHT + /* glsl */`
in vec3 wp;in vec2 pp;in vec4 zz;in float kipp;in float wand;in vec4 gr;in vec2 gn;in vec3 li;in vec4 gw;layout(location=0) out vec4 farbe;
void main(){vec2 p=pp,q=p/L+.5;vec4 c,n,f;bool aussen=p.y<-L*.5;
  if(aussen){vec2 a=zufluss(p);if(a.x<=0.)discard;vec2 b=zufluss(p+vec2(0.,.8)),e=zufluss(p+vec2(.8,0.));float d=front(p.x)-p.y;c=vec4(a.x-1.5,a.x,0.,a.y);n=vec4((e.x-a.x)/.8,(b.x-a.x)/.8,0.,0.);f=vec4(d<9.?1.:1.*exp(-(d-9.)/14.)+.1,1.,.5,d<7.?1.:0.);}
  else{c=texture(zeig,q);if(c.y<=.0)discard;n=texture(neige,q);f=texture(schaum,q);}
  n*=mix(1.,.12,wand);f.a*=1.-.5*wand;   // am Haus zählt das Gefälle der Wand nicht
  float tempo=length(c.zw),h=c.y;vec2 pz=aussen?p-vec2(0.,(s-50.)*17.):p;
  // an steilen Stellen das Bild nach unten abwickeln, statt es zu dehnen
  pz.y-=.8*c.x;
  vec3 V=normalize(cameraPosition-wp);
  // feine Wellen, von der Strömung mitgenommen; in ruhigen Flächen glatt
  float weit=distance(cameraPosition,wp),fern=1./(1.+pow(weit/130.,2.)),bruch=clamp(f.a,0.,1.);
  vec4 w1=dreh(kw,pz,zz,9.,DA),w2=dreh(kw,pz,zz,3.1,DB),l1=zieh(kl,pz,zz,8.5),l2=zieh(kl,pz,zz,2.9);
  float ruhig=smoothstep(.34,.70,.6*gr.z+.4*gr.x),rauh=(.10+.022*tempo)*mix(.78,1.2,ruhig)+.7*bruch;
  vec2 fein=((gw.xy-.5)*1.1+(w1.xy-.5)*1.3+(w2.xy-.5)*1.0*fern)*rauh*smoothstep(0.,.8,h);
  // Schaum: in der Strömung zu Streifen gezogen, an der Front und unter dem Sturz geschlossen, sonst nur Fäden
  float zug2=smoothstep(5.,13.,tempo);vec2 lang=mix(vec2(.92,1.75),vec2(1.05,1.),max(bruch,smoothstep(72.,75.,s)));
  float st1=mix(texture(kl,(pz-zz.xy)/(9.*lang)).r,texture(kl,(pz-zz.zw)/(9.*lang)+.37).r,gewicht),st2=gr.y;
  vec2 nr=gw.zw;
  float dichte=clamp(f.r,0.,1.);dichte=smoothstep(.12,1.,dichte*mix(.18,1.2,smoothstep(.34,.68,st2)));dichte=max(dichte,.85*smoothstep(.15,.8,bruch));dichte*=mix(1.,.42,smoothstep(63.,67.5,s)*step(s,72.));dichte=max(dichte,.5*smoothstep(.45,.06,h)*smoothstep(1.2,4.,tempo)*(1.-offen*smoothstep(71.,73.,s))*step(p.y,110.)*(1.-nr.x));
  // Kasernen: abgerissener Schaumsaum an der Mauer, treibende Schauminseln im Stillwasser dahinter
  vec2 nw=nr*(1.-smoothstep(73.,76.,s));
  dichte=max(dichte,.62*smoothstep(.50+.45*l1.b,1.15,nw.x+.35*(l2.b-.5))*smoothstep(.38,.66,.6*gr.x+.4*l1.b));
  dichte=max(dichte,nw.y*smoothstep(.10,.55,f.r)*(1.-bruch));
  float nah=smoothstep(45.,18.,weit);vec4 l5=vec4(0.);if(weit<45.)l5=zieh(kl,pz,zz,1.15);float klump=.45*l1.b+.33*l2.b+.22*mix(l2.b,l5.b,nah),locker=1.-smoothstep(.10,.55,dichte),m=mix(mix(st1*.46+l1.r*.24+l2.r*.30*fern+.14*(1.-fern),st1*.58+l1.r*.22+st2*.20,locker),klump,.75*bruch);
  float sch=mix(.86,.16,pow(dichte,.8)),kante=.07+.10*(1.-fern)+.09*locker,decke=smoothstep(sch-kante,sch+kante+.08,m)*smoothstep(.01,.10,dichte);
  vec3 N=normalize(vec3(-n.x*.9-fein.x,1.,-n.y*.9-fein.y));
  vec2 fs=((gn-.5)*1.2*bruch+(l1.ga-.5)*(1.1+1.3*bruch)+(l2.ga-.5)*1.1*fern);vec3 Nf=normalize(mix(N,normalize(vec3(-n.x*.6,1.,-n.y*.6)),.65)-vec3(fs.x,0.,fs.y)*mix(1.2,.55,nah));
  if(dot(N,V)<.02)N=normalize(N+V*(.05-dot(N,V)));
  float nv=max(dot(N,V),.02),frei=.62+.38*smoothstep(-.6,.3,n.z);
  float F=.028+.972*pow(1.-nv,4.2);
  vec3 R=reflect(-V,N);R.y=abs(R.y);
  // Wolken im Spiegelbild: der Himmel ist hell am Rand und fleckig darüber
  float wolke=texture(kl,R.xz/(R.y+.35)*.16+.2).b;vec3 sp=himmel(R)*(.70+.75*wolke)*F*GLANZ*mix(.28,1.,li.z);
  vec3 H=normalize(V+sonne);float nh=max(dot(N,H),0.);sp+=sonnenfarbe*(.02+.98*pow(1.-max(dot(V,H),0.),5.))*(1.05*pow(nh,20.)+5.*pow(nh,70.)*ruhig+12.*pow(nh,260.)*fern)*mix(.72,1.05,ruhig)*li.x;
  // trübes Wasser: dunkel in der Tiefe, heller, wo Luft und Schlick aufgewirbelt sind
  vec3 umgebung=mix(horizont,oben,.5+.5*N.y);
  float luft=clamp(f.b*.8+max(n.z,0.)*.35+.25*(gr.z-.4),0.,1.);
  vec3 trueb=mix(TIEF,LUFT,luft);
  float durch=pow(max(dot(-V,sonne)*.5+.5,0.),3.)*smoothstep(0.,.5,n.z+.25*kipp);
  vec3 koerper=trueb*(umgebung*1.1+sonnenfarbe*max(.50+1.9*(dot(N,sonne)-sonne.y),.0)*li.x)*frei+DURCH*sonnenfarbe*li.y*(.075+3.4*durch)*(1.-.5*luft);
  float tief=1.-exp(-h*(.25+.38*(1.-smoothstep(72.,77.,s))+1.1*luft)/max(nv,.35));   // solange die Flut steht, ist das Wasser trüb vom Schlick
  float dick=smoothstep(sch,sch+.45,m);
  vec3 schaumfarbe=SCHAUM*(umgebung*vec3(.50,.56,.64)+sonnenfarbe*.74*max(dot(Nf,sonne)*.72+.28,0.)*li.x+vec3(.10,.17,.16)*sonnenfarbe*li.y*(1.-li.x))*mix(.55,1.,dick)*mix(1.,.40+1.2*klump,.9*bruch)*mix(1.,.62+.62*l5.r+.2*l5.b,.8*nah)*frei;
  float a=tief,fo=decke*smoothstep(.0,.06,h)*mix(mix(.55,.38,locker),.97,dick)*mix(1.,.72+.5*l5.r,nah);
  vec3 k=(koerper*a+sp);k=mix(k,schaumfarbe,fo);
  float al=1.-(1.-a)*(1.-F)*(1.-fo);
  if(s>67.5){float rand=smoothstep(0.,.14,h);k*=rand;al*=rand;}   // dünne Reste laufen weich aus
  farbe=vec4(k,al);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`.replace('#include <tonemapping_fragment>', '#ifdef TONE_MAPPING\nfarbe.rgb=toneMapping(farbe.rgb);\n#endif').replace('#include <colorspace_fragment>', 'farbe=linearToOutputTexel(farbe);') });
  const flaeche = new THREE.Object3D(); flaeche.name = 'flut:fluss'; for (const g of teile) { const m = new THREE.Mesh(g, mat); m.renderOrder = 5; m.matrixAutoUpdate = false; flaeche.add(m); }

  const n = fluss.uni.ort.value?.image.width ?? 128, gg = new THREE.InstancedBufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); gg.setIndex([0, 1, 2, 0, 2, 3]); gg.instanceCount = n * n;
  const gm = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: uni, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, premultipliedAlpha: true,
    vertexShader: /* glsl */`uniform sampler2D ort,tempo;out vec2 u;out float al;out float hoch;
void main(){int n=textureSize(ort,0).x;ivec2 i=ivec2(gl_InstanceID%n,gl_InstanceID/n);vec4 P=texelFetch(ort,i,0),W=texelFetch(tempo,i,0);u=position.xy*.5+.5;if(P.w<=0.){gl_Position=vec4(2.,2.,2.,1.);al=0.;return;}
  float g=W.w*(1.+.7*(1.-min(P.w,1.)));al=smoothstep(0.,.45,P.w)*.72;hoch=float(gl_InstanceID%7)/7.;
  vec4 v=viewMatrix*vec4(P.xyz,1.);vec2 r=(viewMatrix*vec4(W.xyz,0.)).xy;float l=length(r);r=l>.1?r/l:vec2(0.,1.);vec2 s=position.xy*g;
  v.xy+=r*s.x*(1.3+min(l*.2,3.6))+vec2(-r.y,r.x)*s.y;gl_Position=projectionMatrix*v;}`,
    fragmentShader: LICHT + /* glsl */`uniform sampler2D kt;in vec2 u;in float al;in float hoch;layout(location=0) out vec4 farbe;
void main(){float a=texture(kt,u).a*al;if(a<.01)discard;vec3 c=vec3(.70,.73,.73)*(mix(horizont,oben,.7)*.7+sonnenfarbe*(.26+.16*(u.y)));farbe=vec4(c,1.);
#ifdef TONE_MAPPING
farbe.rgb=toneMapping(farbe.rgb);
#endif
farbe=linearToOutputTexel(farbe);farbe=vec4(farbe.rgb*a,a);}` });
  const gischt = new THREE.Mesh(gg, gm); gischt.frustumCulled = false; gischt.name = 'flut:gischt'; gischt.renderOrder = 6;
  return { flaeche, gischt, uni, ruhen() { for (const g of teile) g.dispose(); }, dispose() { geo.dispose(); for (const g of teile) g.dispose(); gg.dispose(); mat.dispose(); gm.dispose(); } };
}
