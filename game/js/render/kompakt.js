// Bilder beim Laden auf der Grafikkarte packen: ein Viertel des Grafikspeichers, die Dateien bleiben kleine .webp.
// Farbe und Masken: BC7, Modus 6, und Modus 5, wo ein Kanal einen eigenen Verlauf hat (dünne Linien mit Durchsicht, Teammaske, Rauheit/Metall).
// Normalen: BC5, zwei Kanäle; three rechnet den dritten selbst (USE_PACKED_NORMALMAP).
// Kann die Karte kein BC7 oder ist das Bild zu klein, kommt das Bild unverändert zurück.
import * as THREE from 'three';
import { amStueck, istSanft, naechstesBild } from './luft.js';

// Drei kleine Programme statt eines großen: Direct3D rechnet Schleifen und Funktionen beim Bauen aus, und das große brauchte auf dem PC 7 bis 15 Sekunden.
// Modus 6 schreibt seinen Fehler als Tiefe; Modus 5 rechnet je Durchgang einen Kanal, und der Tiefentest behält den kleinsten Fehler.
const KOPF = `precision highp float; precision highp int; uniform highp sampler2D t; uniform int stufe; uniform bool srgb, kopf; layout(location=0) out highp uvec4 aus;
vec4 c[16]; const float TIEFE=1./4194304.; /* 2 hoch 22, mehr als der größte Fehler 16*4*255*255; Zweierpotenz, damit nichts gerundet wird */
vec4 lade(){ ivec2 g=textureSize(t,stufe)-1, o=ivec2(gl_FragCoord.xy)*4; vec4 m=vec4(0.);
  for(int i=0;i<16;i++){ ivec2 z=min(o+ivec2(i&3,i>>2),g); if(kopf) z.y=g.y-z.y; vec4 v=texelFetch(t,z,stufe); if(srgb) v.rgb=mix(v.rgb*12.92,1.055*pow(max(v.rgb,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,v.rgb)); c[i]=clamp(v,0.,1.)*255.; m+=c[i]; } return m; }
`;
const FS6 = `const float W[16]=float[16](0.,4.,9.,13.,17.,21.,26.,30.,34.,38.,43.,47.,51.,55.,60.,64.);
void ende(vec4 e, out ivec4 q, out int p){ vec4 a=clamp(floor(e*.5+.5),0.,127.), b=clamp(floor((e-1.)*.5+.5),0.,127.), da=a*2.-e, db=b*2.+1.-e; if(dot(da,da)<dot(db,db)){ q=ivec4(a); p=0; } else { q=ivec4(b); p=1; } }
float waehle(ivec4 q0,int p0,ivec4 q1,int p1, out int idx[16]){ vec4 a=vec4(q0*2+p0), b=vec4(q1*2+p1), d=b-a; float dd=max(dot(d,d),1e-4), s=0.;
  for(int i=0;i<16;i++){ float u=clamp(dot(c[i]-a,d)/dd,0.,1.); int k=int(u*15.+.5), n=k; float be=1e9; for(int j=max(k-1,0);j<=min(k+1,15);j++){ vec4 r=floor((a*(64.-W[j])+b*W[j]+32.)/64.)-c[i]; float f=dot(r,r); if(f<be){ be=f; n=j; } } idx[i]=n; s+=be; } return s; }
void main(){ vec4 m=lade();
  m/=16.; mat4 K=mat4(0.); for(int i=0;i<16;i++){ vec4 d=c[i]-m; K+=outerProduct(d,d); }
  vec4 x=vec4(K[0][0],K[1][1],K[2][2],K[3][3]); int gr=x.x>x.y?(x.x>x.z?0:2):(x.y>x.z?1:2); if(x.w>x[gr]) gr=3; x=K[gr]; for(int i=0;i<8;i++){ x=K*x; x/=max(max(abs(x.x),abs(x.y)),max(max(abs(x.z),abs(x.w)),1e-6)); } float L=length(x); x=L>1e-5?x/L:vec4(.5);
  float lo=1e9, hi=-1e9; for(int i=0;i<16;i++){ float u=dot(c[i]-m,x); lo=min(lo,u); hi=max(hi,u); }
  ivec4 q0,q1; int p0,p1, idx[16]; ende(clamp(m+x*lo,0.,255.),q0,p0); ende(clamp(m+x*hi,0.,255.),q1,p1); float f=waehle(q0,p0,q1,p1,idx);
  for(int r=0;r<2;r++){ float aa=0.,ab=0.,bb=0.; vec4 A=vec4(0.),B=vec4(0.); for(int i=0;i<16;i++){ float w=W[idx[i]]/64., v=1.-w; aa+=v*v; ab+=v*w; bb+=w*w; A+=c[i]*v; B+=c[i]*w; } float D=aa*bb-ab*ab; if(D<1e-3) break;
    ivec4 n0,n1; int s0,s1, jd[16]; ende(clamp((A*bb-B*ab)/D,0.,255.),n0,s0); ende(clamp((B*aa-A*ab)/D,0.,255.),n1,s1); float h=waehle(n0,s0,n1,s1,jd); if(h>=f) break; f=h; q0=n0; q1=n1; p0=s0; p1=s1; idx=jd; }
  if(idx[0]>7){ ivec4 z=q0; q0=q1; q1=z; int y=p0; p0=p1; p1=y; for(int i=0;i<16;i++) idx[i]=15-idx[i]; }
  uvec4 a=uvec4(q0), b=uvec4(q1); aus.x=64u|a.r<<7|b.r<<14|a.g<<21|(b.g&15u)<<28; aus.y=b.g>>4|a.b<<3|b.b<<10|a.a<<17|b.a<<24|uint(p0)<<31;
  aus.z=uint(p1)|uint(idx[0])<<1; for(int i=1;i<8;i++) aus.z|=uint(idx[i])<<uint(4*i); aus.w=0u; for(int i=8;i<16;i++) aus.w|=uint(idx[i])<<uint(4*(i-8));
  gl_FragDepth=f>96.?f*TIEFE:0.; }`;
