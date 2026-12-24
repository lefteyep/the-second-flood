// Verringerte Auflösung auf die volle Leinwand rechnen: kantentreues Vergrößern und begrenztes Schärfen
// nach dem Verfahren AMD FidelityFX Super Resolution 1 (EASU und RCAS, MIT-Lizenz), hier für WebGL 2 neu geschrieben.
import * as THREE from 'three';
const VS = 'void main(){ gl_Position=vec4(position.xy,0.,1.); }';
const EASU = `uniform sampler2D t; uniform vec2 k; ivec2 g; vec3 h(ivec2 p){ return texelFetch(t,clamp(p,ivec2(0),g),0).rgb; } float L(vec3 c){ return c.g+.5*(c.r+c.b); }
  void satz(inout vec2 d,inout float l,float w,float a,float b,float c,float e,float f){ float x=e-b, y=f-a, u=clamp(abs(x)/max(max(abs(e-c),abs(c-b)),1e-5),0.,1.), v=clamp(abs(y)/max(max(abs(f-c),abs(c-a)),1e-5),0.,1.); d+=vec2(x,y)*w; l+=(u*u+v*v)*w; }
  void tap(inout vec4 s,vec2 o,vec2 d,vec2 n,float lob,float clp,vec3 c){ vec2 v=vec2(dot(o,d),dot(o,vec2(-d.y,d.x)))*n; float q=min(dot(v,v),clp), b=.4*q-1., a=lob*q-1.; b*=b; a*=a; float w=(1.5625*b-.5625)*a; s+=vec4(c*w,w); }
  void main(){ g=textureSize(t,0)-1; vec2 p=gl_FragCoord.xy*k-.5, f=floor(p); ivec2 i=ivec2(f); p-=f;
    vec3 B=h(i+ivec2(0,-1)),C=h(i+ivec2(1,-1)),E=h(i+ivec2(-1,0)),F=h(i),G=h(i+ivec2(1,0)),H=h(i+ivec2(2,0)),I=h(i+ivec2(-1,1)),J=h(i+ivec2(0,1)),K=h(i+ivec2(1,1)),M=h(i+ivec2(2,1)),N=h(i+ivec2(0,2)),O=h(i+ivec2(1,2));
    float b=L(B),c=L(C),e=L(E),ff=L(F),gg=L(G),hh=L(H),ii=L(I),j=L(J),kk=L(K),m=L(M),n=L(N),o=L(O); vec2 d=vec2(0.); float l=0.;
    satz(d,l,(1.-p.x)*(1.-p.y),b,e,ff,gg,j); satz(d,l,p.x*(1.-p.y),c,ff,gg,hh,kk); satz(d,l,(1.-p.x)*p.y,ff,ii,j,kk,n); satz(d,l,p.x*p.y,gg,j,kk,m,o);
    float r=dot(d,d); d=r<3.05e-5?vec2(1.,0.):d/sqrt(r); l*=.5; l*=l; float st=1./max(abs(d.x),abs(d.y)); vec2 q=vec2(1.+(st-1.)*l,1.-.5*l); float lob=.5-.29*l, clp=1./lob; vec4 s=vec4(0.);
    tap(s,vec2(0,-1)-p,d,q,lob,clp,B); tap(s,vec2(1,-1)-p,d,q,lob,clp,C); tap(s,vec2(-1,0)-p,d,q,lob,clp,E); tap(s,-p,d,q,lob,clp,F); tap(s,vec2(1,0)-p,d,q,lob,clp,G); tap(s,vec2(2,0)-p,d,q,lob,clp,H);
    tap(s,vec2(-1,1)-p,d,q,lob,clp,I); tap(s,vec2(0,1)-p,d,q,lob,clp,J); tap(s,vec2(1,1)-p,d,q,lob,clp,K); tap(s,vec2(2,1)-p,d,q,lob,clp,M); tap(s,vec2(0,2)-p,d,q,lob,clp,N); tap(s,vec2(1,2)-p,d,q,lob,clp,O);
    gl_FragColor=vec4(clamp(s.rgb/s.w,min(min(F,G),min(J,K)),max(max(F,G),max(J,K))),1.); }`;
const RCAS = `uniform sampler2D t; uniform float k; ivec2 g; vec3 h(ivec2 p){ return texelFetch(t,clamp(p,ivec2(0),g),0).rgb; }
  void main(){ g=textureSize(t,0)-1; ivec2 i=ivec2(gl_FragCoord.xy); vec3 b=h(i-ivec2(0,1)),d=h(i-ivec2(1,0)),e=h(i),f=h(i+ivec2(1,0)),n=h(i+ivec2(0,1)), mn=min(min(b,d),min(f,n)), mx=max(max(b,d),max(f,n));
    vec3 lo=min(mn,e)/max(4.*mx,vec3(1e-4)), hi=(1.-max(mx,e))/min(4.*mn-4.,vec3(-1e-4)), l=max(-lo,hi); float s=max(-.1875,min(max(l.r,max(l.g,l.b)),0.))*k;
    vec3 c=(s*(b+d+f+n)+e)/(4.*s+1.); c+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.; gl_FragColor=vec4(c,1.); }`;
export function createHochrechnen(R) {
  const mat = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending });
  const E = mat(EASU, { t: { value: null }, k: { value: new THREE.Vector2() } }), S = mat(RCAS, { t: { value: null }, k: { value: .7 } }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false; s.add(q);
  const o = { depthBuffer: false, generateMipmaps: false }, klein = new THREE.WebGLRenderTarget(4, 4, o), voll = new THREE.WebGLRenderTarget(4, 4, o); let W = 4, H = 4;
  const draw = (m, z) => { q.material = m; R.setRenderTarget(z); R.render(s, c); };
  return { ziel: klein, schaerfe: .7,
    /** w, h = gerechnete Auflösung, W, H = Leinwand */
    groesse(w, h, w2, h2) { klein.setSize(w, h); W = w2; H = h2; const g = w < W || h < H; voll.setSize(g ? W : 4, g ? H : 4); },
    zeige() { const g = klein.width < W || klein.height < H; if (g) { E.uniforms.t.value = klein.texture; E.uniforms.k.value.set(klein.width / W, klein.height / H); draw(E, voll); } S.uniforms.t.value = (g ? voll : klein).texture; S.uniforms.k.value = this.schaerfe; draw(S, null); },
    dispose() { klein.dispose(); voll.dispose(); E.dispose(); S.dispose(); q.geometry.dispose(); } };
}
