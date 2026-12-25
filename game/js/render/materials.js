// Licht- und Materialmodell. Beim Import werden einige three-Shaderbausteine EINMAL global ersetzt, damit
// Welt, Gebäude und Einheiten denselben Schatten, Nebel und dieselbe weiche Lichtkante haben:
//  - Schatten: glatter 4x4-Filter ohne Rauschen
//  - Nebel: Entfernung plus Höhennebel in der Schlucht (jedes Material mit fog:true, solange scene.fog gesetzt ist)
//  - weiches Halblambert-Licht für Materialien, die durch applyLight() gegangen sind
import { MASS } from './sparnetz.js';
import * as THREE from 'three';
import { GELENKE } from './schattennetz.js';
import { TEAM_COLORS } from '../shared/map.js';
import { FIGURLICHT, figurLicht, BUEHNE } from './figurenlicht.js';
import { LK } from './lichtkraft/schalter.js';

export const HEIGHT_FOG = { top: -2.5, density: 0.052, max: 0.93, color: [0.150, 0.205, 0.285] };
const f = n => { const s = String(n); return /[.e]/.test(s) ? s : s + '.0'; };
const v3 = a => `vec3(${a.map(f).join(',')})`;
const C = THREE.ShaderChunk;
function swap(chunk, from, to) {
  if (!C[chunk].includes(from)) { console.warn('Shaderbaustein geändert: ' + chunk + ' / ' + from.slice(0, 40)); return; }
  C[chunk] = C[chunk].replace(from, to);
}
if (!C.__fw) {
  C.__fw = '';
  // --- Schatten: 16 Hardware-Vergleiche im Raster mit Zeltgewicht. Kein Rauschen, kein Flimmern.
  const a = C.shadowmap_pars_fragment.indexOf('float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;\n\t\t\t\tshadow = (');
  const b = C.shadowmap_pars_fragment.indexOf(') * 0.2;', a);
  if (a > 0 && b > 0) {
    const s = C.shadowmap_pars_fragment;
    C.shadowmap_pars_fragment = s.slice(0, a) + `
      shadow = 0.0;
      for ( int j = 0; j < 4; j ++ ) for ( int i = 0; i < 4; i ++ ) {
        vec2 o = vec2( float( i ), float( j ) ) - 1.5;
        float w = ( i == 0 || i == 3 ? 0.17 : 0.33 ) * ( j == 0 || j == 3 ? 0.17 : 0.33 );
        shadow += w * texture( shadowMap, vec3( shadowCoord.xy + o * radius, shadowCoord.z ) );
      }
      vec2 fwEdge = smoothstep( vec2( 0.0 ), vec2( 0.04 ), min( shadowCoord.xy, 1.0 - shadowCoord.xy ) );
      shadow = mix( 1.0, shadow, fwEdge.x * fwEdge.y );
    ` + s.slice(b + 8);
  } else console.warn('Schattenfilter nicht ersetzt');
  // --- Nebel
  swap('fog_pars_vertex', 'varying float vFogDepth;', 'varying float vFogDepth;\n\tvarying float vFogY;');
  swap('fog_vertex', 'vFogDepth = - mvPosition.z;', 'vFogDepth = - mvPosition.z;\n\tvFogY = ( vec4( mvPosition.xyz, 0.0 ) * viewMatrix ).y + cameraPosition.y;');
  swap('fog_pars_fragment', 'varying float vFogDepth;', 'varying float vFogDepth;\n\tvarying float vFogY;');
  swap('fog_fragment', 'gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', `
    float fwDeep = max( ${f(HEIGHT_FOG.top)} - vFogY, 0.0 );
    float fwH = ( 1.0 - exp( - fwDeep * ${f(HEIGHT_FOG.density)} ) ) * ${f(HEIGHT_FOG.max)};
    gl_FragColor.rgb = mix( gl_FragColor.rgb, ${v3(HEIGHT_FOG.color)}, fwH );
    gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );`);
  // --- weiche Lichtkante: Streulicht greift um die Form, Glanz bleibt physikalisch
  swap('lights_physical_pars_fragment', 'reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );', `
    #ifdef FW_WRAP
      float fwN = saturate( ( dot( geometryNormal, directLight.direction ) + FW_WRAP ) / ( 1.0 + FW_WRAP ) );
      reflectedLight.directDiffuse += fwN * fwN * ( 1.0 + 0.5 * FW_WRAP ) * directLight.color * diffuseBRDF * ( 1.0 - F );
    #else
      reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );
    #endif`);
}

