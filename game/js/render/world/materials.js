// Oberflächen der Arena: alles MeshStandardMaterial (Licht, Schatten, Nebel der Ansicht gelten), Farbe und Relief kommen aus Textur-Arrays.
import * as THREE from 'three';
export const shared = { uTime: { value: 0 }, uNoise: { value: null }, uGC: { value: null }, uGN: { value: null }, uPC: { value: null }, uPN: { value: null }, uCtl1: { value: null }, uCtl2: { value: null }, uWind: { value: 1 }, uGlow: { value: 1 } };
/** Farbe des Wolkenmeers unter der Insel und des Schluchtgrunds. Fels blendet unten in dieselbe Farbe, damit keine harte Schnittkante entsteht. */
export const SEA = `
  float bank(vec2 p, float s){ vec2 t = vec2(uTime*.0042, uTime*.0027)*s; vec2 w = texture2D(uNoise, p*.006*s + t*.7).rb - .5; float a = texture2D(uNoise, p*.011*s + w*.16 + t).r, b = texture2D(uNoise, p*.027*s - w*.14 - t*1.6).r, c = texture2D(uNoise, p*.041*s + w*.25 + t*2.4).g; return a*.56 + b*.34 + c*.10; }
  vec3 skySea(vec2 p){ float f = bank(p,1.), g = bank(p*1.7+40.,1.), d = smoothstep(.25,.82,f), e = smoothstep(.40,.80,g); vec3 sky = mix(vec3(.060,.085,.130), vec3(.26,.31,.38), d); sky = mix(sky, vec3(.50,.50,.49), e*d*.65); float far = smoothstep(85.,190.,max(abs(p.x),abs(p.y))); return mix(sky, vec3(.34,.40,.48), far*.6); }
  // Schluchtgrund: dunkles Petrol in der Tiefe, darüber hellere Nebelbahnen, die um den Pfeiler ziehen. deep = Punkt der tieferen Lage (Blickversatz)
  vec3 gorge(vec2 p, vec2 deep){ float r = length(p), f = bank(p*1.5,1.), g = bank(deep*1.1+17.,1.); vec2 dir = p/max(r,.01); vec2 sw = vec2(-dir.y,dir.x); float st = texture2D(uNoise, p*.016 + sw*.05 + dir*uTime*.0022).r*.6 + texture2D(uNoise, p*.047 - sw*.08 - uTime*.0031).g*.4;
    float low = smoothstep(.30,.80,g), veil = smoothstep(.44,.78, f*.6 + st*.4), wall = smoothstep(26.,41.,r); vec3 c = mix(vec3(.018,.050,.066), vec3(.034,.104,.130), low); c += vec3(.018,.066,.082)*low*low*(1.-wall*.7); c = mix(c, vec3(.120,.225,.265), veil*.66*(1.-.35*wall)); c = mix(c, vec3(.26,.36,.40), smoothstep(.60,.90,f*.5+st*.5)*.50); return c * mix(1., .72, wall); }
  vec3 seaColor(vec2 p, vec2 deep){ float r = length(p), in_ = 1.-smoothstep(38.,50.,r); vec3 c = vec3(0.); if (in_ < 1.) c = skySea(p); if (in_ > 0.) c = mix(c, gorge(p, deep), in_); return c; }`;
const PARS = `
  uniform mediump sampler2DArray uGC, uGN, uPC, uPN; uniform sampler2D uNoise, uCtl1, uCtl2; uniform float uTime, uGlow;
  varying vec3 vW; varying vec3 vWN; varying vec4 vCol; varying vec4 vMat; varying vec3 vTint;
  vec3 fwUnpack(vec3 t){ vec2 n = t.xy*2.-1.; return vec3(n, sqrt(max(1.-dot(n,n), .05))); }
  float gAO = 1.;
  // Licht der Manaquelle auf die Umgebung
  vec3 fountain(vec3 p, vec3 n){ vec3 l = vec3(0.,1.9,0.) - p; float d2 = dot(l,l); return vec3(.16,.62,1.25) * (max(dot(n, l)*inversesqrt(d2),0.)*.85+.15) * 9. / (d2+5.) * (1.-smoothstep(60.,330.,d2)) * uGlow; }`;
