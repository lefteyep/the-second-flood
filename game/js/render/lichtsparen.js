// Licht je Bildpunkt günstiger, ohne dass man es sieht. Ersetzt beim Import three-Shaderbausteine EINMAL global, gilt also für Arena, Bauten und Figuren.
//  1. Punktlichter: volle Rechnung nur in Reichweite und auf zugewandten Flächen. Außerhalb war das Ergebnis schon immer genau null.
//  2. Sonne: abgewandte Flächen fragen die Schattenkarte nicht ab, ganz beschattete Flächen rechnen keinen Glanz.
//  3. Schatten: erst 8 der 16 Abfragen. Sind alle gleich, ist es Licht oder Schatten; nur an Schattenkanten folgen die übrigen 8. Die Kante ist ein lückenloses Zelt über 7x7 Kartenpunkte;
//     ihre Weichheit hängt damit am Kartenpunkt, shadow.radius wirkt nur noch mit ?altekante.
//  4. Kacheln: je 8x8 Punkte der Schattenkarte die geringste Tiefe. Liegt eine Fläche davor, ist sie sicher im Licht, und alle Abfragen entfallen. Ergebnis bitgleich.
// Zum Messen einzeln abschaltbar: ?sparlicht=aus oder ?sparlicht=verteilt,zellen,kacheln,ecken,dunst (ecken, dunst: Raumlicht in bild/bild.js; zellen: arena/arena-modul.js, nur beim Laden).
// Dazu createSchatten(): Schattenkarte genau auf den Bildausschnitt, im Raster der Karte verschoben, damit beim Schwenken nichts flimmert.
import * as THREE from 'three';
import './materials.js';                                   // zuerst: dessen Schattenfilter wird hier ersetzt

const wahl = new URLSearchParams(globalThis.location?.search || '').get('sparlicht');
/** verteilt = Schatten je Bild zur Hälfte statt jedes zweite Bild ganz; kacheln = siehe oben; zellen = grobe Schattennetze in kleineren Feldern; ecken, dunst = Raumlicht. Bis auf zellen jederzeit umschaltbar */
export const SPAR = Object.fromEntries(['verteilt', 'zellen', 'kacheln', 'ecken', 'dunst'].map(k => [k, wahl === null || wahl.split(',').includes(k)]));
const KACHEL = 8;
// Kein THREE.Texture: three würde sie sonst für jeden Stoff kopieren. So zeigen alle Stoffe auf dieselbe; R.properties kennt die echte Textur
const kachelTex = { version: 0, isRenderTargetTexture: true };

