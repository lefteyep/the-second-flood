// Nasser Stein: Pfützen spiegeln, was wirklich dahinter steht. Kein zweites Zeichnen der Szene: gelesen wird das vorige Bild,
// auf ein Viertel verkleinert, mit dem Abstand im vierten Kanal. Gerechnet wird nur dort, wo Wasser steht.
import * as THREE from 'three';
const w = value => ({ value });
export const uNR = { uNR: w(null), uNRl: w(new THREE.Vector4(1, 1, 1, 1)), uNRv: w(new THREE.Matrix4()), uNRp: w(new THREE.Vector4(1, 1, 0, 0)) }; // voriges Bild, benutzter Teil, seine Sicht, halbe Bildgröße in 1 m Abstand; z = gültig
/** Spiegelbild am Punkt P, Richtung D. a = wie sicher */
export const SPIEGEL = `uniform highp sampler2D uNR; uniform vec4 uNRl,uNRp; uniform mat4 uNRv;
vec4 uSpiegel(vec3 P, vec3 D, float ign){ if(uNRp.z<.5) return vec4(0.); vec3 p=(uNRv*vec4(P,1.)).xyz, d=(uNRv*vec4(D,0.)).xyz; float s=.10+.16*ign, a=0.;
  for(int i=0;i<14;i++){ vec3 q=p+d*s; vec2 n=q.xy/(-q.z*uNRp.xy); if(abs(n.x)>.99||abs(n.y)>.99) break; vec4 t=textureLod(uNR,min((n*.5+.5)*uNRl.xy,uNRl.zw),0.); float g=-q.z-t.a; if(g>.04&&g<.5+s*.30){ float x=s-(s-a)*.4; q=p+d*x; n=q.xy/(-q.z*uNRp.xy); t=textureLod(uNR,min((n*.5+.5)*uNRl.xy,uNRl.zw),0.); return vec4(min(t.rgb,vec3(6.)),smoothstep(5.5,2.5,s)*smoothstep(.99,.85,max(abs(n.x),abs(n.y)))); } a=s; s=s*1.24+.10; } return vec4(0.); }`;
export function createRueckblick(ziel, pass) {
  const t = ziel(), stoff = pass('uniform sampler2D t; uniform highp sampler2D ti; uniform vec4 l; uniform vec2 p,nf; uniform ivec2 g; void main(){ vec2 u=v*l.xy; vec3 c=texture2D(t,min(u+p,l.zw)).rgb+texture2D(t,max(u-p,vec2(0.))).rgb+texture2D(t,clamp(u+vec2(p.x,-p.y),vec2(0.),l.zw)).rgb+texture2D(t,clamp(u+vec2(-p.x,p.y),vec2(0.),l.zw)).rgb; float m=texelFetch(ti,min(ivec2(gl_FragCoord.xy)*4+1,g-1),0).r; gl_FragColor=vec4(c*.25,nf.x*nf.y/(nf.y-m*(nf.y-nf.x))); }', { t: w(null), ti: w(null), l: w(null), p: w(new THREE.Vector2()), nf: w(null), g: w(null) });
  t.texture.minFilter = t.texture.magFilter = THREE.NearestFilter;
  return { ziel: t, stoff, male(draw, main, cam, nf) { const u = stoff.uniforms, h = Math.tan(cam.fov * Math.PI / 360); u.t.value = main.texture; u.ti.value = main.depthTexture; u.l.value = main.l.value; u.nf.value = nf; u.g.value = main.g.value; u.p.value.set(1 / main.width, 1 / main.height); draw(stoff, t); uNR.uNR.value = t.texture; uNR.uNRl.value.copy(t.l.value); uNR.uNRv.value.copy(cam.matrixWorldInverse); uNR.uNRp.value.set(h * cam.aspect, h, 1, 0); } };
}
