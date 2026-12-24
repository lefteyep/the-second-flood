// Schnelles Zeichnen der Arena, gleiches Bild: Rauschen aus einer Textur, Reihenfolge von vorn nach hinten, Unsichtbares zuletzt.
// Wird von arena-modul.js benutzt; die Ansatzpunkte dort setzt tools/arena-schnell.mjs.
// Zum Messen lässt sich jeder Teil einzeln abschalten: ?schnell=aus (nichts), ?schnell=alt (nur ordnung, rauschen, fels, schichten), ?schnell=-karten (alles ohne diesen Teil), ?schnell=ordnung,fels (nur diese).
// Mit ?schnell=messen ist alles an und lässt sich im laufenden Spiel umschalten: schalte('karten', false)
import * as THREE from 'three';
const wahl = new URLSearchParams(globalThis.location?.search || '').get('schnell');
// karten = Masken des Bodens in einem Bild, dunst = Schluchtdunst auf Fels je Eckpunkt, muster = gemaltes Felsmuster nur aus Richtungen, die zählen,
// flecken = Schattenflecken unter Figuren, nebel = Bodennebel ohne leere Ecken, sicht = aus großen Netzen nur die Stücke zeichnen, die im Bild liegen (sicht.js)
const ALT = ['ordnung', 'rauschen', 'fels', 'schichten'], NEU = ['karten', 'dunst', 'muster', 'flecken', 'nebel', 'sicht'], w = (wahl ?? '').split(',').filter(Boolean), ohne = w.filter(k => k[0] === '-').map(k => k.slice(1)), nur = w.filter(k => k[0] !== '-' && k !== 'messen').flatMap(k => k === 'alt' ? ALT : k);
export const MESSEN = w.includes('messen'), AN = Object.fromEntries([...ALT, ...NEU].map(k => [k, !ohne.includes(k) && (!nur.length || nur.includes(k))]));
const hoerer = [];
/** f(name) läuft nach jedem Umschalten; nur mit ?schnell=messen */
export const beiWechsel = f => { if (MESSEN) hoerer.push(f); };
export function schalte(name, an) { if (!MESSEN || !NEU.includes(name) || AN[name] === an) return false; AN[name] = an; for (const f of hoerer) f(name); return true; }
/** gehört zum Schlüssel der Stoffe: gleiche Angaben, anderer Schalter, anderes Programm */
if (MESSEN) globalThis.__schnell = { schalte, AN, NEU };   // für das Messskript in der Konsole
export const kennung = () => MESSEN ? NEU.map(k => +AN[k]).join('') : '';

// ---------- Rauschen: dieselben Zufallswerte wie bisher, einmal ausgerechnet. Im Bereich -32 bis 31 deckungsgleich mit der Formel, danach wiederholt es sich ----------
// Jeder Texturpunkt trägt vier Nachbarwerte (x, x+1, y+1, beides), so genügen zwei Zugriffe statt acht Formeln. Gemischt wird im Shader mit voller Genauigkeit:
// das Mischen der Grafikkarte kennt nur 256 Stufen und gäbe auf dem Wasser Streifen.
const N = 64, M = N - 1, r32 = Math.fround, fr = v => r32(v - Math.floor(v));
const h3 = (x, y, z) => { const k = g => r32(fr(r32(r32(g * r32(.3183099)) + r32(.1))) * 17), X = k(x), Y = k(y), Z = k(z); return fr(r32(r32(r32(X * Y) * Z) * r32(r32(X + Y) + Z))); };   // Schritt für Schritt in 32 Bit wie auf der Karte
const fwH = (x, y, z) => { let a = fr(r32(x * r32(.1031))), b = fr(r32(y * r32(.1030))), c = fr(r32(z * r32(.0973))); const q = r32(33.33), d = r32(r32(r32(a * r32(b + q)) + r32(b * r32(a + q))) + r32(c * r32(c + q))); a = r32(a + d); b = r32(b + d); c = r32(c + d); return fr(r32(r32(a + b) * c)); };
function tafel(hash) {
  const w = new Uint16Array(N ** 3), d = new Uint16Array(N ** 3 * 4), g = i => i < N / 2 ? i : i - N; let i = 0;
  for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) w[i++] = THREE.DataUtils.toHalfFloat(hash(g(x), g(y), g(z)));
  i = 0; for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const o = z * N * N, a = o + y * N, b = o + (y + 1 & M) * N, x1 = x + 1 & M; d[i++] = w[a + x]; d[i++] = w[a + x1]; d[i++] = w[b + x]; d[i++] = w[b + x1]; }
  const t = new THREE.Data3DTexture(d, N, N, N); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.NearestFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.needsUpdate = true; return t;
}
const glsl = (name, tex) => `float ${name}(vec3 x){ vec3 i=floor(x),f=x-i; f=f*f*(3.-2.*f); ivec3 k=ivec3(i); vec4 m=mix(texelFetch(${tex},k&${M},0),texelFetch(${tex},ivec3(k.xy,k.z+1)&${M},0),f.z); vec2 n=mix(m.xy,m.zw,f.y); return mix(n.x,n.y,f.x); }`;
export const uRausch = { value: null }, uBauRausch = { value: null };
// Einsturzwolke: xy = Ort auf dem Boden, z = Radius, w = Beginn; K = Stärke. In ihr zeichnet das Bild keine feinen Kantenlinien.
export const uDampf = { value: new THREE.Vector4(0, 0, 1, -99) }, uDampfK = { value: 0 };
/** alt = NOISE der Arena; ersetzt vn() */
export function rauschen(alt) {
  uRausch.value ||= tafel(h3); if (!AN.rauschen) return alt;
  const neu = alt.replace(/float vn\(vec3 x\)\{.*\}\n/, glsl('vn', 'uRausch') + '\n');
  if (neu === alt) { console.warn('schnell: vn nicht gefunden'); return alt; } return '\nuniform highp sampler3D uRausch;' + neu;
}
/** alt = NOISE der Kasernen; ersetzt fwN() */
export function bauRauschen(alt) { uBauRausch.value ||= tafel(fwH); return AN.rauschen ? '\nuniform highp sampler3D uBauRausch; ' + glsl('fwN', 'uBauRausch') : alt; }
/** eigene Shader (Wasser, Dunst, Rauch, Mulden, Zwischenschritte) bekommen die Textur */
export function binde(stoffe) { for (const m of stoffe) if (m?.isShaderMaterial && m.fragmentShader.includes('uRausch')) m.uniforms.uRausch = uRausch; }