const C = THREE.ShaderChunk, ALT = /[?&]altekante/.test(globalThis.location?.search || '');   // ?altekante: Schattenkante wie bis 0.8.4, zum Vergleichen
function tausche(chunk, von, nach) { const s = C[chunk], i = s.indexOf(von); if (i < 0) { console.warn('lichtsparen: Stelle fehlt in ' + chunk + ': ' + von.slice(0, 50)); return; } C[chunk] = s.slice(0, i) + nach + s.slice(i + von.length); }
if (!C.__fwSpar) {
  C.__fwSpar = '';
  const RE = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );', L = 'lights_fragment_begin';
  tausche(L, 'IncidentLight directLight;', `IncidentLight directLight;
#ifdef FW_WRAP
  const float fwUm = FW_WRAP;
#else
  const float fwUm = 0.0;
#endif`);
  // Punktlichter stehen im Baustein vor Spot und Sonne, der erste RE_Direct gehört also zu ihnen
  tausche(L, '\tPointLight pointLight;', '\tPointLight pointLight; vec3 fwD; float fwQ;');
  tausche(L, 'getPointLightInfo( pointLight, geometryPosition, directLight );', `fwD = pointLight.position - geometryPosition; fwQ = dot( fwD, fwD );
    if ( ( pointLight.distance <= 0.0 || fwQ < pointLight.distance * pointLight.distance ) && pointLight.color.r + pointLight.color.g + pointLight.color.b > 0.0 && dot( geometryNormal, fwD ) > - fwUm * sqrt( fwQ ) ) {
    getPointLightInfo( pointLight, geometryPosition, directLight );`);
  tausche(L, RE, RE + '\n    }');
  tausche(L, 'getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n    if ( dot( geometryNormal, directLight.direction ) > - fwUm ) {');
  { const s = C[L], i = s.lastIndexOf(RE, s.indexOf('NUM_RECT_AREA_LIGHTS > 0')); C[L] = s.slice(0, i) + 'if ( directLight.color.r > 0.0 ) ' + RE + '\n    }' + s.slice(i + RE.length); }
  for (const k of ['lambert', 'phong', 'standard', 'toon', 'physical']) THREE.ShaderLib[k].uniforms.fwKachel = { value: kachelTex };
  C.lights_pars_begin += `
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  uniform highp sampler2D fwKachel;
  bool fwFrei( vec4 c, float bias ) { ivec2 k = ivec2( floor( c.xy * vec2( textureSize( fwKachel, 0 ) ) ) ); return any( lessThan( c.xy, vec2( 0.0 ) ) ) || any( greaterThanEqual( c.xy, vec2( 1.0 ) ) ) || c.z + bias <= texelFetch( fwKachel, k, 0 ).r; }
#endif`;
  tausche(L, 'getShadow( directionalShadowMap[ i ]', '! fwFrei( vDirectionalShadowCoord[ i ], directionalLightShadow.shadowBias ) ? getShadow( directionalShadowMap[ i ]');
  tausche(L, 'vDirectionalShadowCoord[ i ] ) : 1.0;', 'vDirectionalShadowCoord[ i ] ) : 1.0 : 1.0;');
  // Früher ein festes 4x4-Raster mit 1,2 bis 1,8 Kartenpunkten Abstand: die Lücken dazwischen gaben nah am Boden feine waagerechte Kammlinien (die Karte liegt längs der Bildbreite)
  const s = C.shadowmap_pars_fragment, a = s.indexOf('shadow = 0.0;\n      for ( int j = 0;'), b = s.indexOf('vec2 fwEdge', a), e = s.indexOf('shadow = mix( 1.0, shadow, fwEdge.x * fwEdge.y );', b);
  if (a < 0 || b < 0 || e < 0) console.warn('lichtsparen: Schattenfilter nicht gefunden');
  else C.shadowmap_pars_fragment = s.slice(0, a) + `
${ ALT ? `      #define FW_S( x, y, w ) w * textureLod( shadowMap, vec3( shadowCoord.xy + vec2( x, y ) * radius, shadowCoord.z ), 0.0 )
      shadow = FW_S( -1.5, -1.5, 0.0289 ) + FW_S( 0.5, -1.5, 0.0561 ) + FW_S( -0.5, -0.5, 0.1089 ) + FW_S( 1.5, -0.5, 0.0561 )
             + FW_S( -1.5, 0.5, 0.0561 ) + FW_S( 0.5, 0.5, 0.1089 ) + FW_S( -0.5, 1.5, 0.0561 ) + FW_S( 1.5, 1.5, 0.0289 );
      if ( shadow > 0.0001 && shadow < 0.4999 )
        shadow += FW_S( -0.5, -1.5, 0.0561 ) + FW_S( 1.5, -1.5, 0.0289 ) + FW_S( -1.5, -0.5, 0.0561 ) + FW_S( 0.5, -0.5, 0.1089 )
                + FW_S( -0.5, 0.5, 0.1089 ) + FW_S( 1.5, 0.5, 0.0561 ) + FW_S( -1.5, 1.5, 0.0289 ) + FW_S( 0.5, 1.5, 0.0561 );
      else shadow *= 2.0;` : `      // Zelt über 7x7 Kartenpunkte aus 16 Abfragen, deren Orte und Gewichte mit der Lage im Kartenpunkt wandern (Castaño, The Witness): lückenlos, daher keine Stufen
      vec2 fwU = shadowCoord.xy * shadowMapSize + 0.5, fwB = floor( fwU ), fwF = fwU - fwB; fwB = ( fwB - 0.5 ) * texelSize;
      vec4 fwWx = vec4( 6.0 - 5.0 * fwF.x, 28.0 - 11.0 * fwF.x, 17.0 + 11.0 * fwF.x, 1.0 + 5.0 * fwF.x ), fwWy = vec4( 6.0 - 5.0 * fwF.y, 28.0 - 11.0 * fwF.y, 17.0 + 11.0 * fwF.y, 1.0 + 5.0 * fwF.y );
      vec4 fwX = fwB.x + ( vec4( 5.0 - 4.0 * fwF.x, 16.0 - 4.0 * fwF.x, 5.0 + 7.0 * fwF.x, fwF.x ) / fwWx + vec4( - 3.0, - 1.0, 1.0, 3.0 ) ) * texelSize.x;
      vec4 fwY = fwB.y + ( vec4( 5.0 - 4.0 * fwF.y, 16.0 - 4.0 * fwF.y, 5.0 + 7.0 * fwF.y, fwF.y ) / fwWy + vec4( - 3.0, - 1.0, 1.0, 3.0 ) ) * texelSize.y;
      #define FW_S( i, j ) fwWx[ i ] * fwWy[ j ] * textureLod( shadowMap, vec3( fwX[ i ], fwY[ j ], shadowCoord.z ), 0.0 )
      // zuerst die vier schweren in der Mitte und die vier Ecken: einig heißt ganz Licht oder ganz Schatten, was dann noch fehlen kann, wiegt höchstens 6 %
      float fwHalb = ( fwWx.y + fwWx.z ) * ( fwWy.y + fwWy.z ) + ( fwWx.x + fwWx.w ) * ( fwWy.x + fwWy.w );
      shadow = FW_S( 1, 1 ) + FW_S( 2, 1 ) + FW_S( 1, 2 ) + FW_S( 2, 2 ) + FW_S( 0, 0 ) + FW_S( 3, 0 ) + FW_S( 0, 3 ) + FW_S( 3, 3 );
      if ( shadow > 0.01 && shadow < fwHalb - 0.01 )
        shadow = ( shadow + FW_S( 1, 0 ) + FW_S( 2, 0 ) + FW_S( 0, 1 ) + FW_S( 3, 1 ) + FW_S( 0, 2 ) + FW_S( 3, 2 ) + FW_S( 1, 3 ) + FW_S( 2, 3 ) ) / 2704.0;
      else shadow = step( 1.0, shadow );` }
      vec2 fwEdge = smoothstep( vec2( 0.0 ), vec2( 0.015 ), min( shadowCoord.xy, 1.0 - shadowCoord.xy ) );
      ` + s.slice(e);
}