const FS5 = `uniform int dreh; uniform highp sampler2D fehler;
// Modus 5: Farbe mit 4 Stufen, ein Kanal (dreh: 0 = Alpha, 1..3 = Rot, Grün, Blau) getrennt mit 4 eigenen Stufen
const float V[4]=float[4](0.,21.,43.,64.);
vec4 tausch(vec4 v,int r){ return r==1?v.agbr:r==2?v.rabg:r==3?v.rgab:v; }
float stufen(vec3 a,vec3 b,int r,out int id[16]){ vec3 d=b-a; float dd=max(dot(d,d),1e-4), s=0.; for(int i=0;i<16;i++){ vec3 v=tausch(c[i],r).rgb; int n=int(clamp(dot(v-a,d)/dd,0.,1.)*3.+.5); vec3 e=floor((a*(64.-V[n])+b*V[n]+32.)/64.)-v; id[i]=n; s+=dot(e,e); } return s; }
vec3 fein(ivec3 q){ return vec3(q*2+(q>>6)); }
float modus5(int r,out uvec4 aus5){
  vec3 m=vec3(0.); float al=255., ah=0.; for(int i=0;i<16;i++){ vec4 v=tausch(c[i],r); m+=v.rgb; al=min(al,v.a); ah=max(ah,v.a); } m/=16.; mat3 K=mat3(0.); for(int i=0;i<16;i++){ vec3 d=tausch(c[i],r).rgb-m; K+=outerProduct(d,d); }
  int gr=K[0][0]>K[1][1]?(K[0][0]>K[2][2]?0:2):(K[1][1]>K[2][2]?1:2); vec3 x=K[gr]; for(int i=0;i<6;i++){ x=K*x; x/=max(max(abs(x.x),max(abs(x.y),abs(x.z))),1e-6); } float L=length(x); x=L>1e-5?x/L:vec3(.577);
  float lo=1e9, hi=-1e9; for(int i=0;i<16;i++){ float u=dot(tausch(c[i],r).rgb-m,x); lo=min(lo,u); hi=max(hi,u); }
  ivec3 q0=ivec3(clamp((m+x*lo)*127./255.+.5,0.,127.)), q1=ivec3(clamp((m+x*hi)*127./255.+.5,0.,127.)); int id[16], ia[16]; float f=stufen(fein(q0),fein(q1),r,id);
  for(int k=0;k<2;k++){ float aa=0.,ab=0.,bb=0.; vec3 A=vec3(0.),B=vec3(0.); for(int i=0;i<16;i++){ vec3 v=tausch(c[i],r).rgb; float w=V[id[i]]/64., y=1.-w; aa+=y*y; ab+=y*w; bb+=w*w; A+=v*y; B+=v*w; } float D=aa*bb-ab*ab; if(D<1e-3) break;
    ivec3 n0=ivec3(clamp((A*bb-B*ab)/D*127./255.+.5,0.,127.)), n1=ivec3(clamp((B*aa-A*ab)/D*127./255.+.5,0.,127.)); int jd[16]; float h=stufen(fein(n0),fein(n1),r,jd); if(h>=f) break; f=h; q0=n0; q1=n1; id=jd; }
  al=floor(al+.5); ah=floor(ah+.5); for(int i=0;i<16;i++){ float v=tausch(c[i],r).a; int n=ah>al?int(clamp((v-al)/(ah-al),0.,1.)*3.+.5):0; float e=floor((al*(64.-V[n])+ah*V[n]+32.)/64.)-v; ia[i]=n; f+=e*e; }
  if(id[0]>1){ ivec3 z=q0; q0=q1; q1=z; for(int i=0;i<16;i++) id[i]=3-id[i]; } if(ia[0]>1){ float z=al; al=ah; ah=z; for(int i=0;i<16;i++) ia[i]=3-ia[i]; }
  uvec3 a=uvec3(q0), b=uvec3(q1); uint a0=uint(al), a1=uint(ah); aus5.x=32u|uint(r)<<6|a.r<<8|b.r<<15|a.g<<22|(b.g&7u)<<29; aus5.y=b.g>>3|a.b<<4|b.b<<11|a0<<18|(a1&63u)<<26; aus5.z=a1>>6|uint(id[0])<<2; for(int i=1;i<15;i++) aus5.z|=uint(id[i])<<uint(1+2*i); aus5.z|=(uint(id[15])&1u)<<31; aus5.w=uint(id[15])>>1|uint(ia[0])<<1; for(int i=1;i<16;i++) aus5.w|=uint(ia[i])<<uint(2*i);
  return f; }
void main(){ if(texelFetch(fehler,ivec2(gl_FragCoord.xy),0).r>0.){ lade(); uvec4 z; float f=modus5(dreh,z); aus=z; gl_FragDepth=f*TIEFE; } else discard; /* Modus 6 reicht hier */ }`;
const FSN = `// BC5: ein Kanal mit 8 Stufen
float kanal(float w[16],float hi,float lo,out int n[16]){ float s=0.; for(int i=0;i<16;i++){ n[i]=hi>lo?int(clamp((hi-w[i])/(hi-lo),0.,1.)*7.+.5):0; float e=hi+(lo-hi)*float(n[i])/7.-w[i]; s+=e*e; } return s; }
uvec2 bc4(float w[16]){ float hi=0., lo=255.; for(int i=0;i<16;i++){ hi=max(hi,w[i]); lo=min(lo,w[i]); } hi=floor(hi+.5); lo=floor(lo+.5); int n[16], j[16]; float f=kanal(w,hi,lo,n);
  for(int k=0;k<2;k++){ float aa=0.,ab=0.,bb=0.,A=0.,B=0.; for(int i=0;i<16;i++){ float y=float(n[i])/7., x=1.-y; aa+=x*x; ab+=x*y; bb+=y*y; A+=w[i]*x; B+=w[i]*y; } float D=aa*bb-ab*ab; if(D<1e-3) break; float h=clamp(floor((A*bb-B*ab)/D+.5),0.,255.), l=clamp(floor((B*aa-A*ab)/D+.5),0.,255.); if(h<=l) break; float g=kanal(w,h,l,j); if(g>=f) break; f=g; hi=h; lo=l; n=j; }
  uvec2 o=uvec2(uint(hi)|uint(lo)<<8,0u); if(hi>lo) for(int i=0;i<16;i++){ uint v=n[i]==0?0u:n[i]==7?1u:uint(n[i]+1); int b=16+3*i; if(b<32){ o.x|=v<<uint(b); if(b>29) o.y|=v>>uint(32-b); } else o.y|=v<<uint(b-32); } return o; }
void main(){ lade(); float X[16], Y[16]; for(int i=0;i<16;i++){ vec3 n=c[i].rgb/127.5-1.; float L=length(n); n=L>.05?n/L:vec3(0.,0.,1.); if(n.z<0.) n=vec3(n.xy/max(length(n.xy),1e-3),0.); /* zeigt nach innen (Backfehler): an den Rand */ X[i]=(n.x+1.)*127.5; Y[i]=(n.y+1.)*127.5; } aus=uvec4(bc4(X),bc4(Y)); }`;

