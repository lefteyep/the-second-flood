// Ansicht der drei neuen Völker: jede Figur in ihrer Ecke der Arena drehen, näher holen, gehen und schlagen lassen, Auftritte der Helden ansehen.
// Läuft nur, wenn globalThis.FW_SCHAU gesetzt ist. Das macht die Lagerseite (tools/lager-seite.html), wenn sie jemand selbst öffnet statt über das Spiel.
import { gepackt } from './render/kompakt.js';
import { sanft } from './render/luft.js';
import { T } from './texte/index.js';
import { h } from './ui/dom.js';
import { heroInfo, heroName, raceInfo, unitName } from './ui/texts.js';
import { heightAt } from './shared/map.js';
import { DAZU } from './render/ersatz.js';

const VOLK = ['Tideshell', 'Bronzehorn', 'Dunefang'], TICK = .05, D2R = Math.PI / 180, clamp = (v, a, b) => v < a ? a : v > b ? b : v, misch = (a, b, k) => a + (b - a) * k;
const BREIT = { BH_TentOx: 4.6, SU_Zeltochse: 5.6, DF_WarMastodon: 5, TS_HarpoonCrab: 5, BH_OxRider: 3.4, TS_CrabRider: 3.4 };

export async function schau({ app, ui, lager }) {
  document.body.classList.add('schau'); document.head.append(h('link', { rel: 'stylesheet', href: 'css/schau.css' })); if (lager) await lager.wahl;
  await app.start({ manual: true, hints: false, teamSize: 1, team: 0, race: VOLK[0], hero: app.data.race[VOLK[0]].heroes[0], seed: 7, races: { 3: VOLK[1], 6: VOLK[2], 9: VOLK[0] } });
  const f = window.__fw, { view, sim: s, regie, settings } = f; if (!s) return;      // die Fehlerseite steht dann schon da
  ui.style.display = 'none'; view.bars = 'off'; for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0;

  // ---------- Aufstellung: hinten die Truppen, vorn die Helden, alle mit dem Rücken zur eigenen Halle ----------
  const typen = r => ({ truppen: [...s.data.race[r].units || Object.values(s.data.units).filter(u => u.Race === r).map(u => u.Name)], helden: app.data.race[r].heroes });
  const orte = VOLK.map((r, team) => {
    const b = s.barracks.find(q => q.team === team), l = Math.hypot(b.x, b.z), n = { x: -b.x / l, z: -b.z / l }; b.tier = 5;
    return { r, team, b, n, w: Math.atan2(n.x, n.z), liste: [], da: null };
  });
  async function stelle(o, sag) {      // die Figuren eines Volkes laden und aufstellen, einmal
    return o.da ||= (async () => {
      const { truppen, helden } = typen(o.r), alle = [...truppen, ...truppen.flatMap(t => DAZU[t] || []), ...helden]; let i = 0;
      sanft(false); const offen = [...alle], hol = async () => { while (offen.length) { await view.crowd.loadType(offen.shift()); sag?.(++i / alle.length); } };      // hier darf das Laden größere Stücke nehmen als mitten in einer Partie, sonst wartet jede Figur auf Dutzende Bilder
      try { await Promise.all([hol(), hol(), hol()]); await gepackt(); } finally { sanft(true); }      // erst zeigen, wenn alle Bilder auf der Karte liegen: sonst steht die letzte Figur lange pechschwarz da
      const reihe = (namen, vor) => { const br = namen.map(t => BREIT[t] || (t.startsWith('HE_') ? 3.4 : 2.3)); let q = -br.reduce((a, x) => a + x, 0) / 2;
        namen.forEach((t, k) => { q += br[k] / 2; const x = o.b.x + o.n.x * vor + o.n.z * q, z = o.b.z + o.n.z * vor - o.n.x * q, def = s.data.units[t] || s.data.heroes[t] || { Name: t, Radius: 1.9, Range: 0, Bounty: 0, XP: 0, DamageType: 'Normal' };
          const u = s.base(t.startsWith('HE_') ? 'hero' : 'soldier', t, s.players[o.team * 3], x, z, { ...def, Radius: def.Radius ?? .6 }); s.put(u); u.dx = o.n.x; u.dz = o.n.z; u.x = u.px = x; u.z = u.pz = z; o.liste.push({ t, u, held: t.startsWith('HE_') }); q += br[k] / 2; }); };
      reihe([...truppen, ...truppen.flatMap(t => t === 'BH_MaskWarrior' ? DAZU[t] : [])], 11); reihe(helden, 16.5);
    })();
  }

  // ---------- Kamera ----------
  let ort = orte[0], wahl = null, geht = false, dreh = 0, ziel = { p: 17, zoom: 1, seit: 0 }; const k = { x: 0, y: 0, z: 0, d: 30, p: 17, w: 0, f: 34 }; let erst = true;
  const mass = e => { const t = view.crowd.types.get(e.t), r = view.crowd.recs.get(e.u.id); const g = r?.scale || 1; return { h: (t?.height || 2) * g, b: Math.max(BREIT[e.t] || 0, 1.4) }; };
  function soll() {
    if (!wahl) return { x: ort.b.x + ort.n.x * 12 + ort.n.z * ziel.seit, z: ort.b.z + ort.n.z * 12 - ort.n.x * ziel.seit, y: -1.6, d: (innerWidth < innerHeight ? 44 : 26) * ziel.zoom, p: ziel.p };
    const m = mass(wahl), g = Math.max(m.h, m.b * .8), nah = clamp((1 - ziel.zoom) / .6, 0, 1); return { x: wahl.u.x, z: wahl.u.z, y: m.h * misch(.30, .74, nah), d: g * 3 * ziel.zoom, p: ziel.p };
  }
  function bild(shot) { const y = k.y; shot.x = k.x; shot.z = k.z; shot.h = heightAt(k.x, k.z) * .2 + y; shot.d = k.d; shot.p = k.p; shot.w = k.w; shot.f = k.f; }
  const kontur = view.arena?.raw?.U?.kontur, konturWert = kontur?.value, luft = () => ['umwelt:luft', 'umwelt:nebel'].map(n => view.scene.getObjectByName?.(n)).filter(Boolean);
  // Führungs- und Kantenlicht wie in den Auftritten (szenen/regie.js), mit denselben zwei Lampen der Zauber: keine neue Lichtquelle. Scheint die Sonne von vorn, wird sie etwas schwächer
  const R = view.arena?.raw, sonne = R?.sun.intensity, lampen = (view.vfx?.group?.children || []).filter(o => o.isPointLight).slice(0, 2);
  function licht() {
    if (!R) return; const S = R.SUN, l = Math.hypot(S.x, S.z) || 1, dx = ort.n.x, dz = ort.n.z, vorn = (dx * S.x + dz * S.z) / l; R.sun.intensity = sonne * (1 - .34 * Math.max(0, vorn)); if (!wahl || lampen.length < 2) return;
    const m = mass(wahl), g = Math.max(m.h, m.b) / 2.33, u = wahl.u, y = heightAt(u.x, u.z), seite = dx * S.z - dz * S.x > 0 ? 1 : -1;
    const lege = (a, w, weit, hoch, r, gr, b, I) => { const co = Math.cos(w), si = Math.sin(w); a.position.set(u.x + (dx * co - dz * si) * weit * g, y + hoch * g, u.z + (dx * si + dz * co) * weit * g); a.color.setRGB(r, gr, b); a.intensity = I * g * g; a.distance = 9 * g; };
    lege(lampen[0], seite * .75, 3.1, 3, 1, .93, .86, 8 + 26 * clamp(.5 - vorn, 0, 1)); lege(lampen[1], seite * -2.45, 2.6, 3.2, .62, .78, 1, 30);
  }
  function dunkel() { if (R) R.sun.intensity = sonne; for (const a of lampen) { a.intensity = 0; a.distance = 12; } }
  function kameraAn() { dunkel(); view.vorBild = licht; view.film(bild); view.crowd.ausblenden = wahl ? r => r.id !== wahl.u.id : null; if (kontur) kontur.value = wahl ? 0 : konturWert; for (const l of luft()) l.visible = !wahl; }      // Flocken und Nebelflächen schneiden aus der Nähe durch die Figur

  // ---------- Bedienung ----------
  const tab = orte.map(o => h('button', { type: 'button', onclick: () => volk(o) }, h('img', { src: lager?.bild(`assets/ui/icons/emblem_${o.r}.webp`) || `assets/ui/icons/emblem_${o.r}.webp`, alt: '' }), raceInfo(app.data, o.r).name));
  const reihe = h('div.schau-reihe'), titel = h('h1'), text = h('p'), tun = h('div.schau-tun'), warte = h('p.schau-warte', { role: 'status' });
  const kasten = h('div.schau-bild'), leiste = h('div.schau-leiste', h('nav', { 'aria-label': T('Völker') }, tab)), fuss = h('div.schau-fuss', h('div.schau-text', titel, text, tun), reihe), alles = h('section.schau-ui', kasten, leiste, warte, fuss);
  document.body.append(alles);
  const knopf = (t, tat, an) => h('button' + (an ? '.an' : ''), { type: 'button', 'aria-pressed': an === undefined ? null : String(!!an), onclick: tat }, t);
  function zeige() {
    tab.forEach((b, i) => { b.classList.toggle('an', orte[i] === ort); b.setAttribute('aria-pressed', String(orte[i] === ort)); });
    const eintrag = e => { const b = knopf(e.held ? heroName(app.data, e.t) : unitName(app.data, e.t), () => nimm(e), wahl === e); if (e.held) { const p = `assets/ui/art/portrait_${e.t}.webp`; b.prepend(h('img', { src: lager?.bild(p) || p, alt: '' })); } return b; };
    reihe.replaceChildren(knopf(T('Alle'), () => nimm(null), !wahl), ...ort.liste.filter(e => e.held).map(eintrag), ...ort.liste.filter(e => !e.held).map(eintrag));
    reihe.querySelector('.an')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const c = wahl?.held && heroInfo(app.data, wahl.t), v = raceInfo(app.data, ort.r); titel.textContent = wahl ? (c ? c.name : unitName(app.data, wahl.t)) : v.name; text.textContent = wahl ? (c ? c.text : '') : v.style || '';
    tun.replaceChildren(...(wahl ? [wahl.held && regie ? knopf(T('Auftritt ansehen'), auftritt) : null, knopf(T('Angriff'), schlag), knopf(T('Gehen'), () => { geht = !geht; zeige(); }, geht)].filter(Boolean) : [h('span', T('Wähle eine Figur. Ziehen dreht sie, das Mausrad holt sie näher.'))]));
  }
  function nimm(e) { if (regie?.laeuft) regie.beende(); if (wahl) steh(wahl); wahl = e; geht = false; dreh = e ? .35 : 0; ziel = { p: e ? 9 : 22, zoom: 1, seit: 0 }; kameraAn(); zeige(); }
  function steh(e) { e.u.px = e.u.x; e.u.pz = e.u.z; e.u.dx = ort.n.x; e.u.dz = ort.n.z; }
  async function volk(o) {
    if (regie?.laeuft) regie.beende(); if (wahl) steh(wahl); wahl = null; geht = false; ort = o; ziel = { p: 17, zoom: 1, seit: 0 }; erst = true; kameraAn(); zeige();
    const mein = o; warte.hidden = false; const sag = a => { if (ort === mein) warte.textContent = T`${raceInfo(app.data, o.r).name} tritt an: ${Math.round(a * 100)} %`; }; if (!o.fertig) sag(0);
    try { await stelle(o, sag); o.fertig = true; } catch (e) { console.error(e); if (ort === mein) warte.textContent = T('Beim Laden ging etwas schief. Lade die Seite neu und versuche es noch einmal.'); return; }
    if (ort === mein) { warte.hidden = true; zeige(); }
  }
  function schlag() { if (!wahl) return; geht = false; wahl.u.attackSeq = (wahl.u.attackSeq || 0) + 1; zeige(); }
  function auftritt() {
    const e = wahl; if (!e?.held || regie.laeuft) return; geht = false; steh(e); regie.neu(); dunkel(); view.crowd.ausblenden = null; if (kontur) kontur.value = konturWert; const alt = settings.szenen; settings.szenen = 'an'; view.cam.focus(e.u.x, e.u.z, true);
    // Nachbarn aus dem Bild: Sonst ragen Stoßzähne und Banner der Aufstellung hinter dem Helden hervor
    const weg = ort.liste.filter(q => q !== e && Math.hypot(q.u.x - e.u.x, q.u.z - e.u.z) < 14).map(q => [q.u, q.u.x, q.u.z]), stell = fort => { for (const [u, x, z] of weg) { u.x = u.px = fort ? x + 900 : x; u.z = u.pz = z; } }; stell(true);
    const ok = regie.auftritt({ sim: s, u: e.u, art: 'kauf', fertig: () => setTimeout(() => { stell(false); alles.classList.remove('film-an'); kameraAn(); }) }); settings.szenen = alt; if (ok) alles.classList.add('film-an'); else { stell(false); kameraAn(); }
  }
  // ziehen dreht die Figur, hoch und runter neigt die Kamera; zwei Finger oder das Mausrad holen näher
  const finger = new Map(); let weite = 0;
  const zoome = q => { ziel.zoom = clamp(ziel.zoom * q, wahl ? .36 : .5, 1.5); };
  kasten.addEventListener('pointerdown', e => { finger.set(e.pointerId, e); kasten.setPointerCapture(e.pointerId); weite = 0; });
  kasten.addEventListener('pointermove', e => { const v = finger.get(e.pointerId); if (!v) return; const dx = e.clientX - v.clientX, dy = e.clientY - v.clientY; finger.set(e.pointerId, e);
    if (finger.size > 1) { const [a, b] = [...finger.values()], w = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (weite) zoome(weite / w); weite = w; return; }
    if (wahl) dreh += dx * .009; else ziel.seit = clamp(ziel.seit - dx * .03, -11, 11); ziel.p = clamp(ziel.p + dy * .14, wahl ? 1 : 8, 58); });
  for (const t of ['pointerup', 'pointercancel']) kasten.addEventListener(t, e => { finger.delete(e.pointerId); weite = 0; });
  kasten.addEventListener('wheel', e => { e.preventDefault(); zoome(Math.exp(Math.sign(e.deltaY) * Math.min(.16, Math.abs(e.deltaY) * .0016))); }, { passive: false });
  addEventListener('keydown', e => { if (regie?.laeuft || e.ctrlKey || e.metaKey || e.altKey) return; const l = [null, ...ort.liste.filter(q => q.held), ...ort.liste.filter(q => !q.held)], i = l.indexOf(wahl);
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); nimm(l[(i + (e.key === 'ArrowRight' ? 1 : l.length - 1)) % l.length]); } else if (e.key === 'Escape') nimm(null); });
  addEventListener('resize', () => view.resize?.());

  // ---------- je Bild ----------
  let letzt = performance.now();
  function schritt(dt) {
    if (!regie?.laeuft) {
      const z = soll(), q = erst ? 1 : 1 - Math.exp(-dt * 5); erst = false; for (const n of ['x', 'y', 'z', 'd', 'p']) k[n] = misch(k[n], z[n], q); k.w = ort.w / D2R;
      if (wahl) { const a = ort.w + dreh, u = wahl.u, r = view.crowd.recs.get(u.id); u.dx = Math.sin(a); u.dz = Math.cos(a); const v = geht ? (Number((s.data.units[wahl.t] || s.data.heroes[wahl.t])?.MoveSpeed) || 4) * TICK : 0; u.px = u.x - u.dx * v; u.pz = u.z - u.dz * v; if (r) r.tone = wahl.held ? .9 : .92; }      // Licht der Spielkamera: aus der Nähe eine Spur dunkler, sonst brennt helle Haut aus
    }
    view.frame(1, regie ? regie.takt(dt) : dt, []);
  }
  const lauf = t => { requestAnimationFrame(lauf); const dt = clamp((t - letzt) / 1000, 0, .1); letzt = t; if (!document.hidden) schritt(dt); };
  window.__schau = { orte, volk, nimm, auftritt, schlag, schritt, get ort() { return ort; }, get wahl() { return wahl; }, gehe: v => { geht = v; }, ziel: v => Object.assign(ziel, v), dreh: v => { dreh = v; } };
  if (!globalThis.FW_SCHAU.still) requestAnimationFrame(lauf); await volk(ort);
  if (lager) for (const o of orte) if (!o.fertig) await lager.gruppe(o.r, { eilig: false }).catch(() => {});      // die Dateien der anderen Völker schon holen, während man das erste ansieht
}
