// Lager: Dateien, die nicht mehr auf die Spielseite passen (die drei neuen Völker, volle Modelle der Auftritte), liegen auf einer zweiten Seite und kommen über deren Einbettung in Stücken herüber.
// Schalter: Nur ein Bau mit globalThis.FW_LAGER = { slug, liste } (tools/lager.mjs) benutzt es. Ohne den Eintrag ist lager null, und nichts ändert sich.
// Jede Datei gilt erst, wenn Länge und SHA-256 stimmen. Antwortet das Lager nicht, bleiben die neuen Völker weg, und Auftritte zeigen das Kampfmodell; die vier alten Völker brauchen es zum Spielen nie.
const PLAN = globalThis.FW_LAGER, STUMM = 40000, wurzel = new URL('.', document.baseURI).href;      // STUMM: so lange darf eine Datei ohne ein einziges neues Stück bleiben
const ART = { glb: 'model/gltf-binary', json: 'application/json', webp: 'image/webp', mp3: 'audio/mpeg' };

function setze(ziel, ab, text) {      // Base64 an seinen Platz schreiben
  const t = ziel.subarray(ab); if (t.setFromBase64) { const r = t.setFromBase64(text); if (r.read !== text.length) throw new Error('Stück passt nicht'); return r.written; }
  const s = atob(text); if (s.length > t.length) throw new Error('Stück passt nicht'); for (let i = 0; i < s.length; i++) t[i] = s.charCodeAt(i); return s.length;
}
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');