const STUFE = 1.08, RAND = 1.09, TIEFE = 160, RUHE = 12;
/**
 * Schatten der Sonne. Feste Dinge (Arena, Kasernen) liegen in einem Vorrat und werden nur gezeichnet, wo Neues ins Bild kommt oder sich etwas ändert.
 * Alles Bewegte (Figuren, drehende Brücke, wachsende oder einstürzende Kasernen) kommt bei jeder Erneuerung frisch dazu. Was sich bewegt, erkennt der Baustein selbst.
 *   passe(kamera, {x,z,d}, neu)  einmal je Bild vor dem Zeichnen
 *   mesh.userData.festerSchatten = true  mit layers.set(1): grobes Ersatznetz, das nur in den festen Schatten kommt
 *   stand.rollen = false         Vorrat beim Schwenken ganz neu statt streifenweise (falls eine Grafikkarte das Verschieben nicht kann)
 *   SPAR.verteilt                Die Schattenkarte ist in zwei Hälften geteilt, jedes Bild erneuert eine. Jeder Schatten ist so frisch wie vorher (jedes zweite Bild), aber kein Bild
 *                                trägt die ganze Arbeit. Figuren über der Trennlinie zählen zu beiden Hälften. Wandert der Ausschnitt, bekommt der Vorrat ihn schon ein Bild früher
 *   stand.vorrat = false         alles immer neu zeichnen (zum Vergleichen)
 */
