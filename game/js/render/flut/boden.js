// Höhenbild der Arena von oben, für die Wasserrechnung: feste Dinge (Boden, Mauern, Bauten, Felsen, Stämme), so wie die Brücke gerade steht.
//   const b = createBoden(renderer, { n: 512, halb: 110 });  b.neu(scene);  b.texture (R = Höhe in Metern; x -> u, z -> v)
import * as THREE from 'three';
import { MAP, barracksPos } from '../../shared/map.js';
const q = MAP.plateau;
/** Gelände ohne alles, was darauf steht: Sockel der Ecken mit Rampe */
export const BODEN = `float hoehe(vec2 p){ vec2 d=abs(p)-${q.c.toFixed(1)}; float l=(d.x>0.&&d.y>0.)?0.:length(d), t=clamp(1.-(l-${q.r.toFixed(1)})/${q.ramp.toFixed(1)},0.,1.); return ${q.h.toFixed(1)}*t*t*(3.-2.*t); }`;
const WEG = /gras|wasser|feuer|licht|werfer|gischt|kette|banner|laub|krone|blatt|busch|himmel|nebel|flut|staub|rauch|kopie|korn|rasen|^Tanne\d$|umriss/i;   // Kleinkram, durch den das Wasser einfach hindurchgeht
export function createBoden(R, { n = 512, halb = 110, leer = -30, oben = 60, schmal = 3, bau = 4.6 } = {}) {
  const rt = new THREE.WebGLRenderTarget(n, n, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); rt.texture.name = 'flut:boden';
  const k = new THREE.OrthographicCamera(-halb, halb, halb, -halb, 1, oben - leer + 2), E = 11; k.position.set(0, oben, 0); k.up.set(0, 0, 1); k.lookAt(0, 0, 0); k.layers.set(E); k.updateMatrixWorld();
  k.left = halb; k.right = -halb; k.updateProjectionMatrix();   // Osten rechts, Süden oben: u wächst mit x, v mit z
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `#include <common>
#include <batching_pars_vertex>
varying float y; void main(){
#include <batching_vertex>
vec4 p=vec4(position,1.);
#ifdef USE_BATCHING
p=batchingMatrix*p;
#endif
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
p=modelMatrix*p; y=p.y; gl_Position=projectionMatrix*viewMatrix*p; }`, fragmentShader: 'varying float y; void main(){ gl_FragColor=vec4(y,0.,0.,1.); }' });
  // Kasernen werden zu hohen Wänden: das Wasser teilt sich davor, statt als Kuppel darüber zu stehen. Hohes sonst (Baumkronen, Felsspitzen) zählt nicht.
  const orte = []; for (let k = 0; k < 4; k++) for (let i = 0; i < 3; i++) { const b = barracksPos(k, i); orte.push(new THREE.Vector2(b.x, b.z)); }
  // Schmales (Geländer, Pfosten, Stämme, Zeiger) verschwindet: erst das Tiefste, dann das Höchste der Umgebung. Sonst steht über jedem Pfosten ein Wasserberg.
  const zwei = rt.clone(), drei = rt.clone(), fm = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, tief: { value: 1 }, uBau: { value: orte } }, depthTest: false, depthWrite: false, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `uniform sampler2D t; uniform float tief; uniform vec2 uBau[12]; ${BODEN} void main(){ ivec2 i=ivec2(gl_FragCoord.xy); float a=tief>.5?1e3:-1e3; for(int y=-${schmal};y<=${schmal};y++) for(int x=-${schmal};x<=${schmal};x++){ if(x*x+y*y>${schmal * schmal + 1}) continue; float b=texelFetch(t,clamp(i+ivec2(x,y),ivec2(0),ivec2(${n - 1})),0).r; a=tief>.5?min(a,b):max(a,b); } if(tief<.5&&a>3.2){ vec2 p=(gl_FragCoord.xy/${n}.-.5)*${2 * halb}.; if(max(abs(p.x),abs(p.y))<80.){ float nah=1e3; for(int k=0;k<12;k++) nah=min(nah,distance(p,uBau[k])); a=nah<7.5&&a>${bau}?a+9.:min(a,hoehe(p)); } } gl_FragColor=vec4(a,0.,0.,1.); }` });
  const fs = new THREE.Scene(), fk = new THREE.Camera(), fo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fm); fo.frustumCulled = false; fs.add(fo);
  const alle = (scene, nimm, f) => scene.traverseVisible(o => { if (!o.isMesh || o.isSkinnedMesh) return; const s = o.material; if (!s || s.transparent || Array.isArray(s) || WEG.test(o.name) || (nimm && !nimm(o))) return; f(o); });
  return {
    texture: drei.texture, target: drei, halb, n,
    /** nimm(o) = false lässt ein Netz aus */
    neu(scene, nimm = null) {
      const L = []; alle(scene, nimm, o => { L.push(o); o.layers.enable(E); });
      const alt = [R.getRenderTarget(), scene.overrideMaterial, scene.background, R.shadowMap.autoUpdate, R.shadowMap.needsUpdate, R.autoClear], c = new THREE.Color(), a = R.getClearAlpha(); R.getClearColor(c);
      scene.overrideMaterial = m; scene.background = null; R.shadowMap.autoUpdate = R.shadowMap.needsUpdate = false; R.autoClear = true; R.setClearColor(0, 0); R.setRenderTarget(rt); R.clear(); R.render(scene, k); scene.overrideMaterial = null;
      for (const [von, ziel, tief] of [[rt, zwei, 1], [zwei, drei, 0]]) { fm.uniforms.t.value = von.texture; fm.uniforms.tief.value = tief; R.setRenderTarget(ziel); R.render(fs, fk); }
      R.setRenderTarget(alt[0]); scene.overrideMaterial = alt[1]; scene.background = alt[2]; R.shadowMap.autoUpdate = alt[3]; R.shadowMap.needsUpdate = alt[4]; R.autoClear = alt[5]; R.setClearColor(c, a); for (const o of L) o.layers.disable(E); return L.length;
    },
    /** für jede Art Netz im Höhenbild eines, dazu der Filter; damit entstehen die Shader vorab */
    muster(scene) { const a = new Map(); alle(scene, null, o => { const art = [o.isInstancedMesh, !!o.instanceColor, o.isBatchedMesh, !!o.geometry.morphAttributes?.position, Object.keys(o.geometry.attributes)].join(); if (!a.has(art)) a.set(art, o); }); return { netze: [...a.values()], stoff: m, kamera: k, filter: fm }; },
    felder: [rt, zwei, drei], ruhen() { for (const t of this.felder) t.dispose(); },
    dispose() { rt.dispose(); zwei.dispose(); drei.dispose(); m.dispose(); fm.dispose(); fo.geometry.dispose(); },
  };
}
