// Licht und Schatten auf Figuren und Kasernen, nach bilder/v3/schlacht-sonnenuhr.png. Nur Rechnen mit Werten, die der Shader schon hat: keine neue Textur, kein neues Licht, kein neuer Durchgang.
//  1. Falten und Fugen halten auch die Sonne ab, nicht nur das Himmelslicht
//  2. Übergang von Licht zu Schatten warm und satt (Haut, Leder, Tuch)
//  3. Schattenseite: von oben Himmel, von unten warmer Schein des Pflasters, zu den Füßen hin dunkler
//  4. dünne warme Kante auf der Sonnenseite, nur wo die Sonne wirklich hinkommt
//  5. ein ruhiger Verlauf von Licht zu Dunkel über den ganzen Körper
//  6. kein Glanz aus Vertiefungen und auf beschatteten Flächen weniger
// Zum Messen abschaltbar: ?ohnelicht (alles), ?ohnelicht=figur, ?ohnelicht=bau
import { Vector3, Vector4 } from 'three';
const AUS = typeof location === 'undefined' ? null : /[?&]ohnelicht(?:=(\w+))?/.exec(location.search);
const an = art => !AUS || !!AUS[1] && AUS[1] !== art;
export const FIGURLICHT = an('figur'), BAULICHT = an('bau'), HIMMELLICHT = !AUS;

// Zwei Stärken, nur andere Zahlen, gleiche Rechenarbeit. ?licht=stark und ?licht=normal wählen zum Vergleichen, sonst gilt VORGABE
const VORGABE = 'normal', wahl = typeof location === 'undefined' ? null : /[?&]licht=(normal|stark)/.exec(location.search)?.[1];
const W = {
  normal: { dunkel: '0.64', hell: '1.40', fuss: '0.84', kante: '3.60, 2.50, 1.45', bauDunkel: '0.84', bauHell: '1.10', bauFuss: '0.62', bauWand: '0.78', bauKante: '1.5', fleck: '.46', himmel: [.44, .485, .60], kraft: 2.85, sonne: 8.8 },
  stark: { dunkel: '0.52', hell: '1.80', fuss: '0.78', kante: '6.20, 4.10, 2.20', bauDunkel: '0.76', bauHell: '1.08', bauFuss: '0.54', bauWand: '0.74', bauKante: '3.0', fleck: '.62', himmel: [.45, .48, .57], kraft: 2.7, sonne: 10.4 },
}[wahl || VORGABE];

// Sonne ist das einzige gerichtete Licht der Partie. Nach der Lichtschleife steht in directLight.color ihr Rest hinter dem Schatten
const SONNE = `
  #if NUM_DIR_LIGHTS > 0
    vec3 fwSo = directionalLights[ 0 ].direction, fwSoF = directionalLights[ 0 ].color;
    float fwSoN = dot( normal, fwSo ), fwSoS = fwSoN > 0.0 ? saturate( directLight.color.r / max( fwSoF.r, 1e-4 ) ) : 0.0;
  #else
    vec3 fwSo = vec3( 0.0, 1.0, 0.0 ), fwSoF = vec3( 0.0 ); float fwSoN = 0.0, fwSoS = 0.0;
  #endif
  vec3 fwLN = transformNormalByInverseViewMatrix( normal, viewMatrix );`;

/** Licht der Heldenszenen (szenen/regie.js): Führungslicht und kaltes Kantenlicht von hinten oben, dazu Himmelslicht auf Haar, Fell und Schultern. In der Partie steht uBa auf 0 und der Zweig wird übersprungen.
 *  Steht im Stoff der Figuren statt in echten Lampen: Die Lampen der Zauber gibt es nicht mehr, seit die Umgebung das Zauberlicht rechnet, und eine neue Lampe hieße neue Shader für alles.
 *  uBp = Orte vor der Kamera, w = Reichweite; uBf = Farbe mal Stärke; uBh = Himmel oben in Sichtkoordinaten; uBa = an (0 bis 1) */
