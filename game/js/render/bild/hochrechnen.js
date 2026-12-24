// Verringerte Auflösung auf die volle Leinwand rechnen, in einem Durchgang: kantentreues Vergrößern und begrenztes Schärfen
// nach dem Verfahren AMD FidelityFX Super Resolution 1 (EASU, MIT-Lizenz), für WebGL 2 neu geschrieben.
// Das Schärfen steckt im selben Durchgang (statt RCAS als zweitem): das spart einen Bildpuffer in voller Größe und fünf Bildzugriffe je Bildpunkt.
// Erwartet fertige Farben von 0 bis 1 (nach Tonkurve, sRGB-kodiert) und geglättete Kanten.
import * as THREE from 'three';
const VS = 'void main(){ gl_Position=vec4(position.xy,0.,1.); }';
const FS = `uniform sampler2D t; uniform vec2 k; uniform float scharf; uniform ivec2 g; vec3 h(ivec2 p){ return texelFetch(t,clamp(p,ivec2(0),g-1),0).rgb; } float L(vec3 c){ return c.g+.5*(c.r+c.b); }
  void satz(inout vec2 d,inout float l,float w,float a,float b,float c,float e,float f){ float x=e-b, y=f-a, u=clamp(abs(x)/max(max(abs(e-c),abs(c-b)),1e-5),0.,1.), v=clamp(abs(y)/max(max(abs(f-c),abs(c-a)),1e-5),0.,1.); d+=vec2(x,y)*w; l+=(u*u+v*v)*w; }
  void tap(inout vec4 s,vec2 o,vec2 d,vec2 n,float lob,float clp,vec3 c){ vec2 v=vec2(dot(o,d),dot(o,vec2(-d.y,d.x)))*n; float q=min(dot(v,v),clp), b=.4*q-1., a=lob*q-1.; b*=b; a*=a; float w=(1.5625*b-.5625)*a; s+=vec4(c*w,w); }
  float korn(){ return (fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.; }
  void main(){ vec2 p=gl_FragCoord.xy*k-.5, f=floor(p); ivec2 i=ivec2(f); p-=f;
    vec3 F=h(i),G=h(i+ivec2(1,0)),J=h(i+ivec2(0,1)),K=h(i+ivec2(1,1)), mn=min(min(F,G),min(J,K)), mx=max(max(F,G),max(J,K)), bi=mix(mix(F,G,p.x),mix(J,K,p.x),p.y);
    // völlig glatte Stellen: einfache Mischung reicht, acht Zugriffe gespart
    if(L(mx-mn)<.012){ gl_FragColor=vec4(bi+korn(),1.); return; }
    vec3 B=h(i+ivec2(0,-1)),C=h(i+ivec2(1,-1)),E=h(i+ivec2(-1,0)),H=h(i+ivec2(2,0)),I=h(i+ivec2(-1,1)),M=h(i+ivec2(2,1)),N=h(i+ivec2(0,2)),O=h(i+ivec2(1,2));
    float b=L(B),c=L(C),e=L(E),ff=L(F),gg=L(G),hh=L(H),ii=L(I),j=L(J),kk=L(K),m=L(M),n=L(N),o=L(O); vec2 d=vec2(0.); float l=0.;
    satz(d,l,(1.-p.x)*(1.-p.y),b,e,ff,gg,j); satz(d,l,p.x*(1.-p.y),c,ff,gg,hh,kk); satz(d,l,(1.-p.x)*p.y,ff,ii,j,kk,n); satz(d,l,p.x*p.y,gg,j,kk,m,o);
    float r=dot(d,d); d=r<3.05e-5?vec2(1.,0.):d/sqrt(r); l*=.5; l*=l; float st=1./max(abs(d.x),abs(d.y)); vec2 q=vec2(1.+(st-1.)*l,1.-.5*l); float lob=.5-.29*l, clp=1./lob; vec4 s=vec4(0.);
    tap(s,vec2(0,-1)-p,d,q,lob,clp,B); tap(s,vec2(1,-1)-p,d,q,lob,clp,C); tap(s,vec2(-1,0)-p,d,q,lob,clp,E); tap(s,-p,d,q,lob,clp,F); tap(s,vec2(1,0)-p,d,q,lob,clp,G); tap(s,vec2(2,0)-p,d,q,lob,clp,H);
    tap(s,vec2(-1,1)-p,d,q,lob,clp,I); tap(s,vec2(0,1)-p,d,q,lob,clp,J); tap(s,vec2(1,1)-p,d,q,lob,clp,K); tap(s,vec2(2,1)-p,d,q,lob,clp,M); tap(s,vec2(0,2)-p,d,q,lob,clp,N); tap(s,vec2(1,2)-p,d,q,lob,clp,O);
    vec3 a=clamp(s.rgb/s.w,mn,mx);
    // Schärfen: Abstand zum weichen Umfeld verstärken, höchstens bis zum äußeren Ring, damit kein Saum entsteht
    vec3 um=(B+C+E+H+I+M+N+O)*.0625+bi*.5, lo=min(mn,min(min(min(B,C),min(E,H)),min(min(I,M),min(N,O)))), hi=max(mx,max(max(max(B,C),max(E,H)),max(max(I,M),max(N,O))));
    gl_FragColor=vec4(clamp(a+(a-um)*scharf,lo,hi)+korn(),1.); }`;
export function createHochrechnen(R) {
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { t: { value: null }, k: { value: new THREE.Vector2() }, g: { value: new THREE.Vector2() }, scharf: { value: 0 } }, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat), s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false; s.add(q);
  const klein = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); let W = 4, H = 4, an = false;
  return {
    schaerfe: .5, stoff: mat,
    /** null = volle Auflösung, dann direkt auf die Leinwand zeichnen */
    get ziel() { return an ? klein : null; },
    /** w, h = gerechnete Auflösung, W, H = Leinwand */
    groesse(w, h, w2, h2, mw = w, mh = h) { W = w2; H = h2; an = w < W || h < H; klein.setSize(an ? mw : 4, an ? mh : 4); klein.viewport.set(0, 0, w, h); mat.uniforms.g.value.set(w, h); mat.uniforms.k.value.set(w / W, h / H); },
    zeige(ziel = null) { if (!an) return; const u = mat.uniforms; u.t.value = klein.texture; u.scharf.value = this.schaerfe; R.setRenderTarget(ziel); R.render(s, c); },
    dispose() { klein.dispose(); mat.dispose(); q.geometry.dispose(); } };
}