// Einmal je Farbart prüfen: dieselbe Stelle aus dem alten und dem gepackten Bild lesen. Weicht sie ab, packt diese Karte dieses Verfahren nicht mehr (BC5 aus: Normalen gehen als BC7 weiter).
const PS = `precision highp float; uniform sampler2D t; uniform vec2 g; uniform bool n, k; uniform float s; layout(location=0) out vec4 aus; void main(){ vec2 p=floor(g*.5)-32.+gl_FragCoord.xy; p/=g; if(k) p.y=1.-p.y; aus=textureLod(t,p,s); if(n){ vec3 v=aus.rgb*2.-1.; float L=length(v); v=L>.05?v/L:vec3(0.,0.,1.); if(v.z<0.) v.xy/=max(length(v.xy),1e-3); aus=vec4(v.xy*.5+.5,0.,1.); } }`;
let geprueft = {}; const aus = { bc7: false, bc5: false };
function pruefe(R, alt, neu, w, h, nrm, kopf, ab = 0) {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: PS, uniforms: { t: { value: null }, n: { value: false }, k: { value: false }, s: { value: 0 }, g: { value: new THREE.Vector2(w, h) } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false }), q = werk.q, rt = new THREE.WebGLRenderTarget(64, 64, { depthBuffer: false });
  const l = [alt, neu].map((t, i) => { m.uniforms.t.value = t; m.uniforms.n.value = nrm && !i; m.uniforms.k.value = kopf && !i; m.uniforms.s.value = i ? 0 : ab; q.material = m; R.setRenderTarget(rt); R.render(werk.s, werk.c); const d = new Uint8Array(16384); R.readRenderTargetPixels(rt, 0, 0, 64, 64, d); return d; });
  m.dispose(); rt.dispose(); let f = 0; for (let i = 0; i < 16384; i++) f += Math.abs(l[0][i] - l[1][i]); return f / (nrm ? 8192 : 16384);
}


