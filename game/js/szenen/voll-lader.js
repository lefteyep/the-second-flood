// Lader für die vollen Modelle (über 300.000 Dreiecke). Nur die Szenen holen sie, die Schlacht rechnet nie mit ihnen.
//   const lader = createVollLader({ renderer });
//   lader.hole('HE_Captain')   -> Promise<Netz | null>   null = keine Datei da, dann bleibt das Kampfmodell
//   lader.schritt()            einmal je Bild: höchstens ein kleiner Arbeitsschritt (ein Paket entpacken oder ein Stück hochladen)
//   lader.frei(name)           nimmt das Netz wieder von der Karte
// Datei: assets/units/voll/<Name>.glb, ein Netz, gleiche Knochen und Ruhehaltung wie assets/units/<Name>.glb. Darum gelten alle Bewegungen
// des Kampfmodells unverändert, und seine Bilder liegen schon auf der Karte: geladen werden nur Punkte und Dreiecke (11 bis 18 MB auf der Karte).
import { entpackt } from '../render/luft.js';
import { SPARNETZ, ortBytes } from '../render/sparnetz.js';
import * as THREE from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

// Diese vollen Modelle gibt es (Dateigröße in MB). Yrsa (HE_Captain) und Nara stehen nicht darin: ihre Kampfdateien haben selbst 301.000 und 247.000 Dreiecke
export const VOLL = { HE_Anchor: 3.0, HE_Batur: 6.0, HE_Haldor: 4.1, HE_BladeDancer: 5.5, HE_Gaoler: 4.0, HE_GraveKing: 4.0, HE_Hekka: 7.0, HE_Huntress: 3.7, HE_Iva: 4.4, HE_MothSeer: 4.1, HE_Mourner: 4.3, HE_Rauk: 6.8, HE_Shaman: 7.1, HE_StormMage: 3.4, HE_Tarek: 5.9, HE_Varga: 5.4, HE_WarPriest: 3.6, HE_Warden: 4.3, HE_Warlord: 6.4, OR_Warrior: 6.1 };
const BASIS = new URL('../../assets/units/voll/', import.meta.url).href, STUECK = 768 * 1024, HOECHSTENS = 2;
const NAME = { POSITION: 'position', NORMAL: 'normal', TEXCOORD_0: 'uv', JOINTS_0: 'skinIndex', WEIGHTS_0: 'skinWeight' }, TEILE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, BYTES = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };

export function createVollLader({ renderer, basis = BASIS }) {
  const gl = renderer.getContext(), netze = new Map(), arbeit = [], leer = gl.createVertexArray();
  const stat = { schritte: 0, laengster: 0, bytes: 0 };

  function lies(buf) {
    const v = new DataView(buf); if (v.getUint32(0, true) !== 0x46546C67) throw new Error('keine glb-Datei'); const n = v.getUint32(12, true);
    return { g: JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin: new Uint8Array(buf, 28 + n, v.getUint32(20 + n, true)) };
  }
  /** ein Attribut: entpacken (ein Schritt), dann in Stücken hochladen */
  function* teil(g, bin, nr, ziel, setze, ort = false) {
    let a = g.accessors[nr]; const b = g.bufferViews[a.bufferView], m = b.extensions?.EXT_meshopt_compression, laenge = m ? m.count * m.byteStride : b.byteLength;
    let roh; if (m) { roh = new Uint8Array(laenge); MeshoptDecoder.decodeGltfBuffer(roh, m.count, m.byteStride, bin.subarray(m.byteOffset || 0, (m.byteOffset || 0) + m.byteLength), m.mode, m.filter); yield; } else roh = bin.subarray(b.byteOffset || 0, (b.byteOffset || 0) + laenge);
    let schritt = m?.byteStride || b.byteStride || 0; if (ort && SPARNETZ && a.componentType === 5126) { roh = ortBytes(roh.byteOffset % 4 ? roh.slice() : roh, schritt || 12); schritt = 8; a = { ...a, componentType: 5122, normalized: true }; yield; }
    const bytes = roh.byteLength, buf = gl.createBuffer(); setze(buf, a, schritt, bytes);
    // Dreiecke brauchen ihre eigene Bindungsart, und die hängt am gebundenen Netz: dafür kurz ein leeres nehmen, danach steht alles wie vorher
    const an = f => { const vor = gl.getParameter(gl.VERTEX_ARRAY_BINDING); if (ziel === gl.ELEMENT_ARRAY_BUFFER) gl.bindVertexArray(leer); gl.bindBuffer(ziel, buf); f(); gl.bindBuffer(ziel, null); if (ziel === gl.ELEMENT_ARRAY_BUFFER) gl.bindVertexArray(vor); };
    an(() => gl.bufferData(ziel, bytes, gl.STATIC_DRAW));
    for (let o = 0; o < bytes; o += STUECK) { an(() => gl.bufferSubData(ziel, o, roh, o, Math.min(STUECK, bytes - o))); stat.bytes += Math.min(STUECK, bytes - o); yield; }
  }
  function* baue(netz, buf) {
    const { g, bin } = lies(buf), p = g.meshes[0].primitives[0]; yield;
    const art = (attr, b, a, schritt) => { const gr = BYTES[a.componentType], n = TEILE[a.type]; return Object.assign(new THREE.GLBufferAttribute(b, a.componentType, schritt ? schritt / gr : n, gr, a.count, !!a.normalized), { name: attr }); };
    yield* teil(g, bin, p.indices, gl.ELEMENT_ARRAY_BUFFER, (b, a, s, n) => { netz.puffer.push(b); netz.bytes += n; netz.index = art('index', b, a, 0); });
    for (const k in p.attributes) if (NAME[k]) yield* teil(g, bin, p.attributes[k], gl.ARRAY_BUFFER, (b, a, s, n) => { netz.puffer.push(b); netz.bytes += n; netz.attribute[NAME[k]] = art(NAME[k], b, a, s); }, k === 'POSITION');
    netz.fuer = g.extras?.kampfDreiecke; netz.dreiecke = g.accessors[p.indices].count / 3; netz.punkte = g.accessors[p.attributes.POSITION].count; netz.bereit = true;
  }
  const api = {
    stat, get laeuft() { return arbeit.length > 0; }, get geladen() { return [...netze.values()].filter(n => n.bereit).map(n => n.name); }, get bytes() { let s = 0; for (const n of netze.values()) s += n.bytes; return s; },
    da: name => { const n = netze.get(name); return n?.bereit ? n : null; },
    hole(name) {
      if (!VOLL[name]) return Promise.resolve(null); let n = netze.get(name); if (n) return n.fertig; while (netze.size >= HOECHSTENS) api.frei(netze.keys().next().value);
      n = { name, bereit: false, weg: false, puffer: [], attribute: {}, index: null, dreiecke: 0, punkte: 0, bytes: 0 }; netze.set(name, n);
      n.fertig = (async () => {
        try {
          const r = await fetch(basis + name + '.glb'); if (!r.ok || !/gltf|octet/.test(r.headers.get('content-type') || 'octet')) throw new Error('fehlt'); const buf = await entpackt(r); await MeshoptDecoder.ready; if (n.weg) return null;
          await new Promise((ok, nein) => arbeit.push({ n, lauf: baue(n, buf), ok, nein })); return n.weg ? null : n;
        } catch (e) { if (e.message !== 'fehlt') console.warn('Volles Modell ' + name + ': ' + e.message); if (netze.get(name) === n) { api.frei(name); netze.set(name, { ...n, fehlt: true, puffer: [], bytes: 0 }); } return null; }
      })();
      return n.fertig;
    },
    /** höchstens ein Schritt je Aufruf; true = es gab etwas zu tun */
    schritt() {
      const a = arbeit[0]; if (!a) return false; if (a.n.weg) { arbeit.shift(); a.ok(); return true; } const t = performance.now();
      try { if (a.lauf.next().done) { arbeit.shift(); a.ok(); } } catch (e) { arbeit.shift(); a.nein(e); }
      const ms = performance.now() - t; stat.schritte++; if (ms > stat.laengster) stat.laengster = ms; return true;
    },
    /** alles sofort, hinter dem Ladebild; nach ms Millisekunden geht es ohne weiter, der Rest kommt dann Schritt für Schritt (langsame Leitung) */
    async sofort(name, ms = 4000) { const p = api.hole(name), t0 = performance.now(); let fertig = false; p.then(() => { fertig = true; }); while (!fertig && performance.now() - t0 < ms) { while (api.schritt()); await new Promise(r => setTimeout(r, 4)); } return api.da(name); },
    frei(name) { const n = netze.get(name); if (!n) return; netze.delete(name); n.weg = true; n.bereit = false; for (const b of n.puffer) gl.deleteBuffer(b); n.puffer.length = 0; n.bytes = 0; },
    leer() { for (const k of [...netze.keys()]) api.frei(k); },
  };
  return api;
}