const VERT = `
  attribute vec4 aCol; attribute vec4 aMat; varying vec3 vW; varying vec3 vWN; varying vec4 vCol; varying vec4 vMat; varying vec3 vTint; uniform float uTime, uWind;`;
const VERT2 = `
  { vec4 w_ = vec4(transformed,1.); vec3 n_ = objectNormal; vTint = vec3(1.);
  #ifdef USE_INSTANCING
    w_ = instanceMatrix * w_; n_ = mat3(instanceMatrix) * n_;
  #endif
  #ifdef USE_INSTANCING_COLOR
    vTint = instanceColor.rgb;
  #endif
    w_ = modelMatrix * w_; vW = w_.xyz; vWN = normalize(mat3(modelMatrix) * n_); vCol = vec4(aCol.rgb*(255./128.), aCol.a); vMat = aMat; }`;
function make(params, body, { defines = {}, vert = '', normal = '', uv = false, after = '', sea = false } = {}) {
  const m = new THREE.MeshStandardMaterial(params); m.defines = { ...m.defines, ...defines }; const key = body.length + '|' + normal.length + '|' + vert.length + JSON.stringify(defines) + (sea ? 'S' : '');
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, shared);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + (uv ? 'varying vec2 vT;' : '')).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vert).replace('#include <project_vertex>', VERT2 + (uv ? 'vT = uv;' : '') + '\n#include <project_vertex>');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nprecision mediump sampler2DArray;\n' + PARS + (uv ? 'varying vec2 vT;' : '') + 'vec3 gN; float gR, gM; vec3 gE;')
      .replace('#include <map_fragment>', 'gN = normalize(vWN); gR = .85; gM = 0.; gE = vec3(0.);\n' + body).replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gM;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(gN, 0.)).xyz);' + normal)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += gE + diffuseColor.rgb * fountain(vW, gN);')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= gAO; reflectedLight.indirectSpecular *= gAO*gAO; { float cl_ = mix(.70, 1., smoothstep(.28, .56, texture2D(uNoise, vW.xz*.0046 + vec2(uTime*.0011, uTime*.0006)).r)); reflectedLight.directDiffuse *= mix(.45, 1., gAO)*cl_; reflectedLight.directSpecular *= mix(.35, 1., gAO)*cl_; }' + after);
    if (sea) s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n#define FW_SEA').replace('vec3 gN; float gR', SEA + 'vec3 gN; float gR').replace('#include <fog_fragment>', THREE.ShaderChunk.fog_fragment.replace(/vec3\( ?0\.15,\s*0\.205,\s*0\.285 ?\)/, 'mix(vec3(.030,.074,.094), vec3(.15,.205,.285), smoothstep(46.,56.,length(vW.xz)))') + `
      if (vW.y < -5.) { float up_ = vW.y + (texture2D(uNoise, vW.xz*.022 + uTime*.003).r - .5)*9.; float k_ = smoothstep(-6.5, -17., up_); k_ = max(k_, smoothstep(-13.5, -19.5, vW.y)); if (k_ > .002) { vec3 v_ = normalize(vW - cameraPosition); gl_FragColor.rgb = mix(gl_FragColor.rgb, seaColor(vW.xz, vW.xz + v_.xz/max(-v_.y,.25)*9.), k_); } }`);
  };
  m.customProgramCacheKey = () => key; return m;
}
// Bauteile: Lage je Eckpunkt, Kacheln über uv
export const propMaterial = () => make({}, `
  { float L = floor(vMat.x + .5); vec3 q = vec3(vT, L); vec3 c = texture(uPC, q).rgb; vec3 t = texture(uPN, q).rgb; vec3 n = fwUnpack(t); vec3 N = gN;
    vec3 dpx = dFdx(vW), dpy = dFdy(vW); vec2 dux = dFdx(vT), duy = dFdy(vT); vec3 p2 = cross(dpy, N), p1 = cross(N, dpx); vec3 T = p2*dux.x + p1*duy.x, B = p2*dux.y + p1*duy.y; float im = inversesqrt(max(max(dot(T,T), dot(B,B)), 1e-20)); 
    gN = normalize(T*im*n.x*1.15 + B*im*n.y*1.15 + N*n.z); gAO = vCol.a;
    vec3 a = c * vCol.rgb * vTint; float stone = step(L, 1.5) + step(5.5, L); vec4 ns = texture2D(uNoise, vW.xz*.043 + vW.y*.05), nb = texture2D(uNoise, vW.xz*.21);
    a *= mix(1., .74 + .52*ns.r, stone*.8); a *= mix(1., .85+.3*t.b, stone);
    float up = smoothstep(.45,.95,N.y), east = smoothstep(-6.,18., vW.x + (ns.g-.5)*22.);
    float moss = stone * step(L,1.5) * smoothstep(.56,.86, ns.g*.62 + nb.g*.32 + (1.-gAO)*.38 + up*.10 - t.b*.10) * (1. - .85*east*step(17.5,length(vW.xz))); a = mix(a, vec3(.060,.075,.022)*(.6+nb.r), moss*.72);
    a *= mix(vec3(1.), vec3(1.08,.88,.77), east * stone * smoothstep(46.,49.,length(vW.xz)) * .55);
    if (L > 5.5) { float w = smoothstep(.35,.8, texture2D(uNoise, vW.xz*.017).r); a *= mix(vec3(.90,.93,.98), vec3(1.08,1.02,.92), w); }
    gM = vMat.z/255. * (L==3. ? smoothstep(.1,.45,c.r) : 0.); gR = L==3. ? mix(.62,.34,smoothstep(.25,.6,c.g)) : L==2. ? .78 : L==4. ? .95 : mix(.92,.70,t.b*(1.-moss));
    gE = vMat.y > 1. ? (vCol.rgb * vTint) * (vMat.y/255.) * 1.9 * (.86+.14*sin(uTime*7.+vW.x*3.)*sin(uTime*4.3+vW.z*5.)) : vec3(0.); if (vMat.y > 1.) a = vec3(.02);
    diffuseColor.rgb = a; }`, { uv: true });
// Fels: drei Projektionen, Moos auf Absätzen, Osten rot
export const rockMaterial = (inst = false) => make({}, `
  { vec3 N = gN; vec3 fN = normalize(cross(dFdx(vW), dFdy(vW))); N = normalize(mix(N, fN, ${inst ? '.15' : '.55'})); vec3 bw = pow(abs(N), vec3(5.)); bw /= bw.x+bw.y+bw.z; vec3 p = vW/5.; vec3 c = vec3(0.), n = vec3(0.); float h = 0.;
    if (bw.x > .02) { vec3 t = texture(uGN, vec3(p.zy*vec2(1.,-1.), 5.)).rgb; vec3 u = fwUnpack(t); n += vec3(0., -u.y, u.x)*bw.x; h += t.b*bw.x; c += texture(uGC, vec3(p.zy*vec2(1.,-1.), 5.)).rgb*bw.x; }
    if (bw.y > .02) { vec3 t = texture(uGN, vec3(p.xz, 5.)).rgb; vec3 u = fwUnpack(t); n += vec3(u.x, 0., u.y)*bw.y; h += t.b*bw.y; c += texture(uGC, vec3(p.xz, 5.)).rgb*bw.y; }
    if (bw.z > .02) { vec3 t = texture(uGN, vec3(p.xy*vec2(1.,-1.), 5.)).rgb; vec3 u = fwUnpack(t); n += vec3(u.x, -u.y, 0.)*bw.z; h += t.b*bw.z; c += texture(uGC, vec3(p.xy*vec2(1.,-1.), 5.)).rgb*bw.z; }
    ${inst ? '' : `{ vec3 q_ = vW/17.; vec3 a_ = bw.x > max(bw.y,bw.z) ? vec3(q_.z,-q_.y,5.) : bw.z > bw.y ? vec3(q_.x,-q_.y,5.) : vec3(q_.x,q_.z,5.); vec3 t = texture(uGN, a_).rgb; vec2 u = fwUnpack(t).xy; n += (bw.x > max(bw.y,bw.z) ? vec3(0.,-u.y,u.x) : bw.z > bw.y ? vec3(u.x,-u.y,0.) : vec3(u.x,0.,u.y))*.8; h = mix(h, t.b, .45); }`} gN = normalize(N + n*1.05); gAO = ${inst ? 'mix(.50, 1., vCol.a) * mix(.75, 1., smoothstep(.12,.5,h))' : 'vCol.a * mix(.45, 1., smoothstep(.12,.5,h))'}; vec4 ns = texture2D(uNoise, vW.xz*.031 + vW.y*.021), nb = texture2D(uNoise, vW.xz*.19 + vW.y*.13);
    float l = dot(c, vec3(.33)); vec3 a = mix(vec3(l), c, .6) * vCol.rgb * vTint;
  #ifndef INST
    float east = smoothstep(-9.,11., vW.x + 5.*sin(vW.z*.11) + (ns.g-.5)*16.) * smoothstep(20.,40.,length(vW.xz)); a *= mix(vec3(.74,.77,.80), vec3(.80,.52,.42), east); 
    float str = .5+.5*sin(vW.y*2.1 + ns.r*7. + vW.x*.07); a *= .70 + .42*str*str;
  #else
    float east = 1.-smoothstep(.55,.75, vTint.b/max(vTint.r,.01));
  #endif
    a *= ${inst ? '.70 + .55*h' : '.45 + .95*h'}; float up = smoothstep(.12,.72, N.y + (nb.g-.5)*.7 + (h-.5)*.3); float moss = up * smoothstep(.30,.62, ns.g*.6+nb.r*.4) * (1.-.55*east) * smoothstep(-19.,-3.,vW.y);
    vec3 mc = mix(vec3(.050,.066,.018), vec3(.115,.132,.044), nb.b*.6+h*.5); mc = mix(mc, vec3(.150,.105,.052)*(.6+.6*h), east*.8); a = mix(a, mc, moss*.88); gR = mix(.93,.74,h*(1.-moss));
    diffuseColor.rgb = a; }`, { defines: inst ? { INST: 1 } : {}, sea: !inst });
// Boden
export const groundMaterial = () => make({}, `
  { vec2 P = vW.xz; vec3 N = gN; vec2 cu = P/170.+.5; vec3 k1 = texture2D(uCtl1, cu).rgb, k2 = texture2D(uCtl2, cu).rgb; vec4 n0 = texture2D(uNoise, P*.0113), n1 = texture2D(uNoise, P*.047+.3), n2 = texture2D(uNoise, P*.19+.7);
    vec3 c = vec3(0.), n = vec3(0.,0.,1.); float h = .4, r = .92; vec2 dx = dFdx(P), dy = dFdy(P);
    #define SMP(s,L,o) vec3 C, M; { vec2 q = P/s+o; C = textureGrad(uGC, vec3(q,L), dx/s, dy/s).rgb; M = textureGrad(uGN, vec3(q,L), dx/s, dy/s).rgb; }
    #define ALT(s,L,f) { mat2 R_ = mat2(.8,-.6,.6,.8); vec2 q = R_*P/s; vec3 c2 = textureGrad(uGC, vec3(q,L), R_*dx/s, R_*dy/s).rgb, m2 = textureGrad(uGN, vec3(q,L), R_*dx/s, R_*dy/s).rgb; float w_ = smoothstep(.4,.6, f + (m2.b-M.b)*.35); C = mix(C, c2, w_); vec2 n_ = (m2.xy*2.-1.)*R_; M = mix(M, vec3(n_*.5+.5, m2.b), w_); }
    #define LAY(m,rr) { float wb = (m) + M.b*.55, wa = 1.-(m) + h*.55, t_ = max(wa,wb)-.16; wa = max(wa-t_,0.); wb = max(wb-t_,0.)*smoothstep(0.,.06,m); float w_ = wb/(wa+wb+1e-5); c = mix(c, C, w_); vec3 u_ = fwUnpack(M); n = mix(n, u_, w_); h = mix(h, M.b, w_); r = mix(r, rr, w_); }
    float v_ = texture2D(uNoise, P*.0083+.4).r + (n2.g-.5)*.05, z_ = smoothstep(.485,.515,v_);  k1.r *= 1. - .75*pow(1.-abs(z_*2.-1.),2.);
    float solid = max(k1.r, k1.g);
    if (solid < .97) {
      if (k2.r < .97) { SMP(7.,3.,0.) ALT(8.3,3.,n1.r) float y = smoothstep(.35,.75,n1.g*.6+n0.r*.5); C *= mix(vec3(.80,.86,.78), vec3(1.16,1.04,.86), y); { float ro_ = smoothstep(4.,22.,P.x); C = mix(C, dot(C,vec3(.3,.6,.1))*vec3(1.42,1.0,.58), ro_*.9); } c = C; n = fwUnpack(M); h = M.b; }
      if (k2.r > .01) { SMP(11.,4.,0.) ALT(13.7,4.,n1.g) float l_ = dot(C,vec3(.3,.5,.2)); C = mix(vec3(l_), C, .74) * mix(vec3(.80,.78,.80), vec3(1.10,1.02,.94), n0.g); LAY(k2.r,.9) }
      if (k1.b > .01) { SMP(9.,2.,0.) ALT(10.9,2.,n1.b) C *= mix(vec3(.92,.94,.96), vec3(1.06,.86,.72), k2.r*.8) * (.86+.3*n0.b); LAY(k1.b*.94,.93) }
      if (k2.g > .01) { SMP(4.2,5.,0.) C *= mix(vec3(.74,.75,.74), vec3(.86,.60,.48), k2.r); LAY(k2.g,.88) } }
    float eg = smoothstep(-9.,12., P.x + (n1.g-.5)*14.);
    if (k1.g > .01) { SMP(5.,1.,0.) C *= mix(vec3(.94,.96,1.), vec3(1.02,.86,.74), eg) * (.80+.36*n1.r); LAY(k1.g, mix(.92,.72,M.b)) }
    if (k1.r > .01) { SMP(10.,0.,0.) { mat2 R_ = mat2(.34,-.94,.94,.34); vec2 q = R_*P/11.3+.37; vec3 c2 = textureGrad(uGC, vec3(q,0.), R_*dx/11.3, R_*dy/11.3).rgb, m2 = textureGrad(uGN, vec3(q,0.), R_*dx/11.3, R_*dy/11.3).rgb; C = mix(C,c2,z_); vec2 n_ = (m2.xy*2.-1.)*R_; M = mix(M, vec3(n_*.5+.5,m2.b), z_); } C *= mix(vec3(.90,.95,1.02), vec3(1.0,.80,.68), eg) * (.82+.36*n1.b); LAY(k1.r, mix(.92,.70,M.b)) }
    { float jo = smoothstep(.40,.12,h) * solid * smoothstep(.40,.66, n1.r*.55 + n0.g*.45), dry = smoothstep(0.,14., P.x + (n0.b-.5)*20.); vec3 mo = mix(vec3(.074,.092,.032), vec3(.125,.098,.056), dry)*(.7+.7*n2.g); c = mix(c, mo, jo*.62);
      float film = smoothstep(.60,.80, n0.b*.5 + n1.g*.5) * solid * .34; c = mix(c, mo*1.25, film); r = mix(r, .95, max(jo,film));
      c *= mix(vec3(.93,.98,1.04), vec3(1.07,1.0,.90), smoothstep(.3,.7,n0.b)); }
    c *= (.76 + .48*n0.r) * (.90+.20*n2.r); gAO = mix(.28,1.,k2.b) * mix(.72,1.,smoothstep(.0,.35,h)); float l0 = dot(c,vec3(.3,.55,.15)); c = mix(vec3(l0), c, .92);
    vec3 T = normalize(cross(vec3(0.,0.,1.), N)), B = cross(N, T); T = normalize(vec3(1.,0.,0.) - N*N.x); B = normalize(vec3(0.,0.,1.) - N*N.z); gN = normalize(T*n.x*1.1 + B*n.y*1.1 + N*n.z); gR = r; diffuseColor.rgb = c * 1.10; }`);
// Laub: Karten mit runden Normalen, durchscheinend
export const leafMaterial = map => {
  const m = make({ map, alphaTest: .42, side: THREE.DoubleSide }, `
  { vec4 t = texture2D(map, vMapUv); vec2 d = fwidth(vMapUv)*1024.; float lod = max(0., log2(max(d.x,d.y))); t.a *= 1.+lod*.28; t.a = clamp((t.a-.42)/max(fwidth(t.a),.08)+.5, 0., 1.); gAO = vCol.a; float dry = texture2D(uNoise, vW.xz*.05).g;
    diffuseColor = vec4(t.rgb * vTint * mix(vec3(.80,.96,.80), vec3(1.14,1.05,.76), dry) * mix(.42,1.16,gAO), t.a); gN = normalize(vWN); gR = .78; }`, { defines: { FW_WRAP: '0.55', LEAF: 1 }, vert: `
    { float wp = 0., wq = 0.; vec3 o = vec3(0.);
    #ifdef USE_INSTANCING
      o = instanceMatrix[3].xyz;
    #endif
      float a = aMat.w/255.; wp = sin(uTime*1.25 + o.x*.35 + o.z*.27) + .5*sin(uTime*2.3 + o.x + position.y); wq = sin(uTime*3.7 + position.x*3.1 + position.z*2.7 + o.z); transformed.x += (wp*.10 + wq*.028)*a*uWind; transformed.z += (wp*.05 - wq*.03)*a*uWind; transformed.y += wq*.02*a*uWind; }`,
    after: 'reflectedLight.directDiffuse += diffuseColor.rgb * vec3(.26,.23,.05) * gAO * .6;' });
  return m;
};
export const clothMaterial = map => make({ map, side: THREE.DoubleSide }, `
  { vec4 t = texture2D(map, vMapUv); vec3 w = texture(uPC, vec3(vMapUv*vec2(1.,1.9), 4.)).rgb; vec3 a = mix(vTint, vec3(.62,.50,.27), t.g); a = mix(a, vec3(.70,.68,.62), t.r); diffuseColor.rgb = a * w * 1.9 * mix(.6,1.,(1.-smoothstep(.25,1.,vMapUv.y))); if (t.b < .5) discard; gN = normalize(vWN) * (gl_FrontFacing ? 1. : -1.); gR = .92; gAO = .85; }`, { defines: { FW_WRAP: '0.35' }, vert: `
    { vec3 o = vec3(0.);
    #ifdef USE_INSTANCING
      o = instanceMatrix[3].xyz;
    #endif
      float a = aMat.w/255., w = uTime*2.1 + o.x*.7 + o.z; float s = sin(w + position.y*2.3 + position.x*1.5)*.13 + sin(w*1.7 + position.y*4.1)*.05; transformed.z += (s + .10)*a*uWind; transformed.x += sin(w*.8)*.05*a*uWind; objectNormal.x += cos(w + position.x*1.5 + position.y*2.3)*.35*a; objectNormal.y += cos(w + position.y*2.3)*.3*a; transformedNormal = normalMatrix * mat3(
    #ifdef USE_INSTANCING
      instanceMatrix
    #else
      1.
    #endif
      ) * objectNormal; }` });