const lin = hex => new THREE.Color(hex);           // three wandelt sRGB -> linear
export const TEAM_LINEAR = TEAM_COLORS.map(lin);
// Stofffarbe: etwas tiefer als die Anzeigefarbe, damit Falten und Licht sichtbar bleiben (nicht "Plastik")
// Gelb wird zu Ocker verschoben: reines Gelb sieht mit dunkler Mähne nach Wespe aus, abgedunkeltes Gelb wird oliv und verschwindet neben grüner Orc-Haut
const CLOTH_TONE = [[0.66, 0.62], [0.70, 0.56], [0.66, 0.62], [0.86, 0.69, -0.012]];
export const TEAM_CLOTH = TEAM_COLORS.map((h, i) => { const c = lin(h), l = { h: 0, s: 0, l: 0 }; c.getHSL(l, THREE.SRGBColorSpace); const [ks, kl, dh = 0] = CLOTH_TONE[i] || CLOTH_TONE[0]; return c.setHSL(l.h + dh, l.s * ks, l.l * kl, THREE.SRGBColorSpace); });
// Leuchtfarbe für Ringe und Balken
export const TEAM_GLOW = TEAM_COLORS.map(h => { const c = lin(h), l = { h: 0, s: 0, l: 0 }; c.getHSL(l, THREE.SRGBColorSpace); return c.setHSL(l.h, Math.min(1, l.s * 1.15), Math.min(0.62, l.l * 1.05), THREE.SRGBColorSpace); });

const FRAG_PARS = `
  varying vec4 vFwTeam;   // rgb Teamfarbe, a Treffer-Aufblitzen
  varying vec4 vFwMisc;   // x Höhe 0..1, y Tonwert, z Tönungsstärke, w Abdunkeln (Leiche)
  varying vec3 vFwTint;
`;
const TEAM = `
  #ifdef FW_TEAM
    float fwMask = diffuseColor.a, fwGelb = smoothstep( 0.18, 0.32, min( vFwTeam.r, vFwTeam.g ) / max( vFwTeam.r + vFwTeam.g + vFwTeam.b, 0.001 ) );      // yellow is bright by nature: held down to the brightness of the others it turns into brown
    #ifdef FW_HERO_FILL
      // cloth that is painted blue would turn red and yellow teams into brown: take the paint's brightness, let the team give the colour
      float fwTuch = smoothstep( 0.3, 0.7, fwMask ), fwBlau = smoothstep( 0.25, 0.6, vFwTeam.b / max( vFwTeam.r + vFwTeam.g + vFwTeam.b, 0.001 ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ) ), fwTuch * ( 1.0 - fwBlau ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vFwTeam.rgb * mix( 2.2, 1.32, fwBlau ), mix( fwTuch, fwMask, fwBlau ) );
    #else
      diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vFwTeam.rgb * 1.32, fwMask );
    #endif
    diffuseColor.a = 1.0;
    #ifndef FW_HERO_FILL
    {
      // FW_FERN: red, green and yellow cloth gain light with distance, blue only a little, so that the four teams stay apart from the battle camera
      float fwF = smoothstep( 7.0, 17.0, length( vViewPosition ) ), fwB = clamp( vFwTeam.b / max( vFwTeam.r + vFwTeam.g + vFwTeam.b, 0.001 ), 0.0, 1.0 );
      diffuseColor.rgb *= 1.0 + 1.5 * fwF * ( 1.0 - 0.8 * smoothstep( 0.15, 0.6, dot( vFwTeam.rgb, vec3( 0.21, 0.72, 0.07 ) ) ) ) * ( 1.0 - 0.8 * smoothstep( 0.25, 0.6, fwB ) ) * smoothstep( 0.3, 0.7, fwMask );
      // bright cloth (yellow above all) would burn out to white in the sun: keep its brightness below that of sunlit stone
      diffuseColor.rgb *= mix( 1.0, min( 1.0, mix( 0.085, 0.125, fwGelb ) / max( dot( diffuseColor.rgb, vec3( 0.21, 0.72, 0.07 ) ), 0.001 ) ), fwMask );
    }
    #endif
  #endif
  #ifdef FW_HERO_FILL
    // read from afar: with growing distance the cloak gains colour, so near it is the dark wool of the artwork and in battle a clear blue shape
    float fwFar = smoothstep( FW_HERO_FAR.x, FW_HERO_FAR.y, length( vViewPosition ) );
    diffuseColor.rgb *= 1.0 + ( 1.4 + 3.2 * ( 1.0 - smoothstep( 0.03, 0.10, average( diffuseColor.rgb ) ) ) ) * fwFar * smoothstep( 0.3, 0.7, fwMask );   // dark cloth gains more than bright cloth
    diffuseColor.rgb *= mix( 1.0, min( 1.0, mix( 0.055, 0.118, fwGelb ) / max( dot( diffuseColor.rgb, vec3( 0.21, 0.72, 0.07 ) ), 0.001 ) ), fwTuch * ( 1.0 - fwBlau ) );   // red, green and yellow never glow
  #endif
  #ifdef FW_GRADIENT
    diffuseColor.rgb *= mix( FW_GRADIENT, 1.10, smoothstep( 0.02, 0.78, vFwMisc.x ) );
  #endif
  diffuseColor.rgb *= vFwMisc.y;
`;
const RIM = `
  {
    #ifdef FW_BOOST
      outgoingLight = ( outgoingLight - totalEmissiveRadiance ) * FW_BOOST + totalEmissiveRadiance;   // Figuren heben sich vom Boden ab
    #endif
      #ifdef FW_TEAM
        // heavy wool does not mirror the sky: without this, dark fold walls seen at a flat angle turn into pale grey strips
        outgoingLight = max( outgoingLight - ( reflectedLight.indirectSpecular + reflectedLight.directSpecular ) * FW_BOOST * 0.9 * smoothstep( 0.3, 0.7, fwMask ), 0.0 );
      #endif
    #ifdef FW_HERO_FILL
      // soft warm light from the camera side, only for heroes: lifts them out of the shade, hardly visible in the sun
      outgoingLight += diffuseColor.rgb * vec3( 1.0, 0.94, 0.86 ) * FW_HERO_FILL * ( 1.0 + 1.3 * fwFar ) * ( 0.25 + 0.75 * saturate( dot( normal, geometryViewDir ) ) ) * ( 1.0 - 0.6 * saturate( average( outgoingLight ) / max( average( diffuseColor.rgb ), 0.01 ) * 0.5 ) );
    #endif
    vec3 fwWN = transformNormalByInverseViewMatrix( normal, viewMatrix );
    float fwNV = 1.0 - saturate( dot( normal, geometryViewDir ) );
    float fwUp = smoothstep( 0.05, 0.75, fwWN.y );
    #ifndef FW_RIM_LOW
      #define FW_RIM_LOW 0.35
    #endif
    #ifdef FW_RIM
      #ifdef FW_RIM_WIDE
        // wide and soft; where the surface turns away within one pixel (strands, feather edges) it fades out, otherwise it breaks into white dots
        float fwNVg = 1.0 - saturate( dot( normalize( vNormal ), geometryViewDir ) );
        float fwRim = FW_RIM_WIDE * smoothstep( 0.42, 0.95, fwNVg ) * smoothstep( -0.2, 0.6, fwWN.y ) * ( 1.0 - smoothstep( 0.06, 0.30, fwidth( fwNVg ) ) );
      #else
        float fwRim = pow4( fwNV ) * fwUp;
      #endif
      vec3 fwRimCol = mix( vec3( 0.72, 0.84, 1.0 ), vFwTeam.rgb * 2.6, 0.55 );
      fwRimCol *= min( 1.0, 0.68 / max( dot( fwRimCol, vec3( 0.21, 0.72, 0.07 ) ), 0.001 ) );   // yellow is no brighter an edge than blue
      #ifdef FW_TEAM
        fwRim *= 1.0 - 0.55 * smoothstep( 0.3, 0.7, fwMask );   // cloth keeps its own colour instead of burning out along the edge
      #endif
      outgoingLight += fwRimCol * fwRim * FW_RIM * ( FW_RIM_LOW + ( 1.0 - FW_RIM_LOW ) * saturate( average( diffuseColor.rgb ) * 3.0 ) );
    #endif
    outgoingLight += vFwTint * vFwMisc.z * ( 0.10 + 1.15 * fwNV * fwNV );
    #ifdef FW_HERO_FILL
      outgoingLight += vec3( 1.0, 0.88, 0.72 ) * vFwTeam.a * ( 0.02 + 0.32 * fwNV ) * ( 1.0 - 0.75 * fwMask );   // heroes are hit all the time in a crowd: a weaker flash keeps their team colour visible
    #else
      outgoingLight += vec3( 1.0, 0.88, 0.72 ) * vFwTeam.a * ( 0.05 + 0.55 * fwNV );
    #endif
    outgoingLight *= vFwMisc.w;
  }
`;
function patchFragment(s) {
  s.fragmentShader = s.fragmentShader
    .replace('#include <common>', '#include <common>\n' + FRAG_PARS)
    .replace('#include <color_fragment>', '#include <color_fragment>\n' + TEAM)
    .replace('#include <opaque_fragment>', RIM + '\n#include <opaque_fragment>');
}