/** Vergleich auf dem PC: ?ohneauftrittlicht, im laufenden Spiel __fw.view.auftrittlicht.an = false */
export const BUEHNENWAHL = { an: !/[?&]ohneauftrittlicht\b/.test(globalThis.location?.search || '') };
export const BUEHNE = { uBa: { value: 0 }, uBp: { value: [new Vector4(), new Vector4()] }, uBf: { value: [new Vector3(), new Vector3()] }, uBh: { value: new Vector3() } };
const SZENE = `
    if ( uBa > 0.0 ) {
      vec3 bV = normalize( vViewPosition ), bS = mix( vec3( 0.045 ), diffuseColor.rgb, fwMe ); float bR = max( roughnessFactor * mix( 1.0, 0.78, fwMe ), 0.22 ), bA = bR * bR, bN = max( dot( normal, bV ), 0.0 ), bB = matt * smoothstep( 0.06, 0.38, dot( diffuseColor.rgb, vec3( 0.4, 0.45, 0.15 ) ) );   // bB: helles Fell und helle Haut bekommen weniger, sonst verschwindet die Zeichnung
      for ( int i = 0; i < 2; i ++ ) {
        vec3 bL = uBp[ i ].xyz + vViewPosition; float d = length( bL ); bL /= d; float w = 1.0 - pow( min( d / uBp[ i ].w, 1.0 ), 4.0 ), n = max( dot( normal, bL ), 0.0 ), h = max( dot( normal, normalize( bL + bV ) ), 0.0 ), q = h * h * ( bA * bA - 1.0 ) + 1.0;
        vec3 l = uBf[ i ] * ( 1.0 - ( i == 0 ? 0.62 : 0.40 ) * bB ) * ( w * w * pow( d, -1.6 ) * uBa * ( 0.35 + 0.65 * tief ) );
        reflectedLight.directDiffuse += diffuseColor.rgb * matt * l * n * 0.318;
        reflectedLight.directSpecular += l * bS * n * min( bA * bA / ( 3.14 * q * q ) * 0.25 / ( n * bN + 0.12 ), 6.0 );
      }
      float bK = pow( max( 1.0 - bN, 0.0 ), 2.5 ) * smoothstep( -0.15, 0.75, dot( normal, uBh ) ) * tief;
      reflectedLight.directSpecular += vec3( 0.50, 0.68, 1.0 ) * bK * uBa * ( 0.10 + 0.55 * diffuseColor.rgb + 0.5 * bS * fwMe );
      // Schattenseite: wenig kühles Himmelslicht, damit dunkles Fell, Bart und Taue nicht mit dem Schatten dahinter verschmelzen
      float bD = 1.0 - smoothstep( 0.0, 0.35, max( fwSoN, 0.0 ) * fwSoS );
      reflectedLight.directDiffuse += ( 0.30 * diffuseColor.rgb + 0.010 ) * vec3( 0.55, 0.74, 1.0 ) * ( bD * uBa * matt * tief * ( 1.0 - 0.6 * bB ) * ( 0.60 + 0.40 * dot( normal, uBh ) ) );
    }`;

/** Fragmentshader der Truppen und Helden; läuft nach patchFragment und den gemalten Oberflächen */
export function figurLicht(f) {
  return f.replace('#include <aomap_fragment>', `#include <aomap_fragment>
  { ${SONNE}
    float tief = smoothstep( 0.25, 0.95, fwAo ), fuss = smoothstep( 0.0, 0.55, vFwMisc.x ), matt = 1.0 - fwMe;
    reflectedLight.directDiffuse *= 1.22 * mix( 1.0, saturate( max( fwSoN, 0.0 ) * 1.4 + 2.0 * tief * tief - 0.70 ), 0.92 );
    reflectedLight.directSpecular *= tief * tief;
    float hell = max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ); vec3 satt = diffuseColor.rgb / max( hell, 0.02 );
    float saum = smoothstep( -0.22, 0.08, fwSoN ) * smoothstep( 0.50, 0.12, fwSoN );
    reflectedLight.directDiffuse *= mix( vec3( 1.0 ), satt * satt * vec3( 1.25, 0.92, 0.80 ) + 0.10, 0.55 * saum * matt );
    // in den Heldenszenen steht die Kamera wenige Meter vor dem Gesicht, dort trägt das Szenenlicht: Verlauf fast aus
    float fern = smoothstep( 5.0, 11.0, length( vViewPosition ) );
    float unten = smoothstep( 0.25, -0.65, fwLN.y );
    reflectedLight.indirectDiffuse *= mix( 0.34, 0.92, fuss ) * mix( mix( 0.92, 0.55, fern ), 1.12, smoothstep( -0.5, 0.8, fwLN.y ) ) * mix( 0.40, 1.0, tief );
    reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3( 0.46, 0.33, 0.22 ) * unten * ( 1.0 - 0.75 * smoothstep( 0.10, 0.85, vFwMisc.x ) ) * tief * 0.8;
    reflectedLight.indirectSpecular *= mix( 0.45, 1.0, fuss ) * mix( 0.6, 1.0, max( fwSoS, smoothstep( 0.0, 0.8, fwLN.y ) ) );
${SZENE}
    fwForm = mix( mix( 0.97, ${W.dunkel}, fern ), mix( 1.10, ${W.hell}, fern ), smoothstep( -0.70, 0.80, fwSoN ) ) * mix( ${W.fuss}, 1.08, smoothstep( 0.0, 0.8, vFwMisc.x ) );
    fwSeite = smoothstep( 0.0, 0.5, dot( normalize( vNormal ), fwSo ) ) * fwSoS * tief;
  }`)
    .replace('#include <common>', '#include <common>\nuniform float uBa; uniform vec4 uBp[ 2 ]; uniform vec3 uBf[ 2 ], uBh;\nfloat fwSeite = 0.0, fwForm = 1.0;')
    // ein klarer Verlauf von der Sonnenseite zur Schattenseite über die ganze Figur, auch im Schatten: so malt das Gemälde Körper
    .replace('* FW_BOOST + totalEmissiveRadiance', '* FW_BOOST * fwForm + totalEmissiveRadiance').replace('vec3( 1.0, 0.94, 0.86 ) * FW_HERO_FILL', 'vec3( 1.0, 0.94, 0.86 ) * fwForm * FW_HERO_FILL')
    // die vorhandene ruhige Kante (Himmel und Teamfarbe) wird auf der besonnten Seite warm und kräftiger, sonst schwächer
    .replace('outgoingLight += fwRimCol * fwRim', `fwRimCol = mix( fwRimCol * 0.75, vec3( ${W.kante} ), 0.90 * fwSeite ); outgoingLight += fwRimCol * fwRim`);
}