let werk = null, karte = null; const NEIN = /[?&]roh\b/.test(globalThis.location?.search || '');
export const speicher = { vorher: 0, nachher: 0, bilder: 0 };
const atem = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });   // lässt Eingaben und Bilder dazwischen, ohne die Bremse von setTimeout
const pause = () => istSanft() ? naechstesBild() : atem();   // läuft eine Partie, kommt je Bild nur ein kleines Stück dran
/** Karte anmelden. Der Pack-Shader ist groß, sein Bau beginnt darum sofort und nebenher */
export function kompaktMit(R) { karte = R; werk = null; geprueft = {}; aus.bc7 = aus.bc5 = false; for (const j of schlange.splice(0)) frei(j); if (!NEIN && kann(R)) baueWerk(R); }
const kann = (R, was = 'bptc') => R.extensions.has('EXT_texture_compression_' + was);
function baueWerk(R) {
  const u = { t: { value: null }, stufe: { value: 0 }, srgb: { value: false }, kopf: { value: false }, dreh: { value: 0 }, fehler: { value: null } }, q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); q.frustumCulled = false;
  const stoff = (fs, tiefe) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: KOPF + fs, uniforms: u, depthTest: tiefe !== null, depthWrite: tiefe !== null, depthFunc: tiefe ?? THREE.AlwaysDepth, blending: THREE.NoBlending, toneMapped: false });
  const s = new THREE.Scene(); s.add(q); const w = werk = { R, u, q, s, c: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), rt: null, fehler: null, m: { sechs: stoff(FS6, THREE.AlwaysDepth), fuenf: stoff(FS5, THREE.LessDepth), normal: stoff(FSN, null) }, da: {}, bereit: {} };
  const vor = R.getRenderTarget(), rt = ziel(4, 4); R.setRenderTarget(rt); for (const k in w.m) { q.material = w.m[k]; w.bereit[k] = hoechstens(R.compileAsync(s, w.c).catch(() => {}), 30000).then(() => { w.da[k] = true; }); } R.setRenderTarget(vor); rt.dispose();
  // Modus 5 verfeinert nur. Braucht sein Bau auf einer Karte viel länger als der Rest, geht es ohne ihn weiter
  w.farbe = w.bereit.sechs.then(() => Promise.race([w.bereit.fuenf, new Promise(r => setTimeout(r, 4000))])).then(() => { w.da.farbe = true; });
}
const ziel = (x, y) => new THREE.WebGLRenderTarget(x, y, { format: THREE.RGBAIntegerFormat, type: THREE.UnsignedIntType, internalFormat: 'RGBA32UI', depthTexture: new THREE.DepthTexture(x, y, THREE.FloatType), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
/** ein gemeinsames Ziel für alle Bilder; wächst bei Bedarf */
function flaeche(x, y) { if (!werk.rt || werk.rt.width < x || werk.rt.height < y) { const a = werk.rt; werk.rt = ziel(Math.max(x, a?.width || 0), Math.max(y, a?.height || 0)); a?.dispose(); werk.fehler?.dispose();
  const f = werk.fehler = new THREE.WebGLRenderTarget(werk.rt.width, werk.rt.height, { depthTexture: new THREE.DepthTexture(werk.rt.width, werk.rt.height, THREE.FloatType) }); werk.R.initRenderTarget(f); werk.u.fehler.value = f.depthTexture; } return werk.rt; }
/** Fehler von Modus 6 zum Nachschlagen beiseitelegen: aus dem Ziel, in das gerade gezeichnet wird, darf nicht gelesen werden */
function fehlerKopie() {
  const { R, rt, fehler } = werk, gl = R.getContext(), S = R.state, F = t => R.properties.get(t).__webglFramebuffer; gl.bindFramebuffer(gl.READ_FRAMEBUFFER, F(rt)); S.bindFramebuffer(gl.DRAW_FRAMEBUFFER, F(fehler));
  const { width: x, height: y } = rt; gl.blitFramebuffer(0, 0, x, y, 0, 0, x, y, gl.DEPTH_BUFFER_BIT, gl.NEAREST); /* ganze Fläche: Teile einer Tiefenfläche kopiert Direct3D nur über Umwege */ S.bindFramebuffer(gl.DRAW_FRAMEBUFFER, F(rt));   // gelesen wird weiter aus rt: readPixels kommt gleich danach
}

/** Lohnt und geht das Packen für ein Bild dieser Größe? */
export const packbar = (R, w, h, gross = 512) => !NEIN && !aus.bc7 && !!R && w > 0 && w % 4 === 0 && h % 4 === 0 && Math.min(w, h) >= gross && kann(R);
/**
 * t = fertig geladenes THREE.Texture. Gibt sofort das gepackte Bild zurück, gefüllt wird es nebenher (auf gepackt() warten, bevor gezeichnet wird). t wird dabei verbraucht.
 * gross = kleinste Kantenlänge, ab der sich Packen lohnt; art 'normal' = Normalen (BC5), sonst BC7; 'glanz' = BC7 in halber Kantenlänge, für Rauheit und Metall der Figuren: auch aus 8 m nicht zu unterscheiden, ein Viertel des Speichers. t.userData.kopf: Bild steht auf dem Kopf und wird beim Packen gedreht
 */
export function kompakt(R, t, gross = 512, art = 'farbe') {
  R ||= karte; const w = t?.image?.width, h = t?.image?.height; if (!R || !t || t.isCompressedTexture || !(t.userData.kopf || packbar(R, w, h, gross))) return t;
  if (werk?.R !== R) baueWerk(R); const nrm = art === 'normal' && !aus.bc5 && kann(R, 'rgtc');
  const ab = art === 'glanz' && packbar(R, w >> 1, h >> 1, gross) ? 1 : 0;   // ab = erste Stufe, die behalten wird
  const out = new THREE.CompressedTexture([], w >> ab, h >> ab, nrm ? THREE.RED_GREEN_RGTC2_Format : THREE.RGBA_BPTC_Format, THREE.UnsignedByteType, t.mapping, t.wrapS, t.wrapT, t.magFilter, THREE.LinearMipmapLinearFilter, t.anisotropy, t.colorSpace);   // version bleibt 0: three lädt selbst nichts hoch
  out.name = t.name; out.channel = t.channel; out.repeat.copy(t.repeat); out.offset.copy(t.offset); const j = { R, t, out, w, h, ab, nrm, weg: false, tex: null };
  out.addEventListener('dispose', () => { j.weg = true; if (j.tex) { R.getContext().deleteTexture(j.tex); j.tex = null; } R.properties.remove(out); });
  // needsUpdate hieße für three: neu hochladen. Das Original ist nach dem Packen aber weg, und der Start bräche ab. Gemeint ist immer eine andere Kachelung, die geht ohne Hochladen
  Object.defineProperty(out, 'needsUpdate', { set(v) { if (v && j.tex) { const gl = R.getContext(); R.state.activeTexture(gl.TEXTURE0); R.state.bindTexture(gl.TEXTURE_2D, j.tex); kachelung(R, out); R.state.unbindTexture(); } } });
  schlange.push(j); starte(); return out;
}
// Kommt ein Bild in dem Augenblick, in dem die letzte Runde endet, hat sie es nicht mehr gesehen: dann beginnt sofort eine neue. Jede Runde nimmt jedes Bild genau einmal, darum endet das immer
function starte() { laeuft ||= arbeite().finally(() => { laeuft = null; if (schlange.length) starte(); }); }
/** fertig, wenn alle bisher angemeldeten Bilder auf der Karte liegen */
export async function gepackt() { while (laeuft) await laeuft; }
const hoechstens = (p, ms) => Promise.race([p, new Promise(r => setTimeout(r, ms))]);
const schlange = []; let laeuft = null;

async function arbeite() {
  await atem(); const unterwegs = [];
  while (schlange.length) {
    // zuerst, wofür der Shader schon steht; sonst warten, bis der erste fertig ist
    const w = werk, art = j => j.nrm && !aus.bc5 ? 'normal' : 'farbe', n = schlange.findIndex(j => j.weg || j.R !== w?.R || w.da[art(j)]); if (n < 0) { await Promise.race([w.bereit.normal, w.farbe].filter((x, i) => schlange.some(j => (art(j) === 'normal') === !i))); continue; }
    const j = schlange.splice(n, 1)[0], was = j.nrm ? 'bc5' : 'bc7' + j.t.colorSpace, erstes = !geprueft[was]; if (j.weg || j.R !== karte) { frei(j); continue; }
    if (erstes) await Promise.all(unterwegs.splice(0));   // das erste Bild jeder Art allein: es entscheidet, ob diese Karte richtig packt
    try { if (aus.bc7 || (j.nrm && aus.bc5)) roh(j); else { await ladeHoch(j); if (j.weg || j.R !== karte) { frei(j); continue; } if (istSanft() && !erstes) { for (const _ of packeTeile(j)) { await naechstesBild(); if (j.weg || j.R !== karte || j.R.getContext().isContextLost()) break; } if (j.R !== karte) { frei(j); continue; } } else amStueck(packeTeile(j)); if (!erstes) frei(j); } } catch (e) { console.warn('Bild nicht gepackt:', e.message); notfalls(j); }
    const f = j.puffer ? fuelle(j, erstes && was).catch(e => { console.warn('Bild nicht übertragen:', e.message); notfalls(j); }) : null; if (erstes) await f; else if (f) { unterwegs.push(f); if (unterwegs.length > 5) await unterwegs.shift(); } await pause();
  }
  await Promise.all(unterwegs); if (werk?.rt) { werk.rt.dispose(); werk.fehler.dispose(); werk.rt = werk.fehler = werk.u.fehler.value = null; }
}
/** nach einem Fehler: das Original nehmen, wenn es noch da ist. Der Platz in bilder.js wird in jedem Fall frei, sonst bliebe das Laden stehen */
function notfalls(j) { try { if (j.t) roh(j); } catch (e) { console.warn('Bild fehlt:', e.message); frei(j); } }
function frei(j) { const t = j.t; if (!t) return; j.t = null; if (j.quelle) { j.R.getContext().deleteTexture(j.quelle); j.quelle = null; j.R.properties.remove(t); } t.dispose(); if (!t.source.geteilt) t.image?.close?.(); t.userData.frei?.(); }
const stufen = (w, h) => { const l = []; let ab = 0; for (let i = 0, a = w, b = h; ; i++, a = Math.max(1, a >> 1), b = Math.max(1, b >> 1)) { const x = Math.ceil(a / 4), y = Math.ceil(b / 4); l.push({ a, b, x, y, ab }); ab += x * y * 16; if (a === 1 && b === 1) { l.summe = ab; return l; } } };
/** Original in Streifen hochladen: ein Bild mit 4096 mal 4096 Punkten hält den Hauptfaden sonst bis zu 0,1 s an, und das Menü dahinter ruckelt */
async function ladeHoch(j) {
  const { R, t, w, h } = j, im = t.image; if (!(im instanceof ImageBitmap) || t.flipY || t.source.geteilt || R.properties.get(t).__webglTexture) return;
  const gl = R.getContext(), T = gl.TEXTURE_2D, S = R.state, zeilen = Math.max(64, Math.floor((istSanft() ? STREIFEN / 4 : STREIFEN) / w)), x = j.quelle = gl.createTexture(); S.activeTexture(gl.TEXTURE0); S.bindTexture(T, x);
  gl.texStorage2D(T, stufen(w, h).length, t.colorSpace === THREE.SRGBColorSpace ? gl.SRGB8_ALPHA8 : gl.RGBA8, w, h);
  for (let y = 0; y < h; y += zeilen) {
    if (y) await pause(); if (BREMSE) await nachkommen(gl); if (j.weg || j.R !== karte || gl.isContextLost()) return;
    S.activeTexture(gl.TEXTURE0); S.bindTexture(T, x); S.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); S.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); S.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); S.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    S.pixelStorei(gl.UNPACK_SKIP_ROWS, y); try { gl.texSubImage2D(T, 0, 0, y, w, Math.min(zeilen, h - y), gl.RGBA, gl.UNSIGNED_BYTE, im); } finally { S.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); }
    if (BREMSE) { zaeune.push([gl, gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), performance.now()]); gl.flush(); }
  }
  if (istSanft()) { await naechstesBild(); if (j.weg || j.R !== karte || gl.isContextLost()) return; S.activeTexture(gl.TEXTURE0); S.bindTexture(T, x); }
  gl.generateMipmap(T); for (const [k, v] of [[gl.TEXTURE_WRAP_S, 33071], [gl.TEXTURE_WRAP_T, 33071], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR]]) gl.texParameteri(T, k, v);
  const p = R.properties.get(t); if (!t.version) t.needsUpdate = true; p.__webglTexture = x; p.__version = t.version; S.unbindTexture();   // three kennt das Bild jetzt als hochgeladen
}
const STREIFEN = 1 << 21;   // Punkte je Streifen
/** Ein Streifen sind 8 MB. Ist der Grafikprozess gerade beschäftigt (Shader, Packen), läuft die Leitung zu ihm voll, und schon der nächste Streifen hält den Hauptfaden an, bis Platz ist: auf dem PC bis zu 118 ms.
 *  Darum dürfen höchstens zwei Streifen unterwegs sein, sonst wartet das Laden hier, ohne etwas anzuhalten */
