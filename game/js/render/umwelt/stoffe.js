// Hängt Zauberlicht, Spuren und Druckwellen an fertige Stoffe, ohne deren Dateien zu ändern.
import { uni, WELLE, LICHT, HOEHE, SPUR, RAUSCH } from './glsl.js';
import { LK } from '../lichtkraft/schalter.js';
import { uLK, KRAFT } from '../lichtkraft/karte.js';

// Boden: Ruß, Glut in den Fugen, Reif, Nässe. Läuft nach dem Auftragen der Bodenfarbe.
const BODEN = `
 float uOben=smoothstep(.45,.8,uN0.y)*smoothstep(.8,.25,uP.y-uHoehe(uP.xz)); vec3 uGlut=vec3(0.); float uNass=0.;
 if(uOben>.01){ vec4 t=textureLod(uUT,uKarte(uP.xz),0.)*uOben; if(t.r+t.g+t.b+t.a>.012){
  float n=uF(uP.xz*2.6), h=dot(diffuseColor.rgb,vec3(.3,.6,.1)), fuge=1.-smoothstep(.015,.11,h);
  float r=smoothstep(.16,.62,t.r*(.55+.9*n)); diffuseColor.rgb*=mix(vec3(1.),vec3(.20,.17,.155),r*.88);
  uNass=smoothstep(.10,.42,t.a*(.55+.9*n)); diffuseColor.rgb*=1.-.42*uNass;
  float x=uV(uP.xz*13.), e=smoothstep(.22,.95,t.b*(.35+n)+.25*(x-.5)*t.b); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.27,.38,.48)*(.5+h*2.4+.35*x),e*.68);
  float g=t.g*(.7+.6*n); uGlut=mix(vec3(.55,.05,.006),vec3(3.4,1.05,.17),smoothstep(.25,.95,g))*g*g*(fuge*1.15+.10+.5*smoothstep(.60,.72,n)*step(.35,g)); } }
 if(uFlut.z>.003){ float n=uF(uP.xz*.35+uP.y*.2)*.7+uF(uP.xz*2.1)*.3, w=smoothstep(1.02-uFlut.z*1.05,1.25-uFlut.z*.8,n+.25)*smoothstep(6.6,5.2,uP.y); diffuseColor.rgb*=1.-.50*w; uNass=max(uNass,w*(.55+.45*smoothstep(.42,.60,n)*max(uN0.y,0.))); }
 if(uFlut.w>.003&&uP.y>4.2&&uP.y<6.4){ float n=uF(vec2(uP.x+uP.z,uP.y*3.)*1.3), h=5.45+.35*(n-.5); float s=smoothstep(.34,.0,abs(uP.y-h))*(.45+.8*n)*smoothstep(.85,.4,abs(uN0.y)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.61,.56),clamp(s*uFlut.w*.75,0.,.8)); }`;

// Wie stark ein Punkt nachgibt: Halm nach Höhe, Banner der Arena und Fahnen der Kasernen nach Abstand von der Befestigung
// Blasse Flächen (weiße Rüstung, Stahl, heller Stein) laufen über .80 weich gegen 1.15: sie behalten ihre Zeichnung und bleiben unter der Schwelle des Leuchtens. Sattes und Selbstleuchtendes bleibt, wie es ist
const DECKEL = ` { vec3 dk=max(outgoingLight-totalEmissiveRadiance,vec3(0.)); float dm=max(dk.r,max(dk.g,dk.b)); if(dm>.80) outgoingLight-=dk*(1.-(.80+.35*(1.-exp((.80-dm)/.35)))/dm)*(1.-smoothstep(.58,.78,1.-min(dk.r,min(dk.g,dk.b))/dm)); }\n`;
// Figuren: Zauberlicht dicht am Tuch wird gedämpft, damit Falten und Muster stehen bleiben. Sattes Tuch (gelbes, rotes Team) läuft früher zu als Blasses, sonst brennt es zu weißem Gold aus. Metall und Selbstleuchtendes bleiben
const TUCH = ` { vec3 dk=max(outgoingLight-totalEmissiveRadiance,vec3(0.)); float dm=max(dk.r,max(dk.g,dk.b)), ds=smoothstep(.35,.70,1.-min(dk.r,min(dk.g,dk.b))/max(dm,1e-3))*(1.-metalness), dn=mix(.80,.58,ds), dx=dm-dn; if(dx>0.) outgoingLight-=dk*(1.-(dn+.34*dx/(dx+.8))/dm)*max(ds,1.-smoothstep(.58,.78,1.-min(dk.r,min(dk.g,dk.b))/dm)); }\n`;
const BIEGT = { halm: 'min(max(position.y,0.),1.3)*1.5', tuch: '(1.-uv.y)*2.4', fahne: '(iCol.w>.5?uv.x:uv.y)*2.' };