/** Dunkler Kern des weichen Flecks unter jeder Figur: dort steht sie wirklich auf dem Boden (overlay.js, Art 2) */
export const FLECK = FIGURLICHT ? `1. - (1. - pow(max(0., 1.-q), 1.4) * .62) * (1. - ${W.fleck} * smoothstep(.44, .05, q))` : 'pow(max(0., 1.-q), 1.4) * .66';

/** Himmelslicht der Arena: Schatten im Gemälde sind dunkel und fast neutral, mit dem alten kräftigen Blau wurden sie marineblau. Nie ganz schwarz: dunkelster Ton ist kühle Holzkohle */
export const HIMMEL = HIMMELLICHT ? { farbe: W.himmel, kraft: W.kraft, sonne: W.sonne } : { farbe: [.38, .53, .84], kraft: 2.8, sonne: 8.8 };

/** Kasernen und ihre Tücher (arena-modul.js, patch). vFuss = Höhe über dem Fuß des Bauwerks in Metern */
export function bauLicht(s) {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vFuss;').replace('vW=(modelMatrix*q).xyz;', 'vW=(modelMatrix*q).xyz; vFuss=vW.y-modelMatrix[3].y;');
  return f => f.replace('#include <common>', '#include <common>\nvarying float vFuss;').replace('#include <aomap_fragment>', `#include <aomap_fragment>
  #ifdef USE_COLOR
    #define FW_AO smoothstep( 0.35, 0.95, vColor.r )
  #else
    #define FW_AO 1.0
  #endif
  if ( dot( vNormal, vNormal ) > 0.1 ) { // dunkle Füllflächen in Toren haben keine Normale und bleiben, wie sie sind
  ${SONNE}
    float fuss = smoothstep( -0.2, 3.2, vFuss ), oben = smoothstep( -0.5, 0.8, fwLN.y );
    reflectedLight.directDiffuse *= 1.16 * mix( 0.72, 1.0, smoothstep( 0.0, 0.9, vFuss ) );
    reflectedLight.indirectDiffuse *= mix( ${W.bauFuss}, 1.0, fuss ) * mix( ${W.bauWand}, 1.10, oben );
    reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3( 0.46, 0.33, 0.22 ) * smoothstep( 0.35, -0.5, fwLN.y ) * smoothstep( 5.0, 0.6, vFuss ) * smoothstep( 0.0, 0.5, vFuss ) * 0.7 * FW_AO;
    reflectedLight.indirectSpecular *= mix( 0.5, 1.0, fuss );
    fwForm = mix( ${W.bauDunkel}, ${W.bauHell}, smoothstep( -0.70, 0.80, fwSoN ) );
    vec3 fwV = normalize( vViewPosition );
    float kante = pow( 1.0 - saturate( dot( normalize( vNormal ) * faceDirection, fwV ) ), 3.0 ) * fwSoS * smoothstep( 0.0, 0.5, fwSoN );
    fwWarm = vec3( 1.10, 0.78, 0.48 ) * kante * ${W.bauKante} * ( 0.20 + diffuseColor.rgb );
  }`).replace('#include <common>', '#include <common>\nfloat fwForm = 1.0; vec3 fwWarm = vec3( 0.0 );').replace('#include <opaque_fragment>', 'outgoingLight = outgoingLight * fwForm + fwWarm;\n#include <opaque_fragment>');
}
