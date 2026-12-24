// Die Riesenwelle, das Wasser über der Arena und die Wasserfälle beim Ablaufen.
import * as THREE from 'three';
import { uni, KOPF, FORM, STOFF, BODEN } from './glsl.js';
const stoff = (o, extra = {}) => new THREE.ShaderMaterial({ uniforms: uni, side: THREE.DoubleSide, ...extra, ...o });
const fertig = (g, m, name, ordnung) => { const o = new THREE.Mesh(g, m); o.name = 'flut:' + name; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = ordnung; return o; };
const netz = (nx, nz, f) => { const p = new Float32Array((nx + 1) * (nz + 1) * 3), ix = new Uint32Array(nx * nz * 6); let k = 0; for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const [x, y, z] = f(i / nx, j / nz); p[k++] = x; p[k++] = y; p[k++] = z; } k = 0; const w = nx + 1; for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * w + i; ix[k++] = a; ix[k++] = a + w; ix[k++] = a + 1; ix[k++] = a + 1; ix[k++] = a + w; ix[k++] = a + w + 1; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g; };

export function createWelle(fein) {
  const g = netz(fein ? 340 : 180, fein ? 150 : 90, (u, v) => { const s = u * 2 - 1; return [Math.sign(s) * (Math.abs(s) * 150 + Math.pow(Math.abs(s), 4) * 750), v < .15 ? v * 1.6 : v < .7 ? .24 + (v - .15) / .55 * .54 : .78 + (v - .7) / .3 * .22, 0]; });
  const m = stoff({
    vertexShader: `${KOPF} ${FORM} varying vec3 P,N; varying vec3 q; varying float k; void main(){ float s,a,b; vec3 p=welle(position.x,position.y,s), dx=welle(position.x+1.1,position.y,a)-p, dv=welle(position.x,position.y+.006,b)-p; P=p; N=normalize(cross(dv,dx)); q=vec3(position.x,s,position.y); k=bricht(position.x); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `${KOPF} ${STOFF} varying vec3 P,N; varying vec3 q; varying float k;
    void main(){ vec3 V=normalize(cameraPosition-P), n=normalize(N); float v=q.z, vorn=smoothstep(.46,.60,v); bool innen=!gl_FrontFacing; if(innen) n=-n;
      // zwei Lagen Wellen: auf der Wand steigen sie, hinten laufen sie mit
      float hoch=vorn; vec2 u=vec2(q.x,q.y); vec4 a=texture2D(uN,u*vec2(.031,.011)-vec2(0.,uT*.075)), b=texture2D(uN,u*vec2(.083,.037)-vec2(.02*uT,uT*.17)), c=texture2D(uN,u*vec2(.21,.13)-vec2(0.,uT*.3)); float d=distance(P,cameraPosition), nah=exp(-d*.012);
      vec2 g=(a.rg-.5)*1.1+(b.rg-.5)*.9+(c.rg-.5)*.7*nah; vec3 tx=normalize(cross(vec3(0.,1.,0.),n)+vec3(1e-3,0.,0.)), ty=cross(n,tx); n=normalize(n+(tx*g.x-ty*g.y)*(1.15+1.1*smoothstep(.41,.52,v)*(1.-smoothstep(.62,.70,v))));
      // Schaum: Kamm, Fahnen die Wand hinab, brodelnder Fuß, Netz auf dem Rücken
      vec2 sch=vec2(q.x+q.y*.22*sin(q.x*.021+1.),q.y); float fahne=texture2D(uN,vec2(sch.x*.015,sch.y*.0052-uT*.03)).a*.62+texture2D(uN,vec2(sch.x*.047+.3,sch.y*.011-uT*.06)).a*.38, ader=texture2D(uN,sch*vec2(.026,.0125)-vec2(0.,uT*.055)).b, netz=texture2D(uN,u*vec2(.045,.018)-vec2(0.,uT*.075)).b, netz2=texture2D(uN,u*vec2(.13,.06)-vec2(0.,uT*.17)).b;
      float kamm=smoothstep(.41,.52,v)*(1.-smoothstep(.56,.66,v)), wand=smoothstep(.56,.62,v)*(1.-smoothstep(.62,.93,v)), fuss=smoothstep(.79,.92,v), rueck=1.-smoothstep(.3,.5,v);
      // Kamm: glattes Wasser, das sich zur Kante hin in Schaumstreifen auflöst; sie laufen mit der Strömung über die Lippe
      vec2 ku=vec2(q.x+q.y*.10+1.9*b.a+4.*a.a,q.y); float zug=texture2D(uN,vec2(ku.x*.083,ku.y*.0026-uT*.036)).a*.5+texture2D(uN,vec2(ku.x*.27+.4,ku.y*.0070-uT*.09)).a*.5, kante=smoothstep(.43,.60,v), fz=texture2D(uN,vec2(ku.x*.62+.1,ku.y*.017-uT*.20)).a, streif=smoothstep(mix(.44,.33,kante),mix(.70,.64,kante),zug*.80+fz*.20);
      float F=kamm*.8+wand*(smoothstep(.42,.66,fahne+.10*k)*1.1+.38*ader*smoothstep(.30,.55,fahne))+fuss*1.35+rueck*.22; F=max(F,fuss*fuss*1.3); F=smoothstep(.30,.95,F*(.50+.95*netz)+F*F*.38+.22*F*netz2); F=clamp(F,0.,1.); F=mix(F,clamp(.06+.72*streif*smoothstep(.28,.60,a.a*.6+fahne*.4+.22*kante)+.14*kante*fz,0.,1.),kamm);
      float hohl=smoothstep(.612,.68,v)*(1.-smoothstep(.80,.90,v))*k, duenn=smoothstep(1.,0.,abs(v-.565+.12*(fahne-.5))*mix(5.2,6.5,k))*(.35+.65*a.a)*(1.-.4*fuss), S=vorn*.85*(1.-kamm*.6); float mu=mix(.75,a.a*.55+b.a*.5+c.a*.25*nah,.9); mu=mix(mu,smoothstep(.36,.80,mu*.7+c.a*.32)*1.45,fuss); mu=mix(mu,.20+.66*streif*(.5+fz),kamm); duenn*=1.-.5*kamm; S*=1.-.55*fuss;
      vec3 n2; float F2,mu2,D2; offen(P,normalize(N),0.,n2,F2,mu2,D2); float flach=1.-smoothstep(.20,.42,v); n=normalize(mix(n,n2,flach)); F=mix(F,F2,flach); mu=mix(mu,mu2,flach);
      vec3 o=wasser(P,n,V,F,duenn*(innen?1.:.8)+.10*vorn*a.a,S,mu); o*=mix(1.,.74+.26*smoothstep(4.,30.,P.y)+.35*fuss,vorn)*(1.-.72*hohl); gl_FragColor=vec4(dunst(o,P,.0000085),1.); }` });
  const o = fertig(g, m, 'welle', -19); o.add(createStraehnen(fein)); return o; // zuerst gezeichnet: sie verdeckt fast alles dahinter
}

export function createFlaeche(fein) {
  const n = fein ? 230 : 130, w = s => Math.sign(s) * (Math.abs(s) * 105 + Math.pow(Math.abs(s), 3) * 330), g = netz(n, n, (u, v) => [w(u * 2 - 1), 0, w(v * 2 - 1)]);
  // Tiefes Wasser deckt voll: eigenes Netz, vor allem anderen gezeichnet, damit die Arena darunter nicht umsonst gerechnet wird. Nur der flache Rand bleibt durchsichtig.
  const bau = tief => stoff({ transparent: !tief,
    vertexShader: `${KOPF} ${FORM} ${BODEN} varying vec3 P,N; varying float t; void main(){ vec2 w=position.xz; float e=1.2, y=see(w); N=normalize(vec3(y-see(w+vec2(e,0.)),e,y-see(w+vec2(0.,e)))); float b=length(w)<46.?-40.:hoehe(w); if(max(abs(w.x),abs(w.y))>92.) b=-60.; t=y-b; y=max(y,b+.05); P=vec3(w.x,y,w.y); gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`,
    fragmentShader: `${KOPF} ${STOFF} varying vec3 P,N; varying float t;
    void main(){ if(P.z>uFront-112.) discard; float r=length(P.xz); if(${tief ? 't<.55' : 't<-.35||t>=.55'}) discard; vec3 n,V=normalize(cameraPosition-P); float F,mu,D, ab=texture2D(uAbst,P.xz/220.+.5).r*8., hin=max(abs(P.x),abs(P.z))<110.?1.-smoothstep(.2,5.5,ab):0., rand=1.-smoothstep(0.,1.1,t);
      hin*=1.-smoothstep(uFront-138.,uFront-113.,P.z); offen(P,N,hin*.9+rand*.8+uFluss*(.45*smoothstep(7.,0.,abs(r-44.))+.45*smoothstep(7.,0.,abs(r-17.))),n,F,mu,D); vec3 o=wasser(P,n,V,F,D,0.,mu); float al=${tief ? '1.' : 'max(smoothstep(-.35,.55,t),0.)'}; gl_FragColor=vec4(dunst(o,P,.0000085),al); }` });
  const o = fertig(g, bau(false), 'flaeche', 3); o.add(fertig(g, bau(true), 'flaeche-tief', -18)); return o;
}

/** Was über die Lippe fällt: zwei Lagen Wasser, die im freien Fall zu Strähnen reißen. Das Muster hängt an der Zeit des Ablösens, darum dehnt es sich von selbst, je schneller es fällt. */
function createStraehnen(fein) {
  const nx = fein ? 420 : 200, a = netz(nx, 14, (u, v) => { const s = u * 2 - 1; return [s * 70 + s * s * s * 70, v, 0]; }), n = a.attributes.position.count, p = new Float32Array(n * 6), ix = a.index.array, j = new Uint32Array(ix.length * 2); p.set(a.attributes.position.array); p.set(a.attributes.position.array, n * 3); for (let i = 0; i < n; i++) p[(n + i) * 3 + 2] = 1; j.set(ix); for (let i = 0; i < ix.length; i++) j[ix.length + i] = ix[i] + n;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(j, 1)); a.dispose();
  const m = stoff({ transparent: true, depthWrite: false,
    vertexShader: `${KOPF} ${FORM} varying vec3 P; varying vec4 q; void main(){ float x=position.x, L=position.z, k=bricht(x), T=position.y*(1.75+.35*L), e=uT-T, sl; vec3 p=welle(x,mix(.604,.585,L),sl); float w=rau(vec2(x*.021+L*.37,e*.09)), w2=rau(vec2(x*.083+L*.21,e*.21)); p.z+=(2.5+7.5*w+2.*L)*T*k+(w2-.5)*2.6*T; p.x+=(w2-.5)*2.2*T; p.y-=.6*T+6.2*T*T*(.8+.4*w); P=p; q=vec4(x,e,T,k+L*2.); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `${KOPF} ${STOFF} varying vec3 P; varying vec4 q; void main(){ float L=step(1.9999,q.w), k=q.w-L*2., T=q.z; if(k<.12) discard;
      vec2 u=vec2(q.x+L*31.,q.y); vec4 a=texture2D(uN,u*vec2(.047,.085)), b=texture2D(uN,u*vec2(.151,.19)+.3), c=texture2D(uN,u*vec2(.43,.40)+.7); float d=a.a*.40+b.a*.36+c.a*.24, lo=mix(.34,.59,smoothstep(0.,1.5,T))+.10*L+.16*(1.-smoothstep(.12,.55,k)), al=smoothstep(lo,lo+.10,d)*smoothstep(0.,.14,T)*(1.-smoothstep(1.25,1.75,T)); if(al<.01) discard;
      float dick=smoothstep(lo,lo+.22,d); vec3 n=normalize(vec3((a.r-.5)*2.4+(b.r-.5)*1.8,.35,1.)), V=normalize(cameraPosition-P); vec3 o=wasser(P,n,V,mix(.55,.95,smoothstep(.1,.8,T))*(.55+.45*c.a+.3*b.b),.75*(1.-.6*dick),.45,.25+.9*c.a*(.4+.6*dick)); gl_FragColor=vec4(dunst(o,P,.0000085),al*mix(.95,.70,L)); }` });
  return fertig(g, m, 'straehnen', 3);
}

/** Wasserfälle an beiden Rändern der Schlucht: v 0 = Kante, 1 = unten */
export function createFaelle(fein) {
  const n = fein ? 220 : 120, g = netz(n, 14, (u, v) => [u * Math.PI * 2, v, 0]), g2 = netz(n >> 1, 14, (u, v) => [u * Math.PI * 2, v, 1]);
  const m = stoff({ transparent: true, depthWrite: false,
    vertexShader: `${KOPF} varying vec3 P; varying vec2 q; varying float ob; float rau(vec2 p){ return textureLod(uN,p,0.).a; } void main(){ float w=position.x, r=position.z>.5?16.1:44.9, s=position.z>.5?1.:-1., v=position.y, n=rau(vec2(w*.3183*floor(r*.12+1.),.2)); r+=s*(.25+2.1*sqrt(v)*(.5+n)); float y=mix(.12,min(uPegel,-.4),v); P=vec3(cos(w)*r,y,sin(w)*r); q=vec2(w*r,-y); ob=n; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`,
    fragmentShader: `${KOPF} ${STOFF} varying vec3 P; varying vec2 q; varying float ob; void main(){ float a=texture2D(uN,vec2(q.x*.06,q.y*.012-uT*.34)).a, b=texture2D(uN,vec2(q.x*.21,q.y*.035-uT*.62)).a, m=smoothstep(.30,.62,ob+uFluss*.34)*uFluss, d=smoothstep(.40,.72,a*.6+b*.55)*m; if(d<.01) discard; vec3 o=uSchaum*(uSonne*.55+uHor*.5)*(.45+.8*b); gl_FragColor=vec4(mix(uTruebe*.4,o,smoothstep(.45,.75,a*.5+b*.55)),d*.92*smoothstep(0.,.05,q.y+.05)); }` });
  const o = fertig(g, m, 'fall-aussen', 4); o.add(fertig(g2, m, 'fall-innen', 4)); return o;
}

/** Blitz hinter der Welle: ein Bild mit gezacktem Ast, nur während des Schlags sichtbar */
export function createBlitz() {
  const m = stoff({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `${KOPF} uniform vec3 uBOrt; varying vec2 q; void main(){ q=position.xy; gl_Position=projectionMatrix*viewMatrix*vec4(uBOrt.x+q.x*55.,8.+(q.y*.5+.5)*140.,uBOrt.y,1.); }`,
    fragmentShader: `${KOPF} uniform vec3 uBOrt; varying vec2 q; float zack(float y,float s){ float o=0.,a=.5,f=2.3; for(int i=0;i<5;i++){ float z=y*f+s*7.3, j=floor(z); o+=(mix(h1(j+s),h1(j+1.+s),fract(z))-.5)*a; a*=.5; f*=2.1; } return o; }
    void main(){ float s=uBOrt.z, y=q.y, d=abs(q.x-zack(y,s)*.8), l=.0045/(d+.004)*.55+.05/(d+.10)*.22; float y0=.35, d2=abs(q.x-zack(y0,s)*.8-(y0-y)*.7-zack(y,s+3.)*.35); if(y<y0) l+=.0025/(d2+.004)*.5*smoothstep(-.7,y0,y); l*=smoothstep(1.,.8,abs(q.x))*smoothstep(1.,.85,y); gl_FragColor=vec4(vec3(.80,.90,1.)*l*uBlitz*1.6,1.); }` });
  return fertig(new THREE.PlaneGeometry(2, 2), m, 'blitz', 1);
}
