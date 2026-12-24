// Bilder beim Laden auf der Grafikkarte in BC7 packen (Modus 6): ein Viertel des Grafikspeichers, die Dateien bleiben kleine .webp.
// Kann die Karte kein BC7 oder ist das Bild zu klein, kommt das Bild unverändert zurück.
import * as THREE from 'three';

const FS = `precision highp float; precision highp int; uniform highp sampler2D t; uniform int stufe; uniform bool srgb; layout(location=0) out highp uvec4 aus;
const float W[16]=float[16](0.,4.,9.,13.,17.,21.,26.,30.,34.,38.,43.,47.,51.,55.,60.,64.);
vec4 c[16];
void ende(vec4 e, out ivec4 q, out int p){ vec4 a=clamp(floor(e*.5+.5),0.,127.), b=clamp(floor((e-1.)*.5+.5),0.,127.), da=a*2.-e, db=b*2.+1.-e; if(dot(da,da)<dot(db,db)){ q=ivec4(a); p=0; } else { q=ivec4(b); p=1; } }
float waehle(ivec4 q0,int p0,ivec4 q1,int p1, out int idx[16]){ vec4 a=vec4(q0*2+p0), b=vec4(q1*2+p1), d=b-a; float dd=max(dot(d,d),1e-4), s=0.;
  for(int i=0;i<16;i++){ float u=clamp(dot(c[i]-a,d)/dd,0.,1.); int k=int(u*15.+.5), n=k; float be=1e9; for(int j=max(k-1,0);j<=min(k+1,15);j++){ vec4 r=floor((a*(64.-W[j])+b*W[j]+32.)/64.)-c[i]; float f=dot(r,r); if(f<be){ be=f; n=j; } } idx[i]=n; s+=be; } return s; }
void main(){ ivec2 g=textureSize(t,stufe)-1, o=ivec2(gl_FragCoord.xy)*4; vec4 m=vec4(0.);
  for(int i=0;i<16;i++){ vec4 v=texelFetch(t,min(o+ivec2(i&3,i>>2),g),stufe); if(srgb) v.rgb=mix(v.rgb*12.92,1.055*pow(max(v.rgb,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,v.rgb)); c[i]=clamp(v,0.,1.)*255.; m+=c[i]; }
  m/=16.; mat4 K=mat4(0.); for(int i=0;i<16;i++){ vec4 d=c[i]-m; K+=outerProduct(d,d); }
  vec4 x=vec4(K[0][0],K[1][1],K[2][2],K[3][3]); int gr=x.x>x.y?(x.x>x.z?0:2):(x.y>x.z?1:2); if(x.w>x[gr]) gr=3; x=K[gr]; for(int i=0;i<8;i++){ x=K*x; x/=max(max(abs(x.x),abs(x.y)),max(max(abs(x.z),abs(x.w)),1e-6)); } float L=length(x); x=L>1e-5?x/L:vec4(.5);
  float lo=1e9, hi=-1e9; for(int i=0;i<16;i++){ float u=dot(c[i]-m,x); lo=min(lo,u); hi=max(hi,u); }
  ivec4 q0,q1; int p0,p1, idx[16]; ende(clamp(m+x*lo,0.,255.),q0,p0); ende(clamp(m+x*hi,0.,255.),q1,p1); float f=waehle(q0,p0,q1,p1,idx);
  for(int r=0;r<2;r++){ float aa=0.,ab=0.,bb=0.; vec4 A=vec4(0.),B=vec4(0.); for(int i=0;i<16;i++){ float w=W[idx[i]]/64., v=1.-w; aa+=v*v; ab+=v*w; bb+=w*w; A+=c[i]*v; B+=c[i]*w; } float D=aa*bb-ab*ab; if(D<1e-3) break;
    ivec4 n0,n1; int s0,s1, jd[16]; ende(clamp((A*bb-B*ab)/D,0.,255.),n0,s0); ende(clamp((B*aa-A*ab)/D,0.,255.),n1,s1); float h=waehle(n0,s0,n1,s1,jd); if(h>=f) break; f=h; q0=n0; q1=n1; p0=s0; p1=s1; idx=jd; }
  if(idx[0]>7){ ivec4 z=q0; q0=q1; q1=z; int y=p0; p0=p1; p1=y; for(int i=0;i<16;i++) idx[i]=15-idx[i]; }
  uvec4 a=uvec4(q0), b=uvec4(q1); aus.x=64u|a.r<<7|b.r<<14|a.g<<21|(b.g&15u)<<28; aus.y=b.g>>4|a.b<<3|b.b<<10|a.a<<17|b.a<<24|uint(p0)<<31;
  aus.z=uint(p1)|uint(idx[0])<<1; for(int i=1;i<8;i++) aus.z|=uint(idx[i])<<uint(4*i); aus.w=0u; for(int i=8;i<16;i++) aus.w|=uint(idx[i])<<uint(4*(i-8)); }`;