/**
 * Gibt einem vorhandenen MeshStandardMaterial (Gebäude, Requisiten) dasselbe Lichtverhalten wie den Einheiten.
 * opts: team 0..3 | null (null = Alphakanal der Farbtextur wird nicht als Teammaske benutzt), wrap, rim, gradient (Helligkeit am Fuß) , height (m, für den Verlauf)
 * Danach: material.userData.fw.team = <THREE.Color> änderbar.
 */
export function applyLight(material, { team = null, wrap = 0.3, rim = 0.28, gradient = 0.72, height = 8 } = {}) {
  material.defines = { ...material.defines, FW_WRAP: f(wrap) };
  if (rim) material.defines.FW_RIM = f(rim);
  if (gradient != null && gradient < 1) material.defines.FW_GRADIENT = f(gradient);
  if (team != null) { material.defines.FW_TEAM = ''; material.transparent = false; }
  const u = { uFwTeam: { value: team != null ? TEAM_CLOTH[team].clone() : new THREE.Color(0, 0, 0) }, uFwHeight: { value: height } };
  material.userData.fw = { set team(c) { u.uFwTeam.value.copy(c); }, get team() { return u.uFwTeam.value; } };
  material.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    patchFragment(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + FRAG_PARS + 'uniform vec3 uFwTeam; uniform float uFwHeight;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n vFwTeam = vec4( uFwTeam, 0.0 ); vFwTint = vec3( 0.0 ); vFwMisc = vec4( saturate( transformed.y / uFwHeight ), 1.0, 0.0, 1.0 );');
  };
  material.customProgramCacheKey = () => 'fwLight';
  material.needsUpdate = true;
  return material;
}