const zaeune = [], UNTERWEGS = 2, BREMSE = !/[?&]ohneladebremse\b/.test(globalThis.location?.search || '');      // ?ohneladebremse: laden wie bis 0.8.5, zum Vergleichen
async function nachkommen(gl) {
  while (zaeune.length >= UNTERWEGS || zaeune.length && zaeune[0][0] !== gl) { const [g, z, t0] = zaeune[0];
    if (g === gl && z && !gl.isContextLost() && performance.now() - t0 < 2000 && gl.clientWaitSync(z, 0, 0) === gl.TIMEOUT_EXPIRED) { await atem(); continue; }
    zaeune.shift(); if (z && g === gl) gl.deleteSync(z); }
}
/** rechnet alle Stufen und legt sie in einen Puffer auf der Karte. Der Prozessor bekommt die Daten nie und wartet darum auch nicht */
function* packeTeile(j) {
  const { R, t, w, h, ab } = j, gl = R.getContext(), { u, m, q, s: szene, c } = werk, l = j.stufen = stufen(w >> ab, h >> ab), rt = flaeche(l[0].x, l[0].y), fuenf = werk.da.fuenf ? 4 : 0, teile = istSanft() ? 1 << 16 : Infinity;   // Blöcke je Stück
  // Zwischen zwei Stücken zeichnet das Spiel: jedes Stück stellt her, was es braucht, und räumt danach auf
  const tu = f => { const vor = R.getRenderTarget(), auto = R.autoClear; u.t.value = t; u.srgb.value = t.colorSpace === THREE.SRGBColorSpace; u.kopf.value = !!t.userData.kopf; try { R.autoClear = false; f(); } finally { R.autoClear = auto; R.setRenderTarget(vor); u.t.value = null; } };
  if (!j.quelle) { t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 1; if (!t.version) t.needsUpdate = true; R.initTexture(t); }
  if (!j.nrm && !fuenf) speicher.ohne5 = (speicher.ohne5 || 0) + 1; const p = j.puffer = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, p); gl.bufferData(gl.PIXEL_PACK_BUFFER, l.summe, gl.STREAM_COPY); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
  let voll = 0; for (const [i, s] of l.entries()) {
    const reihen = Math.min(s.y, Math.max(1, Math.floor(teile / s.x))), feld = (y = 0, n = s.y) => { u.stufe.value = i + ab; rt.viewport.set(0, 0, s.x, s.y); rt.scissorTest = n < s.y; rt.scissor.set(0, y, s.x, n); R.setRenderTarget(rt); };
    const male = function* (stoff, dreh) { for (let y = 0; y < s.y; y += reihen) { const n = Math.min(reihen, s.y - y); if (voll && voll + s.x * n > teile) { voll = 0; yield; } voll += s.x * n; tu(() => { u.dreh.value = dreh; feld(y, n); q.material = stoff; R.render(szene, c); }); } };
    yield* male(j.nrm ? m.normal : m.sechs, 0); if (!j.nrm && fuenf) { tu(() => { feld(); fehlerKopie(); }); for (let r = 0; r < fuenf; r++) yield* male(m.fuenf, r); }
    tu(() => { feld(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, p); gl.readPixels(0, 0, s.x, s.y, gl.RGBA_INTEGER, gl.UNSIGNED_INT, s.ab); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); });
  }
}
async function fuelle(j, pruefen) {
  const { R, w, h, nrm, out } = j, gl = R.getContext(), z = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), t0 = performance.now(); gl.flush();
  if (z) { do await new Promise(r => setTimeout(r, 4)); while (gl.clientWaitSync(z, 0, 0) === gl.TIMEOUT_EXPIRED && performance.now() - t0 < 10000 && !gl.isContextLost()); gl.deleteSync(z); }
  const p = j.puffer; j.puffer = null; if (j.weg || gl.isContextLost()) { gl.deleteBuffer(p); return frei(j); }
  const srgb = out.colorSpace === THREE.SRGBColorSpace, F = nrm ? 0x8DBD : srgb ? 0x8E8D : 0x8E8C; kann(R, nrm ? 'rgtc' : 'bptc');
  neuesBild(j, F, j.stufen.length); const sacht = istSanft(), lege = (i, y, n) => { const s = j.stufen[i]; R.state.activeTexture(gl.TEXTURE0); R.state.bindTexture(gl.TEXTURE_2D, j.tex); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, p); gl.compressedTexSubImage2D(gl.TEXTURE_2D, i, 0, y * 4, s.a, Math.min(n * 4, s.b - y * 4), F, s.x * n * 16, s.ab + y * s.x * 16); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); };
  for (let i = 0; i < j.stufen.length; i++) { const s = j.stufen[i], n = sacht ? Math.max(1, Math.floor((1 << 16) / s.x)) : s.y; for (let y = 0; y < s.y; y += n) { lege(i, y, Math.min(n, s.y - y)); if (sacht && s.x * s.y > 8192) { await naechstesBild(); if (j.weg || !j.tex || gl.isContextLost()) { gl.deleteBuffer(p); return frei(j); } } } }
  gl.deleteBuffer(p); R.state.unbindTexture();
  if (pruefen) { geprueft[pruefen] = true; const vor = R.getRenderTarget(), f = pruefe(R, j.t, out, w >> j.ab, h >> j.ab, nrm, !!j.t.userData.kopf, j.ab); R.setRenderTarget(vor); speicher.fehler = Math.max(speicher.fehler || 0, f); (speicher.proben ||= {})[pruefen] = f; if (!(f < 6)) { aus[nrm ? 'bc5' : 'bc7'] = true; console.warn('Karte packt falsch, Abweichung ' + f); return roh(j); } frei(j); }
  speicher.vorher += w * h * 4 * 4 / 3; speicher.nachher += (w >> j.ab) * (h >> j.ab) * 4 / 3; speicher.bilder++;
}
const WICKEL = { [THREE.RepeatWrapping]: 10497, [THREE.ClampToEdgeWrapping]: 33071, [THREE.MirroredRepeatWrapping]: 33648 };
/** Kachelung und Filter für das gerade gebundene Bild */
function kachelung(R, out) {
  const gl = R.getContext(), T = gl.TEXTURE_2D, a = R.extensions.get('EXT_texture_filter_anisotropic');
  for (const [k, v] of [[gl.TEXTURE_WRAP_S, WICKEL[out.wrapS]], [gl.TEXTURE_WRAP_T, WICKEL[out.wrapT]], [gl.TEXTURE_MAG_FILTER, out.magFilter === THREE.NearestFilter ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR]]) gl.texParameteri(T, k, v);
  if (a && out.anisotropy > 1) gl.texParameterf(T, a.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(out.anisotropy, R.capabilities.getMaxAnisotropy()));
}
/** legt den Platz für out auf der Karte an und lässt ihn gebunden */
function neuesBild(j, format, stufen) {
  const { R, out } = j, gl = R.getContext(), T = gl.TEXTURE_2D; if (j.tex) gl.deleteTexture(j.tex); const x = j.tex = gl.createTexture(); R.state.activeTexture(gl.TEXTURE0); R.state.bindTexture(T, x); gl.texStorage2D(T, stufen, format, j.w >> j.ab, j.h >> j.ab);
  kachelung(R, out); R.properties.get(out).__webglTexture = x;
}
/** Ersatz, wenn die Karte falsch packt: das ungepackte Original, bei Bedarf gedreht, unter demselben Namen */
function roh(j) {
  const { R, t, w, h } = j, gl = R.getContext(); if (j.puffer) { gl.deleteBuffer(j.puffer); j.puffer = null; } t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; if (!t.version) t.needsUpdate = true; R.initTexture(t);
  neuesBild(j, t.colorSpace === THREE.SRGBColorSpace ? gl.SRGB8_ALPHA8 : gl.RGBA8, stufen(w >> j.ab, h >> j.ab).length); const x = w >> j.ab, y = h >> j.ab, art = j.ab ? gl.LINEAR : gl.NEAREST, [a, b] = [R.properties.get(t).__webglTexture, j.tex].map((x, i) => { const f = gl.createFramebuffer(), z = i ? gl.DRAW_FRAMEBUFFER : gl.READ_FRAMEBUFFER; R.state.bindFramebuffer(z, f); gl.framebufferTexture2D(z, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x, 0); return f; });
  gl.disable(gl.SCISSOR_TEST); if (t.userData.kopf) gl.blitFramebuffer(0, 0, w, h, 0, y, x, 0, gl.COLOR_BUFFER_BIT, art); else gl.blitFramebuffer(0, 0, w, h, 0, 0, x, y, gl.COLOR_BUFFER_BIT, art); R.state.setScissorTest(false);
  R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null); gl.deleteFramebuffer(a); gl.deleteFramebuffer(b); R.state.bindTexture(gl.TEXTURE_2D, j.tex); gl.generateMipmap(gl.TEXTURE_2D); R.state.unbindTexture(); frei(j);
}
/** Wie kompakt, für Bilder, die schon in Werkstoffen unter wurzel stecken (Effekte): tauscht sie dort aus */
export function kompaktIn(wurzel, t, gross = 512) {
  const neu = kompakt(null, t, gross); if (neu !== t) wurzel.traverse(o => { for (const u of Object.values(o.material?.uniforms || {})) if (u.value === t) u.value = neu; }); return neu;
}