function erstelle({ slug, liste, lokal }) {
  const voelker = Object.values(liste).some(v => v[3] === 'wahl'), da = new Map(), offen = new Map(), laeuft = new Map(), schlange = [], bilder = new Map(); let nr = 0, sicht = null, steht = false, tot = null, gehoert = 0, zugleich = 2, aktiv = 0;
  const ruf = () => ({ server: 'Artifacts', tool: 'render_artifact', editable: false, input: { slug, input: { want: [...offen].map(([n, o]) => [n, o.datei, o.b.length]) } } });
  const ende = grund => { if (tot) return; tot = new Error('Lager: ' + grund); console.warn(tot.message); for (const o of [...offen.values()]) o.nein(tot); for (const a of schlange.splice(0)) a.nein(tot); melde(false); };
  let melde; const bereit = new Promise(r => { melde = r; });
  function botschaft(m) {
    const v = m?.data ?? m; if (v?.ready) { steht = true; melde(true); return pumpe(); }
    const o = offen.get(v?.nr); if (!o) return; if (v.error) return o.nein(new Error(o.datei + ': ' + v.error));
    if (typeof v.d !== 'string' || !(v.i >= 0) || v.parts !== o.teile || v.size !== o.b.length || o.hat.has(v.i)) return;
    try { const soll = Math.min(o.je, o.b.length - v.i * o.je); if (setze(o.b, v.i * o.je, v.d) !== soll) throw new Error('Stück zu kurz'); } catch (e) { return o.nein(e); }
    o.hat.add(v.i); o.zuletzt = gehoert = performance.now(); o.stand?.(o.hat.size / o.teile); if (o.hat.size === o.teile) o.ja(o.b);
  }
  // Auf der Lagerseite selbst (Ansicht der drei Völker, schau.js) liegen die Dateien gleich nebenan
  const nebenan = async (pfad, stand) => { const r = await netz('f/' + liste[pfad][0]); if (!r.ok) throw new Error(liste[pfad][0] + ': ' + r.status); gehoert = performance.now(); const b = new Uint8Array(await r.arrayBuffer()); stand?.(1); return b; };
  const einmal = (pfad, stand) => lokal ? nebenan(pfad, stand) : new Promise((ja, nein) => {
    const [datei, size] = liste[pfad], je = 196608, n = ++nr, o = { datei, je, teile: Math.max(1, Math.ceil(size / je)), b: new Uint8Array(size), hat: new Set(), zuletzt: performance.now(), stand }; let uhr = 0;
    const zu = f => w => { clearInterval(uhr); offen.delete(n); f(w); }; o.ja = zu(ja); o.nein = zu(nein);
    uhr = setInterval(() => { if (document.hidden) o.zuletzt = performance.now(); else if (performance.now() - o.zuletzt > STUMM) o.nein(new Error(datei + ': keine Antwort')); }, 1000); offen.set(n, o); sicht.update(ruf());
  });
  async function lade(pfad, stand) {
    for (let v = 0; ; v++) try {
      const b = await einmal(pfad, stand); if (hex(await crypto.subtle.digest('SHA-256', b)) !== liste[pfad][2]) throw new Error(pfad + ': Prüfsumme stimmt nicht');
      const blob = new Blob([b], { type: ART[pfad.split('.').pop()] || 'application/octet-stream' }); da.set(pfad, blob); return blob;
    } catch (e) { if (tot || v >= 1 || performance.now() - gehoert > STUMM) throw e;      // Schweigt das Lager ganz, lohnt kein zweiter Versuch
      console.warn('Lager, zweiter Versuch: ' + e.message); }
  }
  function pumpe() { while (steht && !tot && aktiv < zugleich && schlange.length) { const a = schlange.shift(); aktiv++; lade(a.pfad, f => a.stand?.(f)).then(a.ja, a.nein).finally(() => { aktiv--; pumpe(); }); } }
  /** Datei als Blob; mehrere Fragen nach derselben Datei teilen sich eine Ladung */
  function hole(pfad, stand) {
    if (da.has(pfad)) return Promise.resolve(da.get(pfad)); if (tot) return Promise.reject(tot); if (laeuft.has(pfad)) return laeuft.get(pfad);
    const p = new Promise((ja, nein) => { schlange.push({ pfad, ja, nein, stand }); }); laeuft.set(pfad, p); p.catch(() => {}).finally(() => laeuft.delete(pfad)); pumpe(); return p;
  }
  /** alle Dateien einer Gruppe (Volk oder „wahl“); eilig: hinter dem Ladebild mehr zugleich, im Menü weniger, damit es dort flüssig bleibt */
  async function gruppe(name, { stand, eilig } = {}) {
    if (eilig !== undefined) { zugleich = eilig ? 4 : 2; pumpe(); } const l = Object.keys(liste).filter(p => liste[p][3] === name), alle = l.reduce((s, p) => s + liste[p][1], 0); if (!l.length) throw new Error('Lager: keine Gruppe ' + name);
    let fertig = 0; await Promise.all(l.map(p => hole(p).then(() => { fertig += liste[p][1]; stand?.(fertig / alle); })));
  }
  // Das Spiel holt weiter jede Datei an ihrem gewohnten Ort: Was im Lager liegt, kommt von dort
  const netz = globalThis.fetch.bind(globalThis);
  globalThis.fetch = (was, opt) => { const u = typeof was === 'string' || was instanceof URL ? new URL(was, wurzel).href.split(/[?#]/)[0] : '', p = u.startsWith(wurzel) ? decodeURIComponent(u.slice(wurzel.length)) : ''; return p && Object.hasOwn(liste, p) ? hole(p).then(b => new Response(b, { status: 200, headers: { 'content-type': b.type } }), e => { throw new TypeError(e.message); }) : netz(was, opt); };
  const wahl = (async () => {
    if (lokal) { steht = true; await gruppe('wahl', { eilig: true }); return true; }
    const embed = await globalThis.claude?.use?.('embed').catch(() => null); if (!embed) { ende('Einbetten geht hier nicht'); throw tot; }
    const el = document.createElement('div'); el.className = 'lager'; el.setAttribute('aria-hidden', 'true'); el.inert = true; el.style.cssText = 'position:fixed;right:0;bottom:0;width:2px;height:2px;overflow:hidden;opacity:.01;pointer-events:none;z-index:-1'; document.body.append(el);
    sicht = await embed.render(el, ruf()); if (!sicht?.update) { ende('keine Einbettung'); throw tot; } sicht.onMessage?.(botschaft); sicht.onStatus?.(s => { const w = s?.status || s; if (/blocked|error|denied/.test(w)) ende(w + ' ' + (s?.reason || '')); });
    if (!await bereit) throw tot; if (voelker) await gruppe('wahl'); return true;
  })(); wahl.catch(e => ende(e.message));
  return { voelker, kennt: p => Object.hasOwn(liste, p), wahl, gruppe, hole, ende, bild: p => { if (!bilder.has(p) && da.has(p)) bilder.set(p, URL.createObjectURL(da.get(p))); return bilder.get(p); }, hat: name => Object.keys(liste).every(p => liste[p][3] !== name || da.has(p)), get tot() { return tot; }, get stand() { return { da: da.size, offen: offen.size, wartet: schlange.length }; } };
}
export const lager = PLAN?.slug && PLAN.liste ? erstelle(PLAN) : null;