export function createSchatten({ R, scene, sun, richtung, lite = false }) {
  const s = sun.shadow, o = s.camera, N = lite ? 1536 : 3072, SM = R.shadowMap, gl = R.getContext(), r = new THREE.Vector3(), u = new THREE.Vector3(), p = new THREE.Vector3(), q = new THREE.Vector3();
  const karte = () => { // 16 Bit reichen: 320 m Tiefe in Schritten von 5 mm bei 10 cm Abstand (bias). Rot statt Farbe spart die Hälfte des Speichers
    const k = new THREE.WebGLRenderTarget(N, N, { format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), t = k.depthTexture = new THREE.DepthTexture(N, N, THREE.UnsignedShortType);
    t.format = THREE.DepthFormat; t.compareFunction = THREE.LessEqualCompare; t.minFilter = t.magFilter = THREE.LinearFilter; t.name = 'sonne.schatten'; R.initRenderTarget(k); ohneFarbe(k); return k; };
  /** three legt zu jeder Schattenkarte auch ein Farbbild an, das nie jemand liest (9 MB): abhängen und durch einen einzelnen Punkt ersetzen */
  function ohneFarbe(k) {
    const P = R.properties, S = R.state, b = P.get(k).__webglFramebuffer, t = P.get(k.texture), alt = t.__webglTexture; if (!b || !alt) return; S.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, null, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) { const n = t.__webglTexture = gl.createTexture(); S.bindTexture(gl.TEXTURE_2D, n); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R8, 1, 1); S.unbindTexture(); gl.deleteTexture(alt); }
    else gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, alt, 0);   // diese Karte will ein Farbbild
    S.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  s.mapSize.set(N, N); s.map?.dispose(); s.map = karte(); let vorrat = karte(), zweit = karte();      // zweit: dorthin wandert der Vorrat, wenn sich der Ausschnitt verschiebt, dann tauschen die beiden
  const f = { spar: SPAR, texel: 0, a: 0, b: 0, stufe: -99, vorrat: true, rollen: true, voll: 0, halb: 0, streifen: 0, erneuert: 0, fest: 0, bewegt: 0 };

  // ---------- Ausschnitt ----------
  let x0, x1, y0, y1;
  function strahl(cam, x, y, h, weit) { p.set(x, y, .5).unproject(cam).sub(cam.position).normalize(); let l = p.y < -.02 ? (h - cam.position.y) / p.y : weit; l = Math.min(Math.max(l, 0), weit); q.copy(cam.position).addScaledVector(p, l); const a = q.dot(r), b = q.dot(u); if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; }
  const schiebe = (m, a, b, h) => a >= m - h && b <= m + h ? m : (m = b > m + h ? a + h * .97 : b - h * .97, m);   // so weit wie möglich in Fahrtrichtung, dann reicht der Ausschnitt länger
  const weichheit = (e, cam, ort) => { // Weichheit und Abstand in Metern wie bisher (Karte 4096 auf 2s Metern), unabhängig vom Raster
    const alt = 2 * (ort.d * Math.max(.72, .36 * cam.aspect * 1.12) + 6) / (lite ? 2048 : 4096); s.radius = 2.2 * alt / e; s.normalBias = alt * 1.2; };
  function ausschnitt(q) { // Lichtkamera auf den Ausschnitt { e, st, a, b } stellen
    const e = q.e; f.texel = e; f.stufe = q.st; f.a = q.a; f.b = q.b;
    o.left = o.bottom = -e * N / 2; o.right = o.top = e * N / 2; o.near = 1; o.far = TIEFE * 2; o.up.copy(u); o.updateProjectionMatrix(); s.bias = -.104 / (o.far - o.near);
    sun.target.position.copy(r).multiplyScalar(q.a).addScaledVector(u, q.b); sun.position.copy(sun.target.position).addScaledVector(richtung, TIEFE); sun.target.updateMatrixWorld(); sun.updateMatrixWorld(); }
  function waehle(x0, x1, y0, y1) { // bleibt so lange wie möglich beim jetzigen Ausschnitt
    const n = Math.log(Math.max(x1 - x0, y1 - y0) * RAND / N) / Math.log(STUFE); let st = f.stufe; if (n > st || n < st - 1.5) st = Math.ceil(n);
    const e = Math.pow(STUFE, st), h = e * N * .485; return { e, st, a: Math.round(schiebe(st === f.stufe ? f.a : (x0 + x1) / 2, x0, x1, h) / e) * e, b: Math.round(schiebe(st === f.stufe ? f.b : (y0 + y1) / 2, y0, y1, h) / e) * e }; }
  const gleich = q => q.st === f.stufe && q.a === f.a && q.b === f.b, vorher = [NaN, NaN, NaN, NaN]; let naechster = null, faellig = false;
  function passe(cam, ort, neu) {
    r.set(1, 0, 0).addScaledVector(richtung, -richtung.x).normalize(); u.crossVectors(richtung, r);      // Karte liegt längs der Bildbreite
    x0 = y0 = 1e9; x1 = y1 = -1e9; const weit = ort.d * 2.6 + 12, oben = Math.min(9, cam.position.y * .6), unten = -5 - 9 * Math.min(1, Math.max(0, (ort.d - 20) / 15)); for (const x of [-1, 1]) for (const y of [-1, 1]) for (const h of [oben, unten]) strahl(cam, x, y, h, weit);
    if (naechster) { ausschnitt(naechster); naechster = null; SM.needsUpdate = true; }      // im letzten Bild vorbereitet
    let q = waehle(x0, x1, y0, y1); if (neu || !gleich(q)) { ausschnitt(q); SM.needsUpdate = true; }
    else if (SPAR.verteilt && !SM.needsUpdate && f.vorrat && f.rollen) { const [a, b, c, d] = vorher; if (Math.abs(x0 - a) + Math.abs(x1 - b) + Math.abs(y0 - c) + Math.abs(y1 - d) < (x1 - x0) * .2) q = waehle(x0 + (x0 - a) * 1.5, x1 + (x1 - b) * 1.5, y0 + (y0 - c) * 1.5, y1 + (y1 - d) * 1.5); if (!isNaN(q.a + q.b) && !gleich(q)) naechster = q; }      // geht es so weiter, reicht der Ausschnitt im nächsten Bild nicht mehr
    vorher[0] = x0; vorher[1] = x1; vorher[2] = y0; vorher[3] = y1; weichheit(f.texel, cam, ort); faellig = SPAR.verteilt;
  }

  // ---------- Wer wirft Schatten, und was davon steht still ----------
  const werfer = new Map(), immer = []; let gilt = false, zaehler = 0, va = 0, vb = 0, vs = 0;
  const sichtbar = m => { for (let k = m; k; k = k.parent) { if (!k.visible) return false; if (k === scene) return true; } return false; };
  // Eigener Tiefenstoff mit eigenem Shader heißt: das Netz bewegt sich im Shader (Figuren). Ein gewöhnlicher (render/vorwaermen.js) ändert nichts
  const biegt = m => { const c = m.customDepthMaterial; return !!c && (!c.isMeshDepthMaterial || Object.hasOwn(c, 'onBeforeCompile')); };
  function suche() {
    for (const w of werfer.values()) w.da = false; immer.length = 0;
    scene.traverse(m => { if (!m.isMesh || !m.castShadow) return; if (biegt(m) || m.layers.mask && !(m.layers.mask & 1) && !m.userData.festerSchatten) { immer.push(m); return; } const w = werfer.get(m); if (w) w.da = true; else werfer.set(m, { m, da: true, fest: false, neu: true, ruhe: 0, sicht: false, e: new Float32Array(9), v: -1, k: new THREE.Sphere() }); });
    for (const [m, w] of werfer) if (!w.da) { if (w.fest) loesche(w); werfer.delete(m); }
  }
  const ORTE = [0, 2, 4, 5, 8, 10, 12, 13, 14];
  function geaendert(w) { const m = w.m, a = m.matrixWorld.elements, v = m.isInstancedMesh ? m.instanceMatrix.version * 4096 + m.count : 0; let x = v !== w.v; w.v = v; for (let i = 0; i < 9; i++) { const y = Math.fround(a[ORTE[i]]); if (y !== w.e[i]) { w.e[i] = y; x = true; } } return x; }
  // Rechteck im Vorrat (Bildpunkte), in dem etwas verschwunden ist
  const loch = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 };
  function loesche(w) { const x = (w.k.center.dot(r) - va) / vs + N / 2, y = (w.k.center.dot(u) - vb) / vs + N / 2, k = w.k.radius / vs + 2; if (x + k < 0 || y + k < 0 || x - k > N || y - k > N) return; loch.x0 = Math.min(loch.x0, x - k); loch.x1 = Math.max(loch.x1, x + k); loch.y0 = Math.min(loch.y0, y - k); loch.y1 = Math.max(loch.y1, y + k); }
  function lege(w) { const m = w.m; if (m.isInstancedMesh) { if (!m.boundingSphere) m.computeBoundingSphere(); w.k.copy(m.boundingSphere); } else { if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); w.k.copy(m.geometry.boundingSphere); } w.k.applyMatrix4(m.matrixWorld); w.fest = true; }

  // ---------- Zeichnen ----------
  const wurzel = new THREE.Object3D(), feld = new THREE.Frustum(), pm = new THREE.Matrix4(), teil = new THREE.OrthographicCamera(), eins = new THREE.Vector2(1, 1), ganz = new THREE.Vector4(0, 0, 1, 1), leer = () => {}; wurzel.layers.disableAll();
  const licht = { shadow: { mapSize: s.mapSize, map: null, camera: o, autoUpdate: true, needsUpdate: false, getFrameExtents: () => eins, getViewportCount: () => 1, getViewport: () => ganz, getCamera: () => o, getFrustum: () => feld, updateMatrices: leer } }, lichter = [licht], echt = SM.render;
  function male(ziel, liste, cam, a, b, c, d, wischen) { // Rechteck a..c, b..d in Bildpunkten
    if (c <= a || d <= b || !liste.length && !wischen) return; const e = f.texel; teil.left = o.left + a * e; teil.right = o.left + c * e; teil.bottom = o.bottom + b * e; teil.top = o.bottom + d * e; teil.near = o.near; teil.far = o.far; teil.updateProjectionMatrix(); feld.setFromProjectionMatrix(pm.multiplyMatrices(teil.projectionMatrix, o.matrixWorldInverse));
    ziel.scissorTest = true; ziel.scissor.set(a, b, c - a, d - b); licht.shadow.map = ziel; wurzel.children = liste; const wisch = R.clear; if (!wischen) R.clear = leer;
    try { SM.needsUpdate = true; echt.call(SM, lichter, wurzel, cam); } finally { R.clear = wisch; ziel.scissorTest = false; }
  }
  const fb = k => R.properties.get(k).__webglFramebuffer;
  function spalten(von, nach, a, c) { R.state.setScissorTest(false); R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, fb(von)); R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb(nach)); gl.blitFramebuffer(a, 0, c, N, a, 0, c, N, gl.DEPTH_BUFFER_BIT, gl.NEAREST); }
  function kopie(von, nach, dx = 0, dy = 0) { // Inhalt wandert um dx, dy
    R.state.setScissorTest(false); R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, fb(von)); R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb(nach)); const a = Math.max(0, -dx), b = Math.max(0, -dy), c = N - Math.max(0, dx), d = N - Math.max(0, dy);
    gl.blitFramebuffer(a, b, c, d, a + dx, b + dy, c + dx, d + dy, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
  }
  const liste = [], neue = [], beweg = [];
  /** wer ist da, was hat sich geändert */
  function sammle() {
    if (!gilt || zaehler++ % (SPAR.verteilt ? 40 : 20) === 0) suche(); const alles = !f.vorrat || !gilt;
    loch.x0 = loch.y0 = 1e9; loch.x1 = loch.y1 = -1e9; liste.length = neue.length = beweg.length = 0;
    for (const w of werfer.values()) {
      const da = w.m.layers.test(o.layers) && sichtbar(w.m), anders = geaendert(w) || da !== w.sicht; w.sicht = da;
      if (anders) { if (w.fest) { loesche(w); w.fest = false; } w.ruhe = w.neu && alles ? RUHE : 0; w.neu = false; }
      if (!da) continue;
      if (!w.fest && w.ruhe++ >= RUHE) { lege(w); neue.push(w.m); }
      (w.fest ? liste : beweg).push(w.m);
    }
    f.fest = liste.length; f.bewegt = beweg.length; for (const m of immer) if (sichtbar(m)) beweg.push(m);
  }
  /** Vorrat auf den eingestellten Ausschnitt bringen */
  function fuelle(cam) {
    const e = f.texel;
    if (!gilt || e !== vs) { male(vorrat, liste, cam, 0, 0, N, N, true); f.voll++; }
    else {
      const dx = Math.round((va - f.a) / e), dy = Math.round((vb - f.b) / e); let ganzNeu = !f.rollen && !!(dx || dy) || Math.abs(dx) > N * .8 || Math.abs(dy) > N * .8;
      if (loch.x1 > loch.x0) { loch.x0 = Math.max(0, Math.floor(loch.x0 + dx)); loch.y0 = Math.max(0, Math.floor(loch.y0 + dy)); loch.x1 = Math.min(N, Math.ceil(loch.x1 + dx)); loch.y1 = Math.min(N, Math.ceil(loch.y1 + dy)); if ((loch.x1 - loch.x0) * (loch.y1 - loch.y0) > N * N * .6) ganzNeu = true; }
      if (ganzNeu) { male(vorrat, liste, cam, 0, 0, N, N, true); f.voll++; }
      else {
        if (dx || dy) { kopie(vorrat, zweit, dx, dy); [vorrat, zweit] = [zweit, vorrat]; f.streifen++;
          if (dx) male(vorrat, liste, cam, dx > 0 ? 0 : N + dx, 0, dx > 0 ? dx : N, N, true);
          if (dy) male(vorrat, liste, cam, 0, dy > 0 ? 0 : N + dy, N, dy > 0 ? dy : N, true); }
        male(vorrat, liste, cam, loch.x0, loch.y0, loch.x1, loch.y1, true);
        if (neue.length) male(vorrat, neue, cam, 0, 0, N, N, false);
      }
    }
    loch.x0 = loch.y0 = 1e9; loch.x1 = loch.y1 = -1e9; neue.length = 0; gilt = true; va = f.a; vb = f.b; vs = e;
  }

  // ---------- Hälften ----------
  let links = false, kante = -1; const orte = [];      // kante = Trennlinie des letzten halben Bildes (Bildpunkte), -1 = Karte ist ganz frisch
  // Wo steht eine Figur in der Karte? Mitte und Reichweite längs der Bildbreite, großzügig: Waffe und Sturz zählen mit
  const wo = (D, i, z) => (D[i] * r.x + (D[i + 1] + z * .5) * r.y + D[i + 2] * r.z - f.a) / f.texel + N / 2, reicht = (z, i, D) => (z * D[i + 7] + .5) / f.texel;
  function mitte() { orte.length = 0; for (const m of immer) { const l = m.userData.schicht; if (!l?.mesh.visible) continue; const n = l.n, D = l.data, S = D.length / l.cap; for (let j = 0; j < n; j++) orte.push(wo(D, j * S, m.userData.reichweite || 3)); } if (!orte.length) return N / 2; orte.sort((a, b) => a - b); return orte[orte.length >> 1]; }
  /** Figuren, die in die Spalten a bis c ragen, nach vorn holen und nur sie zeichnen */
  function teile(a, c) { for (const m of immer) { const l = m.userData.schicht; if (!l) continue; const D = l.data, S = D.length / l.cap, z = m.userData.reichweite || 3; let n = 0;
    for (let j = 0; j < l.n; j++) { const i = j * S, x = wo(D, i, z), w = reicht(z, i, D); if (x + w < a || x - w > c) continue; if (n < j) for (let k = 0, p = n * S; k < S; k++, p++) { const t = D[p]; D[p] = D[i + k]; D[i + k] = t; } n++; }
    l.buf.version++; m.geometry.instanceCount = n; } }
  const ganze = () => { for (const m of immer) { const l = m.userData.schicht; if (l) m.geometry.instanceCount = l.n; } };

  // ---------- Kacheln ----------
  const K = N / KACHEL, kachel = createKacheln(R, N); let kachelAn = false;
  // So weit (Kartenpunkte) greift der Schattenfilter um einen Bildpunkt herum: das Zelt höchstens 4, unabhängig vom Radius. Muss in eine Kachel passen, denn abgedeckt sind nur die acht Nachbarn
  function kacheln(a, c) { const an = SPAR.kacheln && (ALT ? s.radius * 1.5 + 1 : 4) <= KACHEL; if (an) kachel.baue(s.map, kachelAn ? Math.max(0, Math.floor(a / KACHEL) - 1) : 0, kachelAn ? Math.min(K, Math.ceil(c / KACHEL) + 1) : K); else if (kachelAn) kachel.leere(); kachelAn = an; }

  function zeichne(cam, voll) {
    s.updateMatrices(sun); const ziel = R.getRenderTarget(); sammle();
    const farbe = R.state.buffers.color; farbe.setMask(false); farbe.setLocked(true);      // nur Tiefe schreiben
    let a = 0, c = N;
    try {
      if (!f.vorrat) { male(s.map, liste, cam, 0, 0, N, N, true); male(s.map, beweg, cam, 0, 0, N, N, false); gilt = true; vs = 0; kante = -1; }
      else if (voll || !gilt || f.texel !== vs || va !== f.a || vb !== f.b) { fuelle(cam); kopie(vorrat, s.map); male(s.map, beweg, cam, 0, 0, N, N, false); kante = -1; }
      else {
        fuelle(cam); links = !links; let m = Math.round(Math.min(.8, Math.max(.2, mitte() / N)) * K) * KACHEL;
        if (kante >= 0) m = links ? Math.max(m, kante) : Math.min(m, kante); kante = m; if (links) c = m; else a = m;      // die Linie wandert nur so, dass nie ein Streifen länger als ein Bild wartet
        spalten(vorrat, s.map, a, c); teile(a, c); male(s.map, beweg, cam, a, 0, c, N, false); ganze(); f.halb++;
        if (naechster) { const jetzt = { e: f.texel, st: f.stufe, a: f.a, b: f.b }; ausschnitt(naechster); s.updateMatrices(sun); fuelle(cam); ausschnitt(jetzt); s.updateMatrices(sun); }
      }
      f.erneuert++;
    } finally { farbe.setLocked(false); farbe.setMask(true); }
    kacheln(a, c); R.setRenderTarget(ziel); SM.needsUpdate = false; faellig = false;
  }
  SM.render = function (lights, sc, cam) { if (sc !== scene) return echt.call(SM, lights, sc, cam); if (SM.enabled && (SM.needsUpdate || faellig)) zeichne(cam, SM.needsUpdate); };
  return { stand: f, passe, weg() { SM.render = echt; kachel.weg(); for (const k of [vorrat, zweit]) { k.depthTexture.dispose(); k.dispose(); } werfer.clear(); immer.length = 0; } };
}