// Einmal je Farbart prüfen: dieselbe Stelle aus dem alten und dem gepackten Bild lesen. Weicht sie ab, packt diese Karte nichts mehr.
const PS = `precision highp float; uniform sampler2D t; uniform vec2 g; layout(location=0) out vec4 aus; void main(){ vec2 p=floor(g*.5)-32.+gl_FragCoord.xy; aus=textureLod(t,p/g,0.); }`;
const geprueft = {}; let aus = false;
function pruefe(R, alt, neu, w, h) {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: PS, uniforms: { t: { value: null }, g: { value: new THREE.Vector2(w, h) } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false }), q = werk.s.children[0], rt = new THREE.WebGLRenderTarget(64, 64, { depthBuffer: false }), l = [alt, neu].map(t => { m.uniforms.t.value = t; q.material = m; R.setRenderTarget(rt); R.render(werk.s, werk.c); const d = new Uint8Array(16384); R.readRenderTargetPixels(rt, 0, 0, 64, 64, d); return d; });
  q.material = werk.m; m.dispose(); rt.dispose(); let f = 0; for (let i = 0; i < 16384; i++) f += Math.abs(l[0][i] - l[1][i]); return f / 16384;
}
let werk = null, karte = null; export const kompaktMit = R => { karte = R; }; const NEIN = /[?&]roh\b/.test(globalThis.location?.search || '');
export const speicher = { vorher: 0, nachher: 0, bilder: 0 };
/** t = fertig geladenes THREE.Texture; gibt das gepackte Bild zurück und räumt das alte weg. gross = kleinste Kantenlänge, ab der sich Packen lohnt */
export function kompakt(R, t, gross = 512) {
  R ||= karte; if (!R || !t) return t;
  const w = t.image?.width, h = t.image?.height;
  if (NEIN || aus || !w || t.isCompressedTexture || w % 4 || h % 4 || Math.min(w, h) < gross || !R.extensions.has('EXT_texture_compression_bptc')) return t;
  if (!werk) { const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: FS, uniforms: { t: { value: null }, stufe: { value: 0 }, srgb: { value: false } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; const s = new THREE.Scene(); s.add(q); werk = { m, s, c: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1) }; }
  const vor = R.getRenderTarget(), an = t.anisotropy, mips = []; let out = null;
  try {
    t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 1; werk.m.uniforms.t.value = t; werk.m.uniforms.srgb.value = t.colorSpace === THREE.SRGBColorSpace;
    for (let i = 0, a = w, b = h; ; i++, a = Math.max(1, a >> 1), b = Math.max(1, b >> 1)) {
      const x = Math.ceil(a / 4), y = Math.ceil(b / 4), rt = new THREE.WebGLRenderTarget(x, y, { format: THREE.RGBAIntegerFormat, type: THREE.UnsignedIntType, internalFormat: 'RGBA32UI', depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      werk.m.uniforms.stufe.value = i; R.setRenderTarget(rt); R.render(werk.s, werk.c); const d = new Uint32Array(x * y * 4); R.readRenderTargetPixels(rt, 0, 0, x, y, d); rt.dispose();
      if (!i && !d.some(v => v)) throw new Error('leer'); mips.push({ data: new Uint8Array(d.buffer), width: a, height: b }); if (a === 1 && b === 1) break;
    }
    out = new THREE.CompressedTexture(mips, w, h, THREE.RGBA_BPTC_Format, THREE.UnsignedByteType, t.mapping, t.wrapS, t.wrapT, t.magFilter, THREE.LinearMipmapLinearFilter, an, t.colorSpace);
    out.name = t.name; out.channel = t.channel; out.repeat.copy(t.repeat); out.offset.copy(t.offset); out.needsUpdate = true; R.initTexture(out); for (const m of mips) m.data = null;   // liegt jetzt auf der Karte
    if (!geprueft[t.colorSpace]) { geprueft[t.colorSpace] = true; const f = speicher.fehler = pruefe(R, t, out, w, h); if (!(f < 6)) { aus = true; out.dispose(); throw new Error('Karte packt falsch, Abweichung ' + f); } }
    speicher.vorher += w * h * 4 * 4 / 3; speicher.nachher += w * h * 4 / 3; speicher.bilder++;
  } catch (e) { console.warn('Bild nicht gepackt:', e.message); t.anisotropy = an; out = null; }
  R.setRenderTarget(vor); werk.m.uniforms.t.value = null; if (!out) return t; t.dispose(); t.image?.close?.(); return out;
}