// ---- Einheiten: Skinning aus der Bewegungstextur, alles pro Instanz ----
const CROWD_PARS = `
  attribute vec4 skinIndex; attribute vec4 skinWeight;
  attribute vec4 iA;  // x y z Drehung
  attribute vec4 iB;  // Zeile Clip A, Zeile Clip B, Anteil B, Größe
  attribute vec4 iC;  // Teamfarbe rgb, Aufblitzen
  attribute vec4 iD;  // Tönung (24 Bit gepackt), Tönungsstärke, Tonwert, Abdunkeln
  attribute vec4 iE;  // Oberkörper gibt nach: Winkel in Weltrichtung x, z; Verdrehung; Überschlag der ganzen Figur
  uniform highp sampler2D uBones; uniform vec2 uBonesInv; uniform float uUnitH;
  vec3 fwPos; vec3 fwNor;
  void fwRows( float frame, float w, inout vec4 r0, inout vec4 r1, inout vec4 r2 ) {
    float y = ( frame + 0.5 ) * uBonesInv.y;
    vec4 g = skinWeight.w == 1.0 ? vec4( skinWeight.xy, max( 0.0, 1.0 - skinWeight.x - skinWeight.y ), 0.0 ) : skinWeight;      // zwei Zahlen statt vier, siehe sparnetz.js
    for ( int k = 0; k < 4; k ++ ) {
      float sw = g[ k ] * w; if ( sw <= 0.00001 ) continue;
      float x = ${GELENKE ? 'floor( skinIndex[ k ] * 255.0 + 0.5 )' : 'skinIndex[ k ]'} * 3.0 + 0.5;      // Bruchteile von 255, siehe gelenke() in schattennetz.js
      r0 += sw * textureLod( uBones, vec2( x * uBonesInv.x, y ), 0.0 );
      r1 += sw * textureLod( uBones, vec2( ( x + 1.0 ) * uBonesInv.x, y ), 0.0 );
      r2 += sw * textureLod( uBones, vec2( ( x + 2.0 ) * uBonesInv.x, y ), 0.0 );
    }
  }
  void fwSkin( vec3 p, vec3 n ) {
    vec4 r0 = vec4( 0.0 ), r1 = vec4( 0.0 ), r2 = vec4( 0.0 );
    fwRows( iB.x, 1.0 - iB.z, r0, r1, r2 );
    if ( iB.z > 0.0 ) fwRows( iB.y, iB.z, r0, r1, r2 );
    vec4 q = vec4( p * ${MASS.toFixed(1)}, 1.0 );      // siehe sparnetz.js
    vec3 a = vec3( dot( r0, q ), dot( r1, q ), dot( r2, q ) );
    vec3 b = vec3( dot( r0.xyz, n ), dot( r1.xyz, n ), dot( r2.xyz, n ) );
    if ( iE.w != 0.0 ) { float so = sin( iE.w ), co = cos( iE.w ), hm = uUnitH * 0.5; vec2 k = vec2( a.y - hm, a.z ); a.y = hm + k.x * co - k.y * so; a.z = k.x * so + k.y * co; b.yz = vec2( b.y * co - b.z * so, b.y * so + b.z * co ); }
    float s = sin( iA.w ), c = cos( iA.w );
    vec3 pw = vec3( a.x * c + a.z * s, a.y, a.z * c - a.x * s );
    fwNor = vec3( b.x * c + b.z * s, b.y, b.z * c - b.x * s );
    float bend = length( iE.xy );
    if ( bend > 0.001 ) { // Drehung um die Hüfte, unten 0, oben voll: Füße bleiben stehen
      vec2 dir = iE.xy / bend; float hip = uUnitH * 0.36, an = bend * smoothstep( hip * 0.7, uUnitH * 0.78, a.y ), sa = sin( an ), ca = cos( an );
      float u = dot( pw.xz, dir ), h = pw.y - hip; pw.xz += dir * ( u * ca + h * sa - u ); pw.y = hip + h * ca - u * sa;
      float nu = dot( fwNor.xz, dir ); fwNor.xz += dir * ( nu * ca + fwNor.y * sa - nu ); fwNor.y = fwNor.y * ca - nu * sa;
    }
    fwPos = pw * iB.w + iA.xyz;
    #ifndef FW_DEPTH
      vFwTeam = iC;
      vFwMisc = vec4( saturate( a.y / uUnitH ), iD.z, iD.y, iD.w );
      vFwTint = vec3( floor( iD.x / 65536.0 ), mod( floor( iD.x / 256.0 ), 256.0 ), mod( iD.x, 256.0 ) ) / 255.0;
    #endif
  }
`;
// Dasselbe Licht ohne vergebliche Arbeit: Feuer außer Reichweite und Schattenabfragen auf der lichtabgewandten Seite ergeben immer null und werden übersprungen
function sparLicht(wrap) {
  const c = THREE.ShaderChunk.lights_fragment_begin, a = c.indexOf('getPointLightInfo('), b = c.indexOf('RE_Direct(', a), d = c.indexOf('getDirectionalLightInfo('), e = c.indexOf('( directLight.visible && receiveShadow )', d);
  if (a < 0 || b < 0 || d < b || e < 0) { console.warn('Einheiten: Lichtbaustein geändert, Abkürzung aus'); return '#include <lights_fragment_begin>'; }
  return c.slice(0, b) + 'if ( directLight.visible ) ' + c.slice(b, e) + '( directLight.visible && receiveShadow && dot( geometryNormal, directLight.direction ) > ' + f(-wrap) + ' )' + c.slice(e + '( directLight.visible && receiveShadow )'.length);
}
/** Ruhige Umrisse: Bei 4-fach geglätteten Kanten liegt die Pixelmitte oft neben dem Dreieck. Ohne "centroid" werden Normale und Bildstelle dort über den Rand hinaus weitergerechnet, und es stehen helle Punkte an Hörnern, Haaren und Ohren. Zum Vergleichen abschaltbar: ?ohnerand */
export const RANDRUHE = typeof location === 'undefined' || !/[?&]ohnerand\b/.test(location.search);
function randRuhe(q, art) {
  for (const n of ['uv_pars_', 'normal_pars_']) { const k = n + art, t = '#include <' + k + '>'; if (!q.includes(t)) { console.warn('Randruhe: Baustein fehlt: ' + k); continue; } q = q.replace(t, () => THREE.ShaderChunk[k].replace(/\bvarying\b/g, 'centroid varying')); }
  return q.replace(/^(\s*)varying /gm, '$1centroid varying ');
}
/** Helle Stoffe in der Sonne (Knochen, Stahl, Federn, Fell): eine lange weiche Kurve statt zweier harter Grenzen, damit Zeichnung und Farbton bleiben. Kräftige Farben (Teamtuch) und Leuchtendes bleiben, wie sie sind. Zum Vergleichen abschaltbar: ?ohnelichtkraft=blass */
const BLASS = `{ vec3 wk = max( outgoingLight - totalEmissiveRadiance, vec3( 0.0 ) ); float wt = min( 1.0, metalnessFactor * 1.6 ), wm = max( wk.r, max( wk.g, wk.b ) ), sat = 1.0 - min( wk.r, min( wk.g, wk.b ) ) / max( wm, 0.001 ), wb = ( 1.0 - smoothstep( mix( 0.80, 0.50, wt ), mix( 0.95, 0.70, wt ), sat ) ) * ( 1.0 - 0.25 * ( 1.0 - wt ) * smoothstep( 0.50, 0.72, sat ) ); if ( wm > 0.33 ) outgoingLight -= wk * wb * ( 1.0 - ( 0.33 + 0.54 * ( 1.0 - exp( ( 0.33 - wm ) / 1.55 ) ) ) / wm ); }
      `;