/** art: 'bau' (Boden, Bauten), 'figur' (nur Licht), 'halm' | 'tuch' | 'fahne' (biegt sich zusätzlich) */
export function patchStoff(m, art) {
  if (!m?.isMeshStandardMaterial || m.userData.umwelt) return; m.userData.umwelt = art;
  const alt = m.onBeforeCompile, key = m.customProgramCacheKey, spur = art === 'bau';
  m.onBeforeCompile = function (s, r) {
    alt.call(m, s, r); Object.assign(s.uniforms, uni); if (LK.karte) Object.assign(s.uniforms, uLK);
    if (BIEGT[art]) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + WELLE).replace('#include <project_vertex>', `#include <project_vertex>
 if(uUM>0){ vec4 uq=vec4(transformed,1.);
 #ifdef USE_INSTANCING
 uq=instanceMatrix*uq;
 #endif
 uq=modelMatrix*uq; vec2 ud=uStoss(uq.xz)*${BIEGT[art]}; float ul=length(ud); mvPosition.xyz+=(viewMatrix*vec4(ud.x,${art === 'halm' ? '-ul*.35' : 'ul*.35'},ud.y,0.)).xyz; gl_Position=projectionMatrix*mvPosition; }`);
    let f = s.fragmentShader; if (!f.includes('#include <opaque_fragment>') || !f.includes('#include <color_fragment>')) { console.warn('umwelt: Stoff ohne Ansatzpunkt', m.name); return; }
    f = f.replace('#include <common>', `#include <common>\nuniform vec4 uFlut;\n${LK.karte ? KRAFT : LICHT}${spur ? HOEHE + SPUR + RAUSCH : ''}`)
      .replace('#include <opaque_fragment>', `
 if(uFlut.y>.003){ float uW=(vec4(vViewPosition,0.)*viewMatrix).z; uW=cameraPosition.z-uW-uFlut.x; outgoingLight*=1.-uFlut.y*.62*smoothstep(62.,8.,uW); }
${LK.karte ? ` if(uLO.w>.5){ vec3 uP_=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz, uN_=(vec4(normal,0.)*viewMatrix).xyz, uD_, uS_; uKraft(uP_,uN_,normalize(cameraPosition-uP_),${art === 'figur' ? '.35' : spur ? '.12' : '.8'},roughnessFactor,uD_,uS_);${LK.glanz && art === 'figur' ? ' uD_/=1.+.75*max(uD_.r,max(uD_.g,uD_.b));' : ''} outgoingLight+=diffuseColor.rgb*uD_*(1.-.6*metalness)${BIEGT[art] ? '' : '+uS_*mix(vec3(.05+.32*smoothstep(.45,.15,roughnessFactor)),diffuseColor.rgb,metalness)'}; }` : ` if(uUN>0){ vec3 uP_=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz, uN_=(vec4(normal,0.)*viewMatrix).xyz, uV_=normalize(cameraPosition-uP_); outgoingLight+=diffuseColor.rgb*uLicht(uP_,uN_,${art === 'figur' ? '.35' : spur ? '.12' : '.8'})*(1.-.6*metalness)${BIEGT[art] ? '' : '+uGlanz(uP_,uN_,uV_,roughnessFactor)*mix(vec3(.05),diffuseColor.rgb,metalness)'}; }`}
${LK.glanz ? art === 'figur' ? TUCH : DECKEL : ''}${spur ? ' outgoingLight+=uGlut;' : ''}\n#include <opaque_fragment>`);
    if (spur) f = f.replace('#include <color_fragment>', `#include <color_fragment>\n vec3 uP=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz, uN0=(vec4(normalize(vNormal),0.)*viewMatrix).xyz;${BODEN}`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(roughnessFactor,.13,uNass);');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => key.call(m) + '|umw-' + art + (LK.karte ? '-lk' : ''); m.needsUpdate = true;
}
/** Flammen (eigene Shader der Arena) neigen sich im Druck */
export function patchFlamme(m) {
  if (m.userData.umwelt || !/m,clamp\(q/.test(m.fragmentShader)) return; m.userData.umwelt = 'flamme'; Object.assign(m.uniforms, uni);
  m.vertexShader = WELLE + m.vertexShader.replace('gl_Position=projectionMatrix*viewMatrix*vec4(w,1.)', '{ vec2 ud=uStoss(o.xz)*position.y*2.2; w.xz+=ud; w.y-=length(ud)*.35*position.y; } gl_Position=projectionMatrix*viewMatrix*vec4(w,1.)'); m.needsUpdate = true;
}
