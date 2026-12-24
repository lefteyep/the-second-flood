// Licht je Bildpunkt günstiger, ohne dass man es sieht. Ersetzt beim Import three-Shaderbausteine EINMAL global, gilt also für Arena, Bauten und Figuren.
//  1. Punktlichter: volle Rechnung nur in Reichweite und auf zugewandten Flächen. Außerhalb war das Ergebnis schon immer genau null.
//  2. Sonne: abgewandte Flächen fragen die Schattenkarte nicht ab, ganz beschattete Flächen rechnen keinen Glanz.
//  3. Schatten: erst 8 der 16 Abfragen. Sind alle gleich, ist es Licht oder Schatten; nur an Schattenkanten folgen die übrigen 8.
// Dazu createSchatten(): Schattenkarte genau auf den Bildausschnitt, im Raster der Karte verschoben, damit beim Schwenken nichts flimmert.
import * as THREE from 'three';
import './materials.js';                                   // zuerst: dessen Schattenfilter wird hier ersetzt

const C = THREE.ShaderChunk;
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
  // 16 Abfragen im 4x4-Raster, Schachbrett zuerst: Ecken und Mitte sind je zur Hälfte dabei, auch dünne Schatten (Speere) fallen auf
  const s = C.shadowmap_pars_fragment, a = s.indexOf('shadow = 0.0;\n      for ( int j = 0;'), b = s.indexOf('vec2 fwEdge', a), e = s.indexOf('shadow = mix( 1.0, shadow, fwEdge.x * fwEdge.y );', b);
  if (a < 0 || b < 0 || e < 0) console.warn('lichtsparen: Schattenfilter nicht gefunden');
  else C.shadowmap_pars_fragment = s.slice(0, a) + `
      #define FW_S( x, y, w ) w * textureLod( shadowMap, vec3( shadowCoord.xy + vec2( x, y ) * radius, shadowCoord.z ), 0.0 )
      shadow = FW_S( -1.5, -1.5, 0.0289 ) + FW_S( 0.5, -1.5, 0.0561 ) + FW_S( -0.5, -0.5, 0.1089 ) + FW_S( 1.5, -0.5, 0.0561 )
             + FW_S( -1.5, 0.5, 0.0561 ) + FW_S( 0.5, 0.5, 0.1089 ) + FW_S( -0.5, 1.5, 0.0561 ) + FW_S( 1.5, 1.5, 0.0289 );
      if ( shadow > 0.0001 && shadow < 0.4999 )
        shadow += FW_S( -0.5, -1.5, 0.0561 ) + FW_S( 1.5, -1.5, 0.0289 ) + FW_S( -1.5, -0.5, 0.0561 ) + FW_S( 0.5, -0.5, 0.1089 )
                + FW_S( -0.5, 0.5, 0.1089 ) + FW_S( 1.5, 0.5, 0.0561 ) + FW_S( -1.5, 1.5, 0.0289 ) + FW_S( 0.5, 1.5, 0.0561 );
      else shadow *= 2.0;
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
  s.mapSize.set(N, N); s.map?.dispose(); s.map = karte(); const vorrat = karte();
  const f = { texel: 0, a: 0, b: 0, stufe: -99, vorrat: true, rollen: true, voll: 0, streifen: 0, erneuert: 0, fest: 0, bewegt: 0 };

  // ---------- Ausschnitt ----------
  let x0, x1, y0, y1;
  function strahl(cam, x, y, h, weit) { p.set(x, y, .5).unproject(cam).sub(cam.position).normalize(); let l = p.y < -.02 ? (h - cam.position.y) / p.y : weit; l = Math.min(Math.max(l, 0), weit); q.copy(cam.position).addScaledVector(p, l); const a = q.dot(r), b = q.dot(u); if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; }
  const schiebe = (m, a, b, h) => a >= m - h && b <= m + h ? m : (m = b > m + h ? a + h * .97 : b - h * .97, m);   // so weit wie möglich in Fahrtrichtung, dann reicht der Ausschnitt länger
  function passe(cam, ort, neu) {
    r.set(1, 0, 0).addScaledVector(richtung, -richtung.x).normalize(); u.crossVectors(richtung, r);      // Karte liegt längs der Bildbreite
    x0 = y0 = 1e9; x1 = y1 = -1e9; const weit = ort.d * 2.6 + 12, oben = Math.min(9, cam.position.y * .6), unten = -5 - 9 * Math.min(1, Math.max(0, (ort.d - 20) / 15)); for (const x of [-1, 1]) for (const y of [-1, 1]) for (const h of [oben, unten]) strahl(cam, x, y, h, weit);
    const n = Math.log(Math.max(x1 - x0, y1 - y0) * RAND / N) / Math.log(STUFE); let st = f.stufe; if (n > st || n < st - 1.5) st = Math.ceil(n);
    const e = Math.pow(STUFE, st), h = e * N * .485, a = Math.round(schiebe(st === f.stufe ? f.a : (x0 + x1) / 2, x0, x1, h) / e) * e, b = Math.round(schiebe(st === f.stufe ? f.b : (y0 + y1) / 2, y0, y1, h) / e) * e;
    // Weichheit und Abstand in Metern wie bisher (Karte 4096 auf 2s Metern), unabhängig vom Raster
    const alt = 2 * (ort.d * Math.max(.72, .36 * cam.aspect * 1.12) + 6) / (lite ? 2048 : 4096); s.radius = 2.2 * alt / e; s.normalBias = alt * 1.2;
    if (st === f.stufe && a === f.a && b === f.b && !neu) return;
    f.texel = e; f.stufe = st; f.a = a; f.b = b;
    o.left = o.bottom = -e * N / 2; o.right = o.top = e * N / 2; o.near = 1; o.far = TIEFE * 2; o.up.copy(u); o.updateProjectionMatrix(); s.bias = -.104 / (o.far - o.near);
    sun.target.position.copy(r).multiplyScalar(a).addScaledVector(u, b); sun.position.copy(sun.target.position).addScaledVector(richtung, TIEFE); sun.target.updateMatrixWorld(); sun.updateMatrixWorld(); SM.needsUpdate = true;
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
  function kopie(von, nach, dx = 0, dy = 0) { // Inhalt wandert um dx, dy
    R.state.setScissorTest(false); R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, fb(von)); R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb(nach)); const a = Math.max(0, -dx), b = Math.max(0, -dy), c = N - Math.max(0, dx), d = N - Math.max(0, dy);
    gl.blitFramebuffer(a, b, c, d, a + dx, b + dy, c + dx, d + dy, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
  }
  const liste = [], neue = [], beweg = [];
  function zeichne(cam) {
    s.updateMatrices(sun); const e = f.texel, ziel = R.getRenderTarget(); if (!gilt || zaehler++ % 20 === 0) suche();
    loch.x0 = loch.y0 = 1e9; loch.x1 = loch.y1 = -1e9; liste.length = neue.length = beweg.length = 0; const voll = !f.vorrat || !gilt || e !== vs;
    for (const w of werfer.values()) {
      const da = w.m.layers.test(o.layers) && sichtbar(w.m), anders = geaendert(w) || da !== w.sicht; w.sicht = da;
      if (anders) { if (w.fest) { loesche(w); w.fest = false; } w.ruhe = w.neu && !gilt ? RUHE : 0; w.neu = false; }
      if (!da) continue;
      if (!w.fest && w.ruhe++ >= RUHE) { lege(w); neue.push(w.m); }
      (w.fest ? liste : beweg).push(w.m);
    }
    f.fest = liste.length; f.bewegt = beweg.length; for (const m of immer) if (sichtbar(m)) beweg.push(m);
    const farbe = R.state.buffers.color; farbe.setMask(false); farbe.setLocked(true);      // nur Tiefe schreiben
    try {
      if (!f.vorrat) { male(s.map, liste, cam, 0, 0, N, N, true); gilt = true; vs = 0; }
      else {
        if (voll) { male(vorrat, liste, cam, 0, 0, N, N, true); f.voll++; }
        else {
          const dx = Math.round((va - f.a) / e), dy = Math.round((vb - f.b) / e); let ganzNeu = !f.rollen && !!(dx || dy) || Math.abs(dx) > N * .8 || Math.abs(dy) > N * .8;
          if (loch.x1 > loch.x0) { loch.x0 = Math.max(0, Math.floor(loch.x0 + dx)); loch.y0 = Math.max(0, Math.floor(loch.y0 + dy)); loch.x1 = Math.min(N, Math.ceil(loch.x1 + dx)); loch.y1 = Math.min(N, Math.ceil(loch.y1 + dy)); if ((loch.x1 - loch.x0) * (loch.y1 - loch.y0) > N * N * .6) ganzNeu = true; }
          if (ganzNeu) { male(vorrat, liste, cam, 0, 0, N, N, true); f.voll++; }
          else {
            if (dx || dy) { kopie(vorrat, s.map); kopie(s.map, vorrat, dx, dy); f.streifen++;
              if (dx) male(vorrat, liste, cam, dx > 0 ? 0 : N + dx, 0, dx > 0 ? dx : N, N, true);
              if (dy) male(vorrat, liste, cam, 0, dy > 0 ? 0 : N + dy, N, dy > 0 ? dy : N, true); }
            male(vorrat, liste, cam, loch.x0, loch.y0, loch.x1, loch.y1, true);
            if (neue.length) male(vorrat, neue, cam, 0, 0, N, N, false);
          }
        }
        gilt = true; va = f.a; vb = f.b; vs = e; kopie(vorrat, s.map);
      }
      male(s.map, beweg, cam, 0, 0, N, N, false); f.erneuert++;
    } finally { farbe.setLocked(false); farbe.setMask(true); R.setRenderTarget(ziel); SM.needsUpdate = false; }
  }
  SM.render = function (lights, sc, cam) { if (sc !== scene) return echt.call(SM, lights, sc, cam); if (SM.enabled && SM.needsUpdate) zeichne(cam); };
  return { stand: f, passe, weg() { SM.render = echt; vorrat.depthTexture.dispose(); vorrat.dispose(); werfer.clear(); immer.length = 0; } };
}