/** Geringste Tiefe je Kachel samt ihren acht Nachbarn; damit ist jede Abfrage im Umkreis einer Kachelbreite abgedeckt. Eigene kleine Programme, weil three mitten im Bild steckt */
function createKacheln(R, N) {
  const gl = R.getContext(), S = R.state, K = N / KACHEL, tex = [0, 1].map(() => { const t = gl.createTexture(); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R32F, K, K); for (const [k, v] of [['MIN_FILTER', 'NEAREST'], ['MAG_FILTER', 'NEAREST'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl[v]); return t; });
  const fbs = tex.map(t => { const b = gl.createFramebuffer(); S.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return b; });
  const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE, vao = gl.createVertexArray(), roh = gl.createSampler(); for (const k of ['MIN_FILTER', 'MAG_FILTER']) gl.samplerParameteri(roh, gl['TEXTURE_' + k], gl.NEAREST); gl.samplerParameteri(roh, gl.TEXTURE_COMPARE_MODE, gl.NONE);
  const programm = rumpf => { const p = gl.createProgram(); for (const [a, q] of [[gl.VERTEX_SHADER, 'void main(){ gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.); }'], [gl.FRAGMENT_SHADER, 'precision highp float; precision highp int; uniform highp sampler2D t; out vec4 o; void main(){ ivec2 i=ivec2(gl_FragCoord.xy); float m=1.; ' + rumpf + ' o=vec4(m,0.,0.,1.); }']]) { const h = gl.createShader(a); gl.shaderSource(h, '#version 300 es\n' + q); gl.compileShader(h); gl.attachShader(p, h); gl.deleteShader(h); } gl.linkProgram(p); return p; };
  const p1 = programm(`i*=${KACHEL}; for(int y=0;y<${KACHEL};y++) for(int x=0;x<${KACHEL};x++) m=min(m,texelFetch(t,i+ivec2(x,y),0).r);`), p2 = programm(`for(int y=-1;y<2;y++) for(int x=-1;x<2;x++) m=min(m,texelFetch(t,clamp(i+ivec2(x,y),0,${K - 1}),0).r);`), P = R.properties, rect = new THREE.Vector4();
  const zeige = t => { P.get(kachelTex).__webglTexture = t; };
  function leere() { S.setScissorTest(false); S.bindFramebuffer(gl.FRAMEBUFFER, fbs[1]); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); }
  const lauf = (p, ziel, quelle, a, c) => { S.bindFramebuffer(gl.FRAMEBUFFER, fbs[ziel]); S.scissor(rect.set(a, 0, c - a, K)); S.useProgram(p); S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, quelle); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  leere(); S.bindFramebuffer(gl.FRAMEBUFFER, null); zeige(tex[1]);
  return { leere, baue(karte, a, c) { // Spalten a bis c der Kacheln
      if (!ok) return; const v = gl.getParameter(gl.VERTEX_ARRAY_BINDING), S2 = S.buffers; S.setBlending(THREE.NoBlending); S2.depth.setTest(false); S.disable(gl.CULL_FACE); S.viewport(rect.set(0, 0, K, K)); S.setScissorTest(true); gl.bindVertexArray(vao);
      gl.bindSampler(0, roh); lauf(p1, 0, P.get(karte.depthTexture).__webglTexture, a, c); gl.bindSampler(0, null); lauf(p2, 1, tex[0], a, c);
      gl.bindVertexArray(v); S.setScissorTest(false); S2.depth.setTest(true); },
    weg() { leere(); S.bindFramebuffer(gl.FRAMEBUFFER, null); zeige(undefined); for (const t of tex) gl.deleteTexture(t); for (const b of fbs) gl.deleteFramebuffer(b); gl.deleteProgram(p1); gl.deleteProgram(p2); gl.deleteSampler(roh); gl.deleteVertexArray(vao); } };
}
