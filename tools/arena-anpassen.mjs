// Passt den unveränderten Arena-Baustein ans Spiel an: gepackte Bilder, weniger Arbeit je Bildpunkt, Ausgabe in ein Zwischenbild.
// Läuft nach tools/arena-holen.sh. Jede Stelle muss genau einmal vorkommen, sonst bricht es ab.
import fs from 'node:fs';
const F = new URL('../game/js/render/arena/arena-modul.js', import.meta.url).pathname; let s = fs.readFileSync(F, 'utf8'); if (s.includes("from '../kompakt.js'")) { console.log('schon angepasst'); process.exit(); }
const um = (was, alt, neu, n = 1) => { const c = s.split(alt).length - 1; if (c !== n) { console.error(`ACHTUNG ${was}: ${c} statt ${n} Fundstellen`); process.exit(1); } s = s.replaceAll(alt, () => neu); };
um('Einfuhr', "import * as THREE from 'three';", "import * as THREE from 'three';\nimport { kompakt } from '../kompakt.js';");
um('Bilder packen', 't.generateMipmaps = true; T[n] = t; tick(); });', 't.generateMipmaps = true; T[n] = kompakt(R, t); tick(); });');
// Der Dunst beginnt erst unter -2 m oder weit außen: auf dem Kampfboden fiel die Rechnung bisher umsonst an
um('Dunst', 'if(vW.y<1.5){ float w=fb(', 'if(vW.y<-1.9||(vW.y<1.5&&max(abs(vW.x),abs(vW.z))>65.9)){ float w=fb(');
// Wolkenschatten in halber Auflösung (Kanal a), sie sind viele Meter groß
um('Wolken rechnen', 'gl_FragColor=vec4(ao,g/${LITE ? 8 : 18}.*min(length(W-S),22.)*.055,-P.z,1.); }', 'vec2 wq=W.xz+vec2(W.y*1.06,W.y*.68); gl_FragColor=vec4(ao,g/${LITE ? 8 : 18}.*min(length(W-S),22.)*.055,-P.z,smoothstep(.40,.62,fb(vec3(wq*.040+vec2(uT*.022,uT*.012),2.)))); }');
um('Wolken wischen', 'gl_FragColor=vec4(s.rg/s.b,m.b,1.); }', 'gl_FragColor=vec4(s.rg/s.b,m.b,m.a); }');
um('Wolken holen 1', 'vec2 hol(float z){', 'vec3 hol(float z){'); um('Wolken holen 2', 'vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i&1,i>>1);', 'vec4 s=vec4(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i&1,i>>1);');
um('Wolken holen 3', 's+=vec3(k.rg,1.)*w; } return s.xy/s.z; }', 's+=vec4(k.rg,k.a,1.)*w; } return s.xyz/s.w; }'); um('Wolken nehmen 1', 'vec2 r=hol(-P.z);', 'vec3 r=hol(-P.z);');
um('Wolken nehmen 2', ' vec2 q=W.xz+vec2(W.y*1.06,W.y*.68);\n    float wo=smoothstep(.40,.62,fb(vec3(q*.040+vec2(uT*.022,uT*.012),2.)));', '\n    float wo=r.z;');
// Zwischenbild ohne Alpha: halbe Datenmenge bei der Kantenglättung
um('Farbformat', 'main = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType,', 'main = new THREE.WebGLRenderTarget(4, 4, { format: THREE.RGBFormat, type: THREE.UnsignedInt101111Type,');
um('Ausgabe', 'draw(mOut, null); }', 'draw(mOut, ZIEL.t); }'); um('Ziel', 'const draw = (m, t) =>', 'const ZIEL = { t: null }; const draw = (m, t) =>'); um('Ziel melden', 'neu: () => { dirty = true; }, nebel', 'neu: () => { dirty = true; }, ZIEL, nebel');
// Boden zuletzt: was unter Figuren, Mauern und Felsen liegt, muss die Karte nicht mehr ausrechnen
um('Boden zuletzt', 'm.receiveShadow = true; m.position.y = y; p.add(m); return m; };', 'm.receiveShadow = true; m.position.y = y; m.renderOrder = 2; p.add(m); return m; };');
fs.writeFileSync(F, s); console.log('Arena-Baustein angepasst');