/** Gemalte Oberflächen der Figuren (figuren-oberflaeche/). Zum Messen abschaltbar: ?ohneflaeche */
export const FLAECHE = typeof location === 'undefined' || !/[?&]ohneflaeche\b/.test(location.search);
export function createUnitMaterial({ map, normalMap, ormMap, emissiveMap, uniforms, roughness = 1, metalness = 1, doubleSided = false, hero = false, federn = 0 }) {
  const m = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap: ormMap, metalnessMap: ormMap, aoMap: ormMap, roughness, metalness, side: doubleSided ? THREE.DoubleSide : THREE.FrontSide });
  if (emissiveMap) { m.emissiveMap = emissiveMap; m.emissive.set(0xffffff); m.emissiveIntensity = 2.4; }
  m.envMapIntensity = 1.15;
  m.defines = { ...m.defines, FW_TEAM: '', FW_WRAP: '0.34', FW_RIM: hero ? '0.80' : '0.72', FW_RIM_WIDE: hero ? '0.45' : '0.40', FW_RIM_LOW: hero ? '0.02' : '0.35', FW_BOOST: hero ? '1.42' : '1.36', FW_GRADIENT: hero ? '0.80' : '0.52' };
  if (hero) { m.defines.FW_HERO_FILL = '0.75'; m.defines.FW_HERO_FAR = 'vec2( 9.0, 17.0 )'; }
  if (FLAECHE) Object.assign(m.defines, { FW_WRAP: '0.22', FW_RIM: hero ? '( 0.42 + 1.50 * fwFar )' : '1.20', FW_RIM_LOW: hero ? '( 0.02 + 0.38 * fwFar )' : '0.50', FW_RIM_WIDE: hero ? '0.45' : '0.50', FW_GRADIENT: hero ? '0.80' : '0.36', FW_BOOST: hero ? '1.46' : '1.40' });
  if (federn && !hero) { m.defines.FW_FEDERN = 'uFedern'; uniforms = { ...uniforms, uFedern: { value: federn } }; }   // Stärke als Wert, nicht als eigene Fassung: alle Steelcrown-Soldaten teilen sich ein Programm
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms); patchFragment(s); if (uniforms.uFedern) s.fragmentShader = 'uniform float uFedern;\n' + s.fragmentShader;
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', () => sparLicht(FLAECHE ? .22 : .34));
    // Kerzen flackern: uGlut = (Zeit, Stärke). Stärke 0 lässt das Leuchten unverändert; alle Helden teilen sich dasselbe Programm. Oberhalb der Schultern (Augenglut) ruhiger.
    if (hero) s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n uniform vec2 uGlut;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { float p = vFwMisc.x * 42.0, t = uGlut.x; totalEmissiveRadiance *= 1.0 + uGlut.y * mix( 1.0, 0.3, smoothstep( 0.80, 0.86, vFwMisc.x ) ) * ( 0.5 * sin( t * 5.1 + p ) + 0.3 * sin( t * 11.3 + p * 1.7 ) + 0.2 * sin( t * 19.7 + p * 2.9 ) ); }`);
    if (FLAECHE) {
    // Gemalte Oberflächen nach bilder/v5/schlacht-sonnenuhr-v6.png: Vertiefungen dunkler und satter, Stoff weniger bunt, Stahl mit hellem Himmel, dunklem Band und warmem Bodenschein
    s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
      float fwMe = metalnessFactor, fwAo = 1.0;
      #ifdef USE_AOMAP
        fwAo = texture2D( aoMap, vAoMapUv ).r;
      #endif
      { float hohl = 1.0 - smoothstep( 0.35, 0.92, fwAo ), hell = max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) );
        diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * ( 0.24 + 0.56 * diffuseColor.rgb / max( hell, 0.02 ) ), hohl * 0.8 );
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( dot( diffuseColor.rgb, vec3( 0.3, 0.59, 0.11 ) ) ), 0.16 * fwMask );
        diffuseColor.rgb *= mix( 0.86, 0.66, fwMe ) * ${ LK.blass ? 'mix( hell > 0.38 ? ( 0.38 + 0.24 * ( 1.0 - exp( ( 0.38 - hell ) / 0.40 ) ) ) / hell : 1.0, 1.0, fwMe )' : 'mix( min( 1.0, 0.62 / max( hell, 0.02 ) ), 1.0, fwMe )' };   // helle Bemalung leuchtet nicht mehr
        #ifdef FW_FEDERN
          // Steelcrown: Federn und blanker Stahl so hell wie im Gemälde, dunkle Rillen, Leder und Tuch bleiben
          diffuseColor.rgb *= 1.0 + FW_FEDERN * smoothstep( 0.012, 0.10, hell ) * ( 1.0 - smoothstep( 0.35, 0.80, hell ) ) * ( 1.0 - fwMask ) * ( 1.0 - smoothstep( 0.18, 0.42, ( hell - min( diffuseColor.r, min( diffuseColor.g, diffuseColor.b ) ) ) / max( hell, 0.02 ) ) );
        #endif
        #ifdef FW_HERO_FILL
          // heroes in a crowd: with growing distance the steel of shoulders and chest gets lighter, the lower body only a little (13.5 m = normal zoom)
          diffuseColor.rgb *= 1.0 + fwMe * fwFar * mix( 0.35, 1.9, smoothstep( 0.56, 0.68, vFwMisc.x ) ) * ( 1.0 - smoothstep( 0.20, 0.50, hell ) );   // steel that is already bright stays as it is
        #else
          // Soldaten: aus der Schlachtkamera wird Stahl heller und kühler, Schultern und Helm am meisten, damit er sich wie im Gemälde vom Pflaster löst
          { float fern = smoothstep( 7.0, 15.0, length( vViewPosition ) ), oben = smoothstep( 0.30, 0.75, vFwMisc.x );
            diffuseColor.rgb *= mix( vec3( 1.0 ), mix( vec3( 1.25 ), vec3( 1.95, 2.08, 2.32 ), oben ), fwMe * fern * ( 1.0 - smoothstep( 0.42, 0.85, hell ) ) );
            diffuseColor.rgb *= 1.0 + 0.45 * fern * smoothstep( 0.3, 0.7, fwMask ) * ( 1.0 - smoothstep( 0.16, 0.42, hell ) ); }   // helles Tuch bleibt, wie es ist
        #endif
        #ifdef FW_FEDERN
          { float tuch = smoothstep( 0.3, 0.7, fwMask ), hl = dot( diffuseColor.rgb, vec3( 0.21, 0.72, 0.07 ) );
            diffuseColor.rgb = mix( diffuseColor.rgb, max( mix( vec3( hl ), diffuseColor.rgb, 1.45 ), 0.0 ) * 0.62, tuch * min( 1.0, FW_FEDERN * 0.6 ) ); }   // Wappenrock und Schild tief gefärbt statt blass
        #endif
        metalnessFactor = fwMe * 0.62; roughnessFactor = clamp( roughnessFactor * 0.8 + 0.16, 0.34, 1.0 ); }`)
      // Glanz auf feinen Kanten beruhigen
      .replace('#include <lights_physical_fragment>', `{ vec3 dn = max( abs( dFdx( normal ) ), abs( dFdy( normal ) ) ); roughnessFactor = min( 1.0, sqrt( roughnessFactor * roughnessFactor + ${ RANDRUHE ? 'min( dot( dn, dn ), 0.55 )' : 'min( dot( dn, dn ) * 0.35, 0.20 )' } ) ); }
      #include <lights_physical_fragment>`)
      .replace('vec3 fwWN = transformNormalByInverseViewMatrix( normal, viewMatrix );', `vec3 fwWN = transformNormalByInverseViewMatrix( normal, viewMatrix );
      { float ry = transformNormalByInverseViewMatrix( reflect( - geometryViewDir, normal ), viewMatrix ).y, h = smoothstep( 0.30, 0.88, ry ), b = smoothstep( -0.05, -0.75, ry );
        vec3 st = vec3( 0.80, 0.88, 1.0 ) * h * h * 1.15 + vec3( 0.50, 0.36, 0.22 ) * b * 0.55;
        outgoingLight = mix( outgoingLight, outgoingLight * ( 1.0 - 0.45 * smoothstep( 0.55, 0.0, abs( ry - 0.08 ) ) ) + st * ( 0.25 + diffuseColor.rgb * 1.5 ) * fwAo * ( 1.15 - roughnessFactor ), fwMe ); }`)
      // sehr helle Punkte vor der Kantenglättung begrenzen, sonst zacken die Umrisse
      .replace('#include <opaque_fragment>', `${ LK.blass ? BLASS : '' }{ float gm = max( outgoingLight.r, max( outgoingLight.g, outgoingLight.b ) ); outgoingLight *= min( 1.0, ( 1.1 + 0.9 * ( 1.0 - exp( - max( gm - 1.1, 0.0 ) / 0.9 ) ) ) / max( gm, 0.001 ) ); }
      #include <opaque_fragment>`);
    } else // Stahl matt statt verchromt (Werte aus der Probe-Arena)
    s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n { float me = metalnessFactor; metalnessFactor = me * .5; diffuseColor.rgb *= mix( 1., .66, me );' + ( hero ? ' diffuseColor.rgb *= 1.0 + me * fwFar * mix( -0.12, 0.70, smoothstep( 0.56, 0.68, vFwMisc.x ) );' : '' ) + ' roughnessFactor = ' + ( hero ? 'mix( roughnessFactor, clamp( roughnessFactor * .8 + .14, .26, 1. ), me )' : 'clamp( roughnessFactor * .7 + .30, .42, 1. )' ) + '; }');
    if (FIGURLICHT && FLAECHE) { s.fragmentShader = figurLicht(s.fragmentShader).replace('{ vec3 dn = max(', 'roughnessFactor = mix( roughnessFactor, max( 0.34, roughnessFactor * 0.72 ), uBa * fwMe ); { vec3 dn = max('); Object.assign(s.uniforms, BUEHNE); }
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\n' + FRAG_PARS + CROWD_PARS)
      .replace('#include <uv_vertex>', '#include <uv_vertex>\n fwSkin( position, normal );')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = fwNor;')
      .replace('#include <begin_vertex>', 'vec3 transformed = fwPos;');
    // Streift der Blick die Fläche oder kippt die gemalte Rille vom Betrachter weg, wird der Sonnenglanz riesig und zerfällt in weiße Punkte (Strick, Horn, Haarspitzen): dort läuft er weich aus
    if (RANDRUHE) s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', `#include <aomap_fragment>
      reflectedLight.directSpecular *= smoothstep( 0.05, 0.60, min( abs( dot( normalize( vNormal ), geometryViewDir ) ), dot( normal, geometryViewDir ) ) );`);
    if (RANDRUHE) { s.vertexShader = randRuhe(s.vertexShader, 'vertex'); s.fragmentShader = randRuhe(s.fragmentShader, 'fragment'); }
  };
  m.customProgramCacheKey = () => hero ? 'fwUnitHero' : 'fwUnit';
  return m;
}
// Umriss eines Helden hinter Pfeilern, Bäumen und Mauern: gezeichnet wird nur, was mindestens 1,3 m hinter dem sichtbaren Bild liegt, so scheint der Held nie durch sich selbst.
// Größter Wert statt Mischen: übereinander liegende Flächen werden nicht heller
export function createUnitOutlineMaterial(uniforms) {
  const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, depthFunc: THREE.GreaterDepth, fog: false, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
  m.defines = { FW_DEPTH: '' };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + CROWD_PARS + 'varying vec3 vUm; varying vec3 vUn; varying vec3 vUv0;')
      .replace('#include <begin_vertex>', 'fwSkin( position, normal ); vec3 transformed = fwPos;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vec4 nah = projectionMatrix * vec4( mvPosition.xyz * ( 1.0 - 1.3 / length( mvPosition.xyz ) ), 1.0 ); gl_Position.z = nah.z / nah.w * gl_Position.w; vUm = iC.rgb; vUn = ( viewMatrix * vec4( fwNor, 0.0 ) ).xyz; vUv0 = -mvPosition.xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n varying vec3 vUm; varying vec3 vUn; varying vec3 vUv0;')
      .replace('#include <opaque_fragment>', 'float kante = 1.0 - abs( dot( normalize( vUn ), normalize( vUv0 ) ) ); gl_FragColor = vec4( ( vUm * 2.1 + 0.04 ) * ( 0.65 + 1.4 * kante * kante ), 1.0 );');
  };
  m.customProgramCacheKey = () => 'fwUnitOutline';
  return m;
}

/** Uhr für das sanfte Wehen der Geister, crowd.js stellt sie je Bild */
export const geistZeit = { value: 0 };
// Geisterfeuer (Netz GEIST in der Figurdatei, stufen_geist.mjs mit FEUER=<Anzahl>): je Zunge ein Viereck, dessen Ecken alle am Fußpunkt liegen. uv = Ecke, normal = ( sin g, 0, cos g ) mit g = Höhe in Metern.
// Das Viereck stellt sich zur Kamera, die Zunge selbst rechnet der Pixel: weicher Rand, wandernde Spitzen, innen Gold, außen Orange bis Rot. Vormultipliziert, damit es auch vor hellem Boden glüht statt zu verblassen
export function createUnitGhostMaterial(uniforms) {
  const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
  m.defines = { FW_DEPTH: '' };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms, { uGeistT: geistZeit });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + CROWD_PARS + 'varying vec4 vFeuer; varying float vGa;')
      .replace('#include <begin_vertex>', `fwSkin( position, vec3( 0.0, 1.0, 0.0 ) ); vec3 transformed = fwPos;
        { float h = atan( normal.x, normal.z ), s = fract( sin( dot( position, vec3( 12.9, 78.2, 37.7 ) ) ) * 437.5 ); vec2 e = uv;
          vec3 re = vec3( viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0] ), ob = vec3( viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1] ), zu = vec3( viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2] );
          float hoch = h * ( 0.82 + 0.34 * s ) * iB.w; transformed += re * ( e.x - 0.5 ) * hoch * 0.92 + normalize( ob + vec3( 0.0, 0.8, 0.0 ) ) * ( e.y - 0.10 ) * hoch + zu * 0.10;
          vFeuer = vec4( e.x * 2.0 - 1.0, e.y, s * 31.0 + iA.x * 0.7 + iA.z, 1.0 + s ); }`)
      .replace('#include <project_vertex>', '#include <project_vertex>\n vGa = iD.w;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform float uGeistT; varying vec4 vFeuer; varying float vGa;
        float fwH( vec2 p ) { p = fract( p * vec2( 0.1031, 0.1130 ) ); p += dot( p, p.yx + 33.33 ); return fract( ( p.x + p.y ) * p.x * 7.0 ); }
        float fwN( vec2 p ) { vec2 i = floor( p ), f = p - i; f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( fwH( i ), fwH( i + vec2( 1.0, 0.0 ) ), f.x ), mix( fwH( i + vec2( 0.0, 1.0 ) ), fwH( i + 1.0 ), f.x ), f.y ); }`)
      .replace('#include <opaque_fragment>', `float y = vFeuer.y, t = uGeistT * 1.25 * vFeuer.w, k = vFeuer.z + 40.0;
        float a = fwN( vec2( vFeuer.x * 1.5 + k, y * 2.0 - t ) ), b = fwN( vec2( vFeuer.x * 3.6 + k * 1.7, y * 4.2 - t * 1.9 ) );
        float x = vFeuer.x + ( a - 0.5 ) * 1.1 * y, breit = 0.62 * ( 1.0 - 0.80 * y ) + 0.03;
        float d = ( 1.0 - abs( x ) / breit ) + ( b - 0.52 ) * ( 0.5 + 1.5 * y ) - 0.35 * y;
        float rand = smoothstep( 0.0, 0.10, 1.0 - abs( vFeuer.x ) ); d = smoothstep( 0.0, 0.85, d ) * smoothstep( 0.0, 0.20, y ) * ( 1.0 - smoothstep( 0.55, 0.98, y ) ) * rand;
        vec3 f = mix( vec3( 0.75, 0.075, 0.012 ), vec3( 1.45, 0.31, 0.028 ), smoothstep( 0.05, 0.60, d ) ); f = mix( f, vec3( 1.9, 0.74, 0.13 ), smoothstep( 0.62, 1.0, d ) * ( 1.0 - 0.6 * y ) );
        gl_FragColor = vec4( f * d * vGa, d * 0.72 * vGa );`);
  };
  m.customProgramCacheKey = () => 'fwUnitGeist';
  return m;
}

export function createUnitDepthMaterial(uniforms) {
  const m = new THREE.MeshDepthMaterial();
  m.defines = { FW_DEPTH: '' };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + CROWD_PARS)
      .replace('#include <uv_vertex>', 'fwSkin( position, vec3( 0.0, 1.0, 0.0 ) );').replace('#include <begin_vertex>', 'vec3 transformed = fwPos;');
  };
  m.customProgramCacheKey = () => 'fwUnitDepth';
  return m;
}