// ---------- Durchsichtige Flächen: nur dort zeichnen, wo etwas zu sehen ist ----------
/** Ring (oder Scheibe) in der Ebene y = 0, deckt den Kreis zwischen innen und aussen vollständig ab */
export function ring(innen, aussen, n = 48) { const k = 1 / Math.cos(Math.PI / n); return new THREE.RingGeometry(innen, aussen * k, n).rotateX(-Math.PI / 2); }

// ---------- Fels: die Farbe der Ecke wechselt über 14 m, das rechnet jetzt der Eckpunkt statt jeder Bildpunkt ----------
export function felsfarbe(s, f) {
  if (!AN.fels) return f.replace('#include <common>', '#include <common>\nuniform vec4 uVt[4];').replace('#include <color_fragment>', '#include <color_fragment>\n { float w_=(fb(vW*.16)-.5)*9.; vec2 q_=smoothstep(vec2(-7.),vec2(7.),vW.xz+w_); vec4 t_=mix(mix(uVt[0],uVt[1],q_.x),mix(uVt[3],uVt[2],q_.x),q_.y); float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(lu),diffuseColor.rgb,.25)*t_.rgb,t_.a); }');
  return f.replace('#include <common>', '#include <common>\nvarying vec4 vFt;' + (AN.dunst ? ' varying float vNb;' : '')).replace('#include <color_fragment>', '#include <color_fragment>\n { float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(lu),diffuseColor.rgb,.25)*vFt.rgb,vFt.a); }');
}
export function felsEckpunkt(s, noise) {
  if (!AN.fels) return; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec4 vFt; uniform vec4 uVt[4]; ${noise}`)
    .replace('#include <common>', AN.dunst ? '#include <common>\nvarying float vNb;' : '#include <common>').replace('vW=(modelMatrix*q).xyz; }', 'vW=(modelMatrix*q).xyz; ' + (AN.dunst ? 'vNb=fb(vW*.11+vec3(uT*.03,0.,uT*.02)); ' : '') + 'float w_=(fb(vW*.16)-.5)*9.; vec2 q_=smoothstep(vec2(-7.),vec2(7.),vW.xz+w_); vFt=mix(mix(uVt[0],uVt[1],q_.x),mix(uVt[3],uVt[2],q_.x),q_.y); }');
}

/** FOG = Dunst der Schlucht. Sein Rauschen wechselt über mehrere Meter, auf den fein geteilten Felsen genügt es je Eckpunkt */
export const dunst = FOG => AN.dunst && AN.fels ? FOG.replace('float w=fb(vW*.11+vec3(uT*.03,0.,uT*.02));', 'float w=vNb;') : FOG;

// ---------- Boden: Erdmaske (r), Eckenschatten (g) und Feuerschein (b) liegen zusammen in <name>_k.webp ----------
const TON = { land: [.3802, .2978, .2056], disc: [.2903, .2702, .2241], arm: [.2105, .1785, .1299] };   // Farbe des Feuerscheins bei voller Stärke
/** f = fertiger Bodenshader von patch() */
export function bodenmasken(f, flur, aomap) {
  const t = (a, b) => { if (!f.includes(a)) console.warn('schnell: Bodenmaske, Stelle fehlt: ' + a.slice(0, 50)); f = f.replaceAll(a, b); };
  t('#include <common>', '#include <common>\nuniform sampler2D kMap; vec3 kM;' + (f.includes('eMap') ? ' vec3 eZ;' : '') + (f.includes('pfMap') ? ' vec3 pZ;' : ''));
  t('#include <map_fragment>', 'kM=texture2D(kMap,vMapUv).rgb;' + (f.includes('eMap,') ? ' eZ=texture2D(eMap,vMapUv).rgb;' : '') + (f.includes('pfMap,') ? ' pZ=texture2D(pfMap,vMapUv).rgb;' : '') + '\n#include <map_fragment>');
  t('texture2D(glowMap,vMapUv).rgb', `kM.b*vec3(${TON[flur].join()})`);
  t('#include <aomap_fragment>', aomap.replace('texture2D( aoMap, vAoMapUv ).r', 'kM.g'));
  // Die Körner der Erde nur dort lesen, wo Erde liegt (ein Fünftel des Bodens)
  if (f.includes('edMap,')) t('eD=texture2D(edMap,vW.xz*.3333).rgb; eM=texture2D(mMap,vMapUv).r; eM=smoothstep(.12,.55,eM+(eD.b-.5)*.45*step(.02,eM));', 'eD=vec3(.5); eM=0.; { vec2 q_=vW.xz*.3333, x_=dFdx(q_), y_=dFdy(q_); if(kM.r>=.02){ eD=textureGrad(edMap,q_,x_,y_).rgb; eM=smoothstep(.12,.55,kM.r+(eD.b-.5)*.45); } }');
  const einmal = (n, z) => { const a = `texture2D(${n},vMapUv)`, i = f.indexOf(a) + a.length; if (i >= a.length) f = f.slice(0, i) + f.slice(i).replaceAll(a, z); };   // die erste Stelle ist das Lesen selbst
  einmal('eMap', 'eZ'); einmal('pfMap', 'pZ'); return f;
}

// ---------- Randfelsen: das gemalte Muster kommt aus drei Richtungen, fast immer zählen nur eine oder zwei ----------
export const muster = f => !AN.muster ? f : f.replace('g_/=g_.x+g_.y+g_.z; vec3 q_=vW*.27, d_=texture2D(dMap,q_.zy).rgb*g_.x+texture2D(dMap,q_.xz).rgb*g_.y+texture2D(dMap,q_.xy).rgb*g_.z;',
  'g_/=g_.x+g_.y+g_.z; g_=max(g_-.05,0.); g_/=g_.x+g_.y+g_.z; vec3 q_=vW*.27, a_=dFdx(q_), b_=dFdy(q_), d_=vec3(0.); if(g_.x>0.) d_+=textureGrad(dMap,q_.zy,a_.zy,b_.zy).rgb*g_.x; if(g_.y>0.) d_+=textureGrad(dMap,q_.xz,a_.xz,b_.xz).rgb*g_.y; if(g_.z>0.) d_+=textureGrad(dMap,q_.xy,a_.xy,b_.xy).rgb*g_.z;');

// ---------- Reihenfolge ----------
// -2 bis -1 Figuren, 0 alles auf dem Boden, 2 Boden, 4 Fels, Basalt, Ketten und Gewichte in der Schlucht, 5 Tiefe, 6 Himmel. Was verdeckt ist, wirft die Karte vor dem Rechnen weg
export const STUFE = { boden: 2, schlucht: 4, tiefe: 5, himmel: 6 };
const weite = z => 1 / Math.max(1.0001 - z, 1e-4), eimer = o => Math.min(40, Math.floor(weite(o.z) / 7));   // z = Tiefe auf dem Bildschirm, vordere Ebene bei 1 m
export function ordne(R, welt) {
  if (!AN.ordnung) return; R.setOpaqueSort((a, b) => a.groupOrder - b.groupOrder || a.renderOrder - b.renderOrder || eimer(a) - eimer(b) || a.material.id - b.material.id || a.z - b.z || a.id - b.id);
  welt.traverse(o => { if (!o.isMesh || o.material.transparent || o.renderOrder) return; if ([o.geometry.name, o.name].some(n => /^(Klippe|Randfels|Zahnrad|Basalt|Kette|Ankerstein|Traeger|Gewicht)/.test(n))) o.renderOrder = STUFE.schlucht; });
}
