// Gemeinsame Werte und GLSL der Umwelt: Zauberlichter, Druckwellen, Spurenkarte. Jeder Stoff, der etwas davon nutzt, bekommt dieselben Uniform-Objekte.
import * as THREE from 'three';
import { MAP } from '../../shared/map.js';
export const NL = 8, NS = 6, DREH = 45.5; // Lichter, Druckwellen, Radius der drehenden Fläche (Scheibe und Arme)
const v4 = n => Array.from({ length: n }, () => new THREE.Vector4(0, -99, 0, 1));
export const uni = {
  uFlut: { value: new THREE.Vector4(-999, 0, 0, 0) }, // Flut: Front (z), Schatten der Welle 0..1, Nässe 0..1, Salzrand 0..1
  uUL: { value: v4(NL) },                      // Licht: Ort, Reichweite
  uUC: { value: v4(NL) },                      // Licht: Farbe mal Stärke
  uUN: { value: 0 },                           // Zahl der Lichter
  uUS: { value: v4(NS) },                      // Druckwelle: x, z, Alter, Kraft
  uUD: { value: v4(NS) },                      // Druckwelle: Reichweite, Richtung x, z, gerichtet 0..1
  uUM: { value: 0 },                           // Zahl der Wellen
  uUT: { value: null },                        // Spurenkarte: r Ruß, g Glut, b Frost, a Nässe
  uUR: { value: new THREE.Vector2(1, 0) },     // Drehung der Scheibe: cos, sin
};
const f = v => v.toFixed(3), q = MAP.plateau;
export const WELLE = `
uniform vec4 uUS[${NS}], uUD[${NS}]; uniform int uUM;
/** Auslenkung in Metern am Weltpunkt w: Stoß nach außen, danach Ausschwingen */
vec2 uStoss(vec2 w){ vec2 o=vec2(0.); for(int i=0;i<${NS};i++){ if(i>=uUM) break; vec4 s=uUS[i], e=uUD[i]; vec2 d=w-s.xy; float r=length(d)+.05, q=s.z-r/17.; if(q<0.||r>e.x) continue; float k=1.-r/e.x; vec2 n=mix(d/r,normalize(d/r+e.yz*1.5),e.w); o+=n*s.w*k*sqrt(k)*exp(-q*1.7)*cos(q*7.5)*smoothstep(0.,.05,q); } return o; }`;
export const LICHT = `
uniform vec4 uUL[${NL}], uUC[${NL}]; uniform int uUN;
/** Licht der Zauber an P mit Normale N (Welt). wrap 0..1 = wie weit es um die Form greift */
vec3 uLicht(vec3 P, vec3 N, float wrap){ vec3 o=vec3(0.); for(int i=0;i<${NL};i++){ if(i>=uUN) break; vec4 l=uUL[i]; vec3 d=l.xyz-P; float q=dot(d,d)/(l.w*l.w); if(q>=1.) continue; float a=(1.-q)*(1.-q)/(1.+q*9.); o+=uUC[i].rgb*a*max((dot(N,d)/sqrt(dot(d,d)+.01)+wrap)/(1.+wrap),0.); } return o/(1.+.16*max(o.r,max(o.g,o.b))); } // viele Lichter übereinander brennen nicht aus
vec3 uGlanz(vec3 P, vec3 N, vec3 V, float rau){ vec3 o=vec3(0.); float e=mix(90.,7.,rau); for(int i=0;i<${NL};i++){ if(i>=uUN) break; vec4 l=uUL[i]; vec3 d=l.xyz-P; float q=dot(d,d)/(l.w*l.w); if(q>=1.) continue; vec3 L=normalize(d); o+=uUC[i].rgb*(1.-q)*(1.-q)*pow(max(dot(N,normalize(L+V)),0.),e); } return o*mix(1.5,.10,rau); }`;
export const HOEHE = `float uHoehe(vec2 p){ vec2 d=abs(p)-${f(q.c)}; float l=(d.x>0.&&d.y>0.)?0.:length(d), t=clamp(1.-(l-${f(q.r)})/${f(q.ramp)},0.,1.); return ${f(q.h)}*t*t*(3.-2.*t); }`;
/** Weltpunkt -> Punkt der Spurenkarte; was auf der Scheibe liegt, dreht mit */
export const SPUR = `
uniform sampler2D uUT; uniform vec2 uUR;
vec2 uKarte(vec2 w){ if(dot(w,w)<${f(DREH * DREH)}) w=vec2(w.x*uUR.x-w.y*uUR.y,w.x*uUR.y+w.y*uUR.x); return w/${f(MAP.half * 2)}+.5; }`;
export const RAUSCH = `
float uH(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
float uV(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(uH(i),uH(i+vec2(1,0)),f.x),mix(uH(i+vec2(0,1)),uH(i+vec2(1,1)),f.x),f.y); }
float uF(vec2 p){ return uV(p)*.55+uV(p*2.07+7.1)*.29+uV(p*4.3+3.7)*.16; }`;
