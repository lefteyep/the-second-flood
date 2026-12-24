// Spielansicht: alles, was über dem 3D-Bild liegt. Liest nur den Stand der Simulation.
import { T } from '../texte/index.js';
import { h, set, cls, css, attr, clear, img, clock, num, dec, svg, ASSET, bildUrl } from './dom.js';
import { tip, hideTip, refreshTip, button, fullButton, modal, wasser } from './widgets.js';
import { ICON, PORTRAIT, statTable, abIcon } from './screens.js';
import { createMinimap } from './minimap.js';
import { hiddenFrom } from './sicht.js';
import { ability, heroInfo, heroName, unitName, shopRow, raceInfo, DENIED, FLUTTEXT, SONDERTEXT, BUFFS, STREAK, ITEMS } from './texts.js';
import { MAP, TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
const KEYS = ['Q', 'W', 'E', 'R'], SHOP = ['Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem', 'Hero2'];
export function createHud(app, { sim, data, me, session, view }) {
  const P = () => sim.players[me], R = () => input?.held || P(), hero = () => { const r = R(); return r?.heroAlive ? sim.units.get(r.heroId) : null; };   // R: der gerade gezeigte der bis zu zwei Helden
  const myTeam = P()?.team ?? 0, race = P()?.race, hist = [], el = h('div.hud'); let input = null, heroId = P()?.hero;
  // ---------- Kopfleiste
  const pips = [0, 1, 2, 3].map(t => {
    const bs = sim.barracks.filter(b => b.team === t).sort((a, b) => a.slot - b.slot), box = h('div.pips.fest' + (t === myTeam ? '.eigen' : ''), { style: { '--c': TEAM_COLORS[t] } }); box.list = bs.map(b => { const f = h('i'), p = h('div.pip', f); p.f = f; p.b = b; box.append(p); return p; });
    tip(box, () => [h('h4', T('Team ') + TEAM_NAMES[t]), ...bs.map(b => h('p', `${sim.players[b.slot]?.name || ''}: ${b.alive ? T`Kaserne Stufe ${b.tier}, ${Math.round(b.hp / b.maxHp * 100)} %` : T('Kaserne gefallen')}`))], 'unten'); return box;
  });
  const uhr = h('b', '0:00'), bruecke = h('span', ''), kopf = h('div.kopf.tafel', h('div.seite', pips[0], pips[1]), h('div.uhr', uhr, bruecke), h('div.seite', pips[2], pips[3]));
  const mitteText = h('span'), mitteGold = h('b'), mitteI = h('i'), mitte = h('div.mitte', mitteI, mitteText, mitteGold);
  // ---------- Karte
  const mm = h('canvas'), karte = h('div.karteklein.tafel.fest', mm);
  const mini = createMinimap(mm, { onMove: (x, z) => view.cam.focus(x, z), onOrder: (x, z, m) => input?.orderGround(x, z, m), onPing: (x, z) => { ping(x, z); input?.setMode(null); }, mode: () => input?.mode });
  const kn = (s, key, title, text, fn) => tip(h('button.quadrat', { type: 'button', 'aria-label': title, onclick: fn }, svg(s), h('small', key)), () => [h('h4', title, h('span', key)), h('p', text)]);
  const tasten = h('div.seitentasten.fest', kn('held', 'F1', T('Held'), T('Wählt deinen Helden. Zweimal: Kamera springt hin.'), () => input?.selectHero(0)), kn('truppen', 'F2', T('Alle Truppen'), T('Wählt alle deine Soldaten und den Helden.'), () => input?.selectAll()), kn('schwert', 'A', T('Angriff'), T('Danach auf den Boden klicken: Die Auswahl rückt vor und greift unterwegs alles an.'), () => input?.setMode('attack')), kn('ping', 'G', T('Zeichen geben'), T('Danach auf Karte oder Boden klicken.'), () => input?.setMode('ping')));
  // ---------- Held
  const lp = bar('leben', true), mp = bar('mana', true), stufe = h('span', '1'), stufeBox = h('div.stufe.fest', stufe), wZahl = h('b'), wieder = h('div.wieder', wZahl, h('span', T('bis zur Rückkehr'))), bild = img(PORTRAIT(heroId), '', ICON('up_Hero')), effekte = h('div.effekte');
  const bildnis = h('button.bildnis.fest', { type: 'button', 'aria-label': T('Held wählen'), onclick: () => input?.selectHero() }, bild, wieder, stufeBox);
  // Der andere Held: kleines Bild in der Ecke, ein Klick wechselt
  const zBild = img(ICON('up_Hero'), ''), zLeben = bar('leben'), zZahl = h('b'), zTaste = h('kbd'), zweit = h('button.zweit.fest', { type: 'button', onclick: () => input?.selectHero(1 - input.heldNr) }, zBild, zZahl, zTaste, zLeben.el); zweit.hidden = true;
  tip(zweit, () => { const r = andrer(); return r ? [h('h4', heroName(data, r.hero), h('span', zTaste.textContent)), h('p', T('Wechselt zu diesem Helden. Zweimal: Kamera springt hin.'))] : null; });
  const andrer = () => { const p = P(); return p?.h2 ? input?.heldNr ? p : p.h2 : null; };
  const at = KEYS.map(k => {
    const z = h('div.zahl'), d = h('div.dreh'), kost = h('span.kosten'), b = h('button.taste.fest', { type: 'button', onclick: () => input?.castKey(k, true) }, abIcon(data, heroId, k), d, z, h('kbd', k), kost); b.k = k; b.z = z; b.d = d; b.kost = kost; b.pic = b.firstChild;
    tip(b, () => { const u = hero(), l = u?.abilityLevel?.[k] ?? 0, i = ability(data, heroId, k, l || 1); if (!i) return null; const next = i.next && i.now !== i.next; return [h('h4', i.name, h('span', l ? T('Stufe ') + l : k === 'R' ? T('ab Heldenstufe 6') : T('noch nicht gelernt'))), h('p', i.text), next && l && l < (k === 'R' ? 3 : 5) && h('p.leise', T`Nächste Stufe: ${i.next} statt ${i.now}`), h('div.k', i.passive ? h('span', T('Wirkt von allein')) : [h('span', i.mana + T(' Mana')), h('span', i.cooldown + T(' s Pause')), i.range > 0 && h('span', dec(i.range) + T(' m weit'))])]; }); return b;
  });
  const heldText = h('span'); function zeige(id) { heroId = id; bild.src = PORTRAIT(id); set(heldText, heroName(data, id)); ready = {}; for (const b of at) { const a = ability(data, id, b.k, 1), n = abIcon(data, id, b.k); b.a = a; b.pic.replaceWith(n); b.pic = n; attr(b, 'aria-label', a?.name || b.k); cls(b, 'passiv', a?.passive); b.classList.remove('bereit'); } refreshTip(); }
  let ready = {}; const sachen = Array.from({ length: 6 }, (_, i) => { const s = h('div.sache.fest'); tip(s, () => { const n = count(P().items); return i < n ? [h('h4', ITEMS[i][0]), h('p', T('Der Held ist 20 % stärker.'))] : [h('p', T('Freier Platz. Gegenstände kaufst du rechts mit Taste 5.'))]; }); return s; });
  tip(stufeBox, () => { const u = hero(); return u ? [h('h4', T('Heldenstufe ') + u.level), h('p', u.xpNext ? T`${num(u.xp)} von ${num(u.xpNext)} Erfahrung bis zur nächsten Stufe` : T('Höchste Stufe erreicht'))] : null; });
  const held = h('div.held.tafel.fest', h('div.bildrahmen', bildnis, zweit), h('div.werteblock', h('div.heldname', heldText, effekte), lp.el, mp.el, h('div.unten', at, h('div.sachen', sachen))));
  function bar(c, hoch) { const f = h('i'), t = h('span'), g = c === 'leben' ? h('em') : null, e = h('div.' + c, g, f, t); return { el: e, set(v, m) { const x = m > 0 ? Math.max(0, Math.min(1, v / m)).toFixed(3) : 0; css(f, '--f', x); if (g) css(g, '--f', x); set(t, m > 0 ? Math.ceil(v) + (hoch ? '\n' : ' / ') + Math.round(m) : ''); cls(e, 'wenig', x < .3); } }; }
  const count = v => (Array.isArray(v) ? v.length : v || 0);
  // ---------- Volksbefehle der neuen Völker (Tasten T und C) mit einer Zeile Stand darüber
  const vText = SONDERTEXT[P()?.sonder] || [], vStand = h('div.volksstand'), vTasten = vText.map((s, i) => {
    const z = h('div.zahl'), d = h('div.dreh'), b = h('button.taste.fest', { type: 'button', 'aria-label': s.name, onclick: () => input?.sonder(i) }, img(ICON('cmd_' + s.id)), d, z, h('kbd', s.key)); Object.assign(b, { s, i, z, d });
    tip(b, () => { const p = sim.sonder?.P, an = steht(b), m = typeof s.mehr === 'function' ? s.mehr(p) : s.mehr; return p ? [h('h4', an ? T('Lager abbrechen') : s.name, h('span', s.key)), h('p', an ? T('Der Zeltochse zieht wieder mit dem Heer. Neue Truppen kommen aus der Kaserne.') : s.text(p)), m && !an && h('p.leise', m), h('div.k', h('span', s.pause(p) + T(' s Pause')))] : null; }); return b;
  });
  const volk = vText.length ? h('div.volkstasten' + (vTasten.length > 1 ? '' : '.eine'), vStand, h('div.reihe', vTasten)) : null, steht = b => b.s.id === 'lager' && !!sim.sonder?.camps[me];
  let vLetzte = null; const vReady = {};
  const lagerGrund = () => { const o = sim.sonder?.ox?.[me], h = sim.units.get(P().heroId); if (o && h && Math.hypot(o.x - h.x, o.z - h.z) > 20) return 'weit'; const q = o || h; return q && Math.hypot(q.x, q.z) < MAP.canyonOuter ? 'mitte' : 'target'; };
  function volksbefehle() {
    const S = sim.sonder; if (!volk || !S) return; const t = sim.time, p = P();
    for (const b of vTasten) {
      const an = steht(b), rest = an ? 0 : Math.max(0, ((b.i ? S.ready2 : S.ready)[me] || 0) - t), aus = b.s.id === 'lager' && !an && !S.ox[me]; css(b.d, '--cd', rest > 0 ? Math.min(1, rest / b.s.pause(S.P)).toFixed(3) : '0'); set(b.z, rest > 0 ? Math.ceil(rest) : ''); cls(b, 'laeuft', rest > 0); cls(b, 'fern', aus || !p.heroAlive); cls(b, 'zielt', an || (b.s.ziel && input?.mode === 'beute'));
      if (vReady[b.i] && !rest) { b.classList.remove('bereit'); void b.offsetWidth; b.classList.add('bereit'); } vReady[b.i] = rest > 0;
    }
    let w = '', c = ''; if (p.sonder === 'flut') { const q = S.tide[p.team], n = Math.max(0, Math.ceil(q.next - t)); w = q.flood ? T`Flut, noch ${n} s` : T`Ebbe, noch ${n} s`; c = q.flood ? 'flut' : 'ebbe'; }
    else if (p.sonder === 'lager') { w = S.camps[me] ? T('Lager steht') : S.ox[me] ? T('Zeltochse zieht mit') : T('Zeltochse unterwegs'); c = S.camps[me] ? 'an' : ''; }
    else { const q = S.prey[p.team]; w = q ? T`Beute, noch ${Math.max(0, Math.ceil(q.until - t))} s: +${Math.round(q.bonus * 100)} %` : T('Keine Beute markiert'); c = q ? 'an' : ''; }
    set(vStand, w); if (vStand._c !== c) { vStand._c = c; vStand.className = 'volksstand ' + c; }
  }
  zeige(heroId);
  // ---------- Ausbau
  const kTitel = h('span'), kGold = h('span'), truppen = h('span'), waren = SHOP.map((what, i) => {
    const n = h('span.n'), p = h('span.p'), sp = h('i.spar'), pic = img(ICON('up_' + what), '', ICON('up_Racial')), b = h('button.ware', { type: 'button', onclick: () => buy(i) }, h('kbd', i + 1), pic, n, p, sp); Object.assign(b, { what, n, p, sp, pic });
    tip(b, () => { const r = shopRow(data, P(), b.now); return [h('h4', r.name, h('span', r.price == null ? '' : num(r.price) + T(' Gold'))), h('p', r.text), h('p.leise', r.more), h('div.k', r.max && h('span', T`Stufe ${r.level} von ${r.max}`), h('span', T('Taste ') + (i + 1)), r.price > P().gold && h('span.schlecht', T`Dir fehlen ${num(Math.ceil(r.price - P().gold))} Gold`))]; }, 'links'); return b;
  });
  const ausbau = h('div.laden-tafel.tafel.fest', h('header', kTitel, h('span.gold', img(ICON('gold')), kGold)), h('div.waren', waren), h('div.truppenzeile', h('span', T('Truppen')), truppen));
  tip(ausbau.querySelector('header .gold'), () => [h('h4', T('Gold')), h('p', T('Kommt von selbst, durch besiegte Gegner und durch die Mitte.'))]);
  function buy(i) { const b = waren[i], r = shopRow(data, P(), b.now), neu = b.now === 'Hero2' && !P().h2; if (r.price == null) return toast(b.now === 'Hero2' && P().h2 ? DENIED.alive : DENIED.max, true); if (neu && sim.time < ab2) return toast(DENIED.early, true); if (P().gold < r.price) { app.sound?.('nein'); return toast(T`Dir fehlen ${num(Math.ceil(r.price - P().gold))} Gold`, true); } if (neu) return waehle(b); kaufe(b, { t: 'buy', item: b.now }); }
  const ab2 = sim.T?.hero2At ?? 300; function kaufe(b, c) { session.submit(c); b.classList.remove('gekauft'); void b.offsetWidth; b.classList.add('gekauft'); }
  // Welcher zweite Held? Die Schlacht läuft weiter
  function waehle(b) {
    const m = modal(T('Wähle deinen zweiten Helden'), h('div.heldkauf', data.race[race].heroes.filter(id => id !== P().hero).map(id => { const i = heroInfo(data, id); return h('button.karte', { type: 'button', onclick() { m.close(); kaufe(b, { t: 'buy', item: 'Hero2', hero: id }); } }, h('div.schein', { style: { '--s': raceInfo(data, race).tint } }), img(bildUrl(`art/held_${id}.webp`), '', [PORTRAIT(id), ICON('up_Hero')]), h('div.unter', h('h3', i.name), h('span', i.role), h('p', i.text))); })));
  }
  // ---------- Verbündete, Meldungen
  const freunde = h('div.freunde.fest', sim.players.filter(p => p && p.team === myTeam && p.slot !== me).map(p => { const n = h('span'), l = bar('leben'), t = h('span'), b = h('button.freund', { type: 'button', onclick: () => { const u = sim.units.get(p.heroId), q = u || sim.barracks.find(x => x.slot === p.slot); if (q) view.cam.focus(q.x, q.z); } }, img(p.hero ? PORTRAIT(p.hero) : ICON('up_Tier' + p.race), '', ICON('up_Hero')), h('div', h('span', n, t), l.el)); b.p = p; b.l = l; b.t = t; n.textContent = p.name; tip(b, () => [h('h4', p.name), h('p', `${p.hero ? heroName(data, p.hero) : T('Nur Heer')}, ${raceInfo(data, p.race).name}`)], 'unten'); return b; }));
  const meldungen = h('div.meldungen'), eckig = h('div.eckig.fest', tip(h('button.quadrat', { type: 'button', 'aria-label': T('Übersicht'), onclick: () => overview(!tafel) }, svg('tafel')), () => [h('h4', T('Übersicht'), h('span', 'Tab'))], 'unten'), fullButton(toast), tip(h('button.quadrat', { type: 'button', 'aria-label': T('Menü'), onclick: () => app.pauseMenu() }, svg('menue')), () => [h('h4', T('Menü'), h('span', T('Esc')))], 'unten'));
  const aT = h('h2'), aP = h('p'), ansage = h('div.ansage', { 'aria-live': 'polite' }, aT, aP), zuruf = h('div.zuruf', { role: 'status' }), rand = h('div.alarmrand'), wahl = h('div.auswahl.fest'), warten = h('div.warten.tafel'); warten.style.display = 'none'; ansage.style.visibility = 'hidden';
  const zuschauer = h('div.zuschauer.tafel', { role: 'status' }, T('Du schaust zu')); el.append(...wasser(), rand, zuschauer, kopf, mitte, karte, tasten, wahl, held, ...(volk ? [volk] : []), ausbau, freunde, eckig, meldungen, ansage, zuruf, warten);
  function feed(icon, text, color, who, whoColor) { const m = h('div.meld', icon && svg(icon), who && h('b', { style: { color: whoColor } }, who), h('span', { style: { color: color || null } }, text)); meldungen.append(m); while (meldungen.children.length > 6) meldungen.firstChild.remove(); setTimeout(() => m.classList.add('geht-weg'), 7000); setTimeout(() => m.remove(), 7700); }
  function feedKill(k, v, flut) { if (!k && sim.teamOut?.[v.team]) return; const m = h('div.meld', k ? h('b', { style: { color: TEAM_COLORS[k.team] } }, k.name) : h('b', flut ? T('Die Flut') : T('Der Turm')), svg('schwert'), h('b', { style: { color: TEAM_COLORS[v.team] } }, v.name)); meldungen.append(m); while (meldungen.children.length > 6) meldungen.firstChild.remove(); setTimeout(() => m.classList.add('geht-weg'), 8000); setTimeout(() => m.remove(), 8700); }
  let zt = 0; function toast(t, schlecht = false) { set(zuruf, t); cls(zuruf, 'schlecht', schlecht); zuruf.classList.add('an'); clearTimeout(zt); zt = setTimeout(() => zuruf.classList.remove('an'), 1700); }
  const queue = []; let busy = 0;
  function announce(t, sub = '', { bad = false, prio = 1 } = {}) { queue.push({ t, sub, bad, prio }); queue.sort((a, b) => b.prio - a.prio); if (queue.length > 3) queue.length = 3; if (!busy) step(); }
  function step() { const a = queue.shift(); if (!a) { mitte.classList.remove('weg'); ansage.style.visibility = 'hidden'; busy = 0; return; } mitte.classList.add('weg'); aT.textContent = a.t; aP.textContent = a.sub; ansage.style.visibility = ''; ansage.className = 'ansage' + (a.bad ? ' schlecht' : ''); void ansage.offsetWidth; ansage.classList.add('kommt'); busy = setTimeout(() => { ansage.classList.add('geht'); busy = setTimeout(step, 420); }, queue.length ? 1500 : 2500); }
  function alarm() { rand.classList.add('an'); setTimeout(() => rand.classList.remove('an'), 250); }
  // Was erst im Kampf erscheint (Pause, Bereit-Blitz und graue Bilder der Zauberknöpfe, Ansage, Zuruf, Meldung, roter Rand), braucht in der Grafikkarte eigene Zustände. Der Browser baut sie beim ersten Zeigen und hält das Bild dabei an.
  // Darum hinter dem Ladebild einmal alles zeigen: vorzeigen(true), ein paar Bilder warten, vorzeigen(false). Die Knöpfe sind Kopien, die echten bleiben unberührt
  let proben = null;
  function vorzeigen(an) {
    if (an === !!proben) return; const alle = [rand, ansage, zuruf], still = v => alle.forEach(n => { n.style.transition = v; n.toggleAttribute('inert', an); });
    if (an) {
      still('none'); aT.textContent = T('Deine Kaserne wird angegriffen'); aP.textContent = T('Leertaste: hinspringen'); zuruf.textContent = T('Dein Held ist zurück'); ansage.style.visibility = ''; ansage.className = 'ansage schlecht kommt'; rand.classList.add('an'); zuruf.classList.add('an');
      proben = ['laeuft', 'laeuft', 'laeuft ohne', 'ohne', 'fern', 'bereit', 'zielt'].map((k, i) => { const b = at[i % at.length].cloneNode(true); b.className = 'taste fest ' + k; b.inert = true; b.style.setProperty('--i', i); const pause = k.startsWith('laeuft'); b.querySelector('.dreh').style.setProperty('--cd', pause ? .6 : 0); b.querySelector('.zahl').textContent = pause ? '7' : ''; b.querySelector('.kosten').textContent = '70'; at[0].parentNode.append(b); return b; });
      const m = h('div.meld', svg('haus'), h('b', { style: { color: TEAM_COLORS[0] } }, 'A'), h('span', T('Deine Kaserne wird angegriffen'))); m.inert = true; meldungen.append(m); proben.push(m);
      // Zwei Kopien wechseln wie im Kampf an Ort und Stelle: Restzeit unter einer Sekunde, dann bereit. Ein schon gemaltes Stück neu zu malen ist für die Grafikkarte etwas anderes, als es gleich fertig zu malen
      const meine = proben, w = proben.slice(0, 2); let n = 0; const f = () => { if (proben !== meine) return; if (++n === 2) for (const b of w) { b.querySelector('.zahl').textContent = dec(.3); b.querySelector('.dreh').style.setProperty('--cd', .02); } if (n === 4) for (const b of w) { b.querySelector('.zahl').textContent = ''; b.querySelector('.dreh').style.setProperty('--cd', 0); b.className = 'taste fest bereit'; } if (n < 4) requestAnimationFrame(f); }; requestAnimationFrame(f); return;
    }
    for (const n of proben) n.remove(); proben = null; rand.classList.remove('an'); zuruf.classList.remove('an'); ansage.className = 'ansage'; ansage.style.visibility = 'hidden'; aT.textContent = aP.textContent = zuruf.textContent = zuruf._t = ''; void el.offsetWidth; still('');
  }
  let lastSpot = null; const spot = (x, z) => { if (Number.isFinite(x)) lastSpot = { x, z }; };
  function ping(x, z, color) { mini.ping(x, z, color); view.orderMarker?.(x, z, 'cast'); spot(x, z); app.sound?.('ping', x, z); }
  // Das Wasser am unteren Rand steigt in 20 Minuten, vor der großen Flut zieht es sich zurück
  /** Wasserstand: steigt über 20 Minuten von 0 auf 1. Vor der großen Flut läuft das Wasser fast ganz ab (unter 0), mit der Welle ist es voll, danach fällt es mit dem echten Wasser. */
  function pegel() { const F = sim.flut, s = F?.t0 >= 0 ? sim.time - F.t0 : -1, w = Math.min(1, sim.time / 1200), EBBE = -2.75, q = (a, b) => Math.max(0, Math.min(1, (s - a) / (b - a))); return (s < 0 || s >= 86 ? w : s < 50 ? w + (EBBE - w) * q(0, 40) : s < 72 ? EBBE + (1 - EBBE) * q(50, 54) : 1 + (w - 1) * q(72, 86)).toFixed(2); }
  let tafel = null, tafelAt = 0; function overview(on) { if (!on) { tafel?.remove(); tafel = null; return; } const n = h('div.uebersicht.stand.tafel.bleibt', statTable(sim, data, me)); tafel ? tafel.replaceWith(n) : el.append(n); tafel = n; }
  // ---------- Ereignisse
  /** Ereignisse der Volksbefehle; true, wenn verbraucht */
  function volksereignis(e) {
    const k = e.type, wer = sim.players[e.slot]?.name;
    if (k === 'tide') { if (e.team === myTeam) toast(e.flood ? T('Die Flut steigt: Schüsse schieben Gegner weg') : T('Ebbe: Treffer ziehen Gegner heran')); return true; }
    if (k === 'campPitch') { spot(e.x, e.z); if (e.slot === me) toast(T('Das Lager steht. Neue Truppen kommen von hier.')); else if (sim.players[e.slot]?.team === myTeam) feed('', T`${wer} schlägt ein Lager auf`, '#e2bd6b'); return true; }
    if (k === 'campPack') { if (e.slot === me) toast(T('Das Lager zieht weiter')); return true; }
    if (k === 'prey') { const u = sim.units.get(e.target); if (u && (e.team === myTeam || u.slot === me)) { const n = u.kind === 'hero' ? heroName(data, u.type) : unitName(data, u.type); if (e.team === myTeam) { spot(u.x, u.z); feed('', T`Beute: ${n}`, '#ffb36b'); } else if (u.kind === 'hero') { announce(T('Du bist die Beute'), T('Lass dich nicht umzingeln'), { bad: true, prio: 2 }); alarm(); } } return true; }
    return k === 'stampede' || k === 'shieldwall';
  }
  const near = {}, once = (k, s) => { if (sim.time < (near[k] ?? -1e9) + s) return false; near[k] = sim.time; return true; };
  function events(list) {
    for (const e of list) {
      const k = e.type;
      if (k === 'death' && e.kind === 'hero') {
        const u = e.killer != null ? sim.units.get(e.killer) : null, kp = typeof e.killer === 'object' ? e.killer : u ? sim.players[u.slot] : null, v = sim.players[e.slot]; if (e.clone || !v) continue; feedKill(kp, v, e.flut);
        if (e.slot === me) { announce(P().h2 ? T`${heroName(data, e.utype)} ist gefallen` : T('Dein Held ist gefallen'), kp ? T`Besiegt von ${kp.name}` : '', { bad: true, prio: 2 }); spot(e.x, e.z); }
      } else if (k === 'firstBlood') { const p = sim.players[e.slot]; announce(T('Erstes Blut'), p ? (e.slot === me ? T('Du schlägst als Erster zu') : T`${p.name} schlägt als Erster zu`) : '', { prio: 2 }); }
      else if (k === 'streak') { const p = sim.players[e.slot]; if (p && e.count >= 2) announce(STREAK[Math.min(7, e.count)], e.slot === me ? T`Du hast ${e.count} Helden in Folge besiegt` : T`${p.name}: ${e.count} Helden in Folge`, { bad: p.team !== myTeam }); }
      else if (k === 'glocke') { if (e.state === 'laeuten') announce(T('Die Mitternachtsglocke schlägt'), T('Wer beim zwölften Schlag die meisten in der Mitte hat, bekommt die Toten'), { prio: 4 }); else if (e.state === 'blick') announce(e.team === myTeam ? T('Die Gefallenen kämpfen für euch') : T`Die Toten stehen für Team ${TEAM_NAMES[e.team]} auf`, '', { bad: e.team !== myTeam, prio: 4 }); else if (e.state === 'zu') announce(T('Der König schläft weiter'), T('Keiner war stärker in der Mitte'), { prio: 3 }); }
      else if (k === 'kiefer') { if (e.state === 'heulen') announce(T('Der Schädel heult'), T('Gleich schließen die Zähne die Mitte ein. Beute im Maul zählt doppelt'), { prio: 4 }); else if (e.state === 'zu') announce(T('Das Maul ist zu'), T('Niemand kommt hinein oder heraus'), { prio: 4 }); else if (e.state === 'auf' && e.team >= 0) announce(e.team === myTeam ? T('Eure Meute geht auf die Jagd') : T`Team ${TEAM_NAMES[e.team]} geht auf die Jagd`, T('Mehr Schaden und Tempo für 25 Sekunden'), { prio: 3 }); }
      else if (k === 'schwinge') { if (e.state === 'ruf') announce(T('Der Stahlfalke ruft'), T('Gleich breitet er die Schwingen über den Abgrund'), { prio: 4 }); else if (e.state === 'auf') announce(T('Die Schwingen sind offen'), T('Im Westen und Osten trägt euch der Wind hinüber'), { prio: 4 }); else if (e.state === 'rasseln') announce(T('Runter von den Federn!'), T('Wer stehen bleibt, wird abgeworfen'), { bad: true, prio: 4 }); }
      else if (k === 'nacht') { if (e.state === 'warn') announce(T('Der Hirsch schließt die Augen'), T('Gleich wird es Nacht'), { bad: true, prio: 4 }); else if (e.state === 'nacht') announce(T('Es ist Nacht'), T('Ihr seht nur, was nah ist. Im Mondlicht sieht euch jeder'), { bad: true, prio: 4 }); }
      else if (k === 'ochse') { if (e.state === 'warn') announce(T('Der Berg strauchelt'), e.ecke === myTeam ? T('Gleich rutscht alles in eure Ecke') : T('Gleich rutschen alle in Pfeilrichtung'), { bad: e.ecke === myTeam, prio: 4 }); else if (e.state === 'kippt') announce(T('Der Boden kippt'), T('Bergauf kommt ihr nur langsam voran'), { bad: e.ecke === myTeam, prio: 4 }); }
      else if (k === 'strom') { if (e.state === 'warn') announce(T('Der Krebs greift nach der Mauer'), T('Runter von der leuchtenden Bahn'), { bad: true, prio: 4 }); else if (e.state === 'bruch') announce(T('Die Mauer bricht'), T('Der Strom teilt das Feld'), { bad: true, prio: 4 }); }
      else if (k === 'hammer') { if (e.state === 'warn') announce(T('Der Hammer fällt'), T('Raus aus dem Schatten'), { bad: true, prio: 4 }); else if (e.state === 'glut') announce(T('Das Sterneisen glüht'), T('Haltet die Mitte und nehmt es euch'), { prio: 3 }); else if (e.state === 'sterneisen') announce(e.team === myTeam ? T('Eure Waffen glühen') : T`Team ${TEAM_NAMES[e.team]} holt das Sterneisen`, '', { bad: e.team !== myTeam, prio: 3 }); }
      else if (k === 'bridge') { const s = e.state; if (s === 'warn') { announce(T('Die Brücke dreht sich'), T`In ${Math.max(1, Math.round((sim.bridge?.nextAt ?? 10) - sim.time))} Sekunden wechseln die Wege`, { prio: 1 }); feed('', T('Die Brücke dreht gleich'), '#ffc46a'); } else if (s === 'turn') feed('', T('Die Brücke dreht sich'), '#ffc46a'); }
      else if (k === 'barracksHit') { const b = sim.barracks.find(x => x.id === e.id); if (b && b.team === myTeam) { spot(b.x, b.z); if (once('b' + b.id, 14)) { mini.ping(b.x, b.z, '#ff5a40'); alarm(); app.sound?.('alarm', b.x, b.z); b.slot === me ? announce(T('Deine Kaserne wird angegriffen'), T('Leertaste: hinspringen'), { bad: true, prio: 2 }) : feed('haus', T`Kaserne von ${sim.players[b.slot]?.name} wird angegriffen`, '#ffb09c'); } const p = pips[myTeam].list.find(q => q.b === b); if (p) { p.classList.add('alarm'); clearTimeout(p.t); p.t = setTimeout(() => p.classList.remove('alarm'), 2600); } } }
      else if (k === 'barracksDown') { const v = sim.players[e.slot], by = sim.players[e.by]; spot(e.x, e.z); mini.ping(e.x, e.z, TEAM_COLORS[e.team]); feed('haus', e.slot === me ? T('Deine Kaserne ist gefallen') : v ? T`Kaserne von ${v.name} ist gefallen` : T('Eine Kaserne ist gefallen'), TEAM_COLORS[e.team]); announce(e.slot === me ? T('Deine Kaserne ist gefallen') : T('Eine Kaserne ist gefallen'), e.slot === me ? (sim.teamOut?.[myTeam] ? '' : T('Dein Held kämpft weiter')) : T`Team ${TEAM_NAMES[e.team]}${by ? T(', zerstört von ') + by.name : ''}`, { bad: e.team === myTeam, prio: 3 }); }
      else if (k === 'teamOut') announce(T`Team ${TEAM_NAMES[e.team]} ist ausgeschieden`, '', { bad: e.team === myTeam, prio: 3 });
      else if (k === 'center') { if (e.team === myTeam && once('c', 25)) feed('', T('Dein Team hält die Mitte'), '#e2bd6b'); }
      else if (k === 'flut') { const t = FLUTTEXT[e.phase]; if (t) announce(t[0], t[1], { prio: 4 }); }
      else if (k === 'finalPhase') announce(T('Die letzte Schlacht'), T('Kasernen heilen nicht mehr und fallen immer schneller'), { prio: 3 });
      else if (k === 'burn') { announce(T('Die Kasernen brennen'), data.match?.burnSparesCenter ? T('Haltet die Mitte, dann bleiben eure verschont') : T('Jetzt entscheidet der letzte Angriff'), { bad: true, prio: 4 }); feed('haus', data.match?.burnSparesCenter ? T('Alle Kasernen brennen. Haltet die Mitte!') : T('Alle Kasernen brennen'), '#ffb09c'); }
      else if (k === 'siege' && e.slot === me && once('s', 100)) { const u = sim.units.get(e.id); feed('', T`Verstärkung: ${u ? unitName(data, u.type) : T('Belagerungseinheit')}`, '#e2bd6b'); }
      else if (k === 'levelup') { const u = sim.units.get(e.id); if (u?.slot === me) { feed('', T`Heldenstufe ${e.level}`, '#e2bd6b'); refreshTip(); } }
      else if (k === 'respawn') { const u = sim.units.get(e.id); if (u?.slot === me && sim.time > 5) { toast(P().h2 ? T`${heroName(data, u.type)} ist zurück` : T('Dein Held ist zurück')); spot(u.x, u.z); } }
      else if (k === 'upgrade' && e.slot === me) { refreshTip(); const q = P().h2; if (e.what === 'Hero2' && q && !zweit.da) { zweit.da = true; toast(T`${heroName(data, q.hero)} kämpft jetzt für dich. Taste F3 wählt ihn.`); const b = sim.units.get(q.heroId); if (b) spot(b.x, b.z); } }
      else if (k === 'denied' && e.slot === me) { const v = vLetzte && sim.time - vLetzte.t < 1.5 ? vLetzte.s.sagen[e.reason === 'target' && vLetzte.s.id === 'lager' ? lagerGrund() : e.reason] : null; vLetzte = null; toast(v || DENIED[e.reason] || T('Das geht gerade nicht'), true); app.sound?.('nein'); }
      else if (k === 'ping') ping(e.x, e.z);
      else volksereignis(e);
    }
  }
  // ---------- laufende Anzeige
  let last = 0, lastHist = -9, chips = '', notices = new Set();
  function update(now, evs) {
    if (evs.length) events(evs);
    const rec = R(), u = hero(), p = P(); if (!p) return; if (rec.hero !== heroId) { zeige(rec.hero); last = 0; }
    if (u) for (const b of at) { const cd = u.cd?.[b.k] || 0, m = (typeof u.cdMax === 'object' ? u.cdMax?.[b.k] : 0) || b.a?.cooldown || 1; css(b.d, '--cd', cd > 0 ? Math.min(1, cd / m).toFixed(3) : '0'); set(b.z, cd > 0 ? (cd < 1 ? dec(Math.max(.1, cd)) : Math.ceil(cd)) : ''); if (ready[b.k] && cd <= 0) { b.classList.remove('bereit'); void b.offsetWidth; b.classList.add('bereit'); } ready[b.k] = cd > 0; cls(b, 'laeuft', cd > 0); }
    for (const b of at) cls(b, 'zielt', input?.aiming === b.k);
    if (now - last < 90) return; last = now; volksbefehle(); cls(el, 'raus', !!sim.teamOut?.[myTeam] && !sim.over);
    set(uhr, clock(sim.time)); css(el, '--pegel', pegel()); const B = sim.bridge; cls(bruecke, 'warnung', B?.state !== 'idle' && B?.enabled !== false); set(bruecke, !B || B.enabled === false || (B.state === 'idle' && B.nextAt - sim.time > 30) ? '' : B.state === 'turn' ? T('Brücke dreht sich') : T`Brücke dreht in ${clock(Math.max(0, B.nextAt - sim.time))}`);
    for (const t of pips) { let any = false; for (const x of t.list) { any ||= x.b.alive; const bild = sim.players[x.b.slot]?.hero; if (x.held !== bild) { x.held = bild; x.style.backgroundImage = `url(${bild ? PORTRAIT(bild) : ICON('up_Tier' + (sim.players[x.b.slot]?.race || 'Human'))})`; } cls(x, 'tot', !x.b.alive); css(x.f, '--f', x.b.alive ? Math.max(.08, x.b.hp / x.b.maxHp).toFixed(3) : '0'); } cls(t, 'raus', !any); }
    const c = sim.center?.team ?? -1, bonus = data.match?.centerHoldBonusGoldPerSecond; css(mitteI, '--c', c >= 0 ? TEAM_COLORS[c] : '#6b6d74'); if (c === myTeam) { set(mitteText, T('Dein Team hält die Mitte: ')); set(mitteGold, T`+${dec(bonus)} Gold pro Sekunde`); } else { set(mitteText, c >= 0 ? T`Team ${TEAM_NAMES[c]} hält die Mitte` : (sim.center?.share || []).filter(x => x > 0).length > 1 ? T('Die Mitte ist umkämpft') : sim.time < (data.match?.barracksInvulnerableUntil || 0) ? T`Die Mitte ist frei. Kasernen geschützt bis ${clock(data.match.barracksInvulnerableUntil)}` : T('Die Mitte ist frei')); set(mitteGold, ''); }
    // Held
    cls(held, 'tot', !u); if (u) { lp.set(u.hp, u.maxHp); mp.set(u.mana, u.maxMana); set(stufe, u.level); css(stufeBox, '--f', u.xpNext ? xpShare(u) : 1); buffs(u); } else { lp.set(0, 0); mp.set(0, 0); clear(effekte); set(wZahl, rec.heroRespawnAt ? Math.max(0, Math.ceil(rec.heroRespawnAt - sim.time)) : ''); }
    const o = andrer(); zweit.hidden = !o; if (o) { const q = o.heroAlive ? sim.units.get(o.heroId) : null, s = PORTRAIT(o.hero); if (zweit._s !== s) { zweit._s = s; zBild.src = s; attr(zweit, 'aria-label', heroName(data, o.hero)); } set(zTaste, input?.heldNr ? 'F1' : 'F3'); cls(zweit, 'weg', !q); zLeben.set(q ? q.hp : 0, q ? q.maxHp : 1); set(zZahl, !q && o.heroRespawnAt ? Math.max(0, Math.ceil(o.heroRespawnAt - sim.time)) : ''); }
    for (const b of at) { const l = u?.abilityLevel?.[b.k] ?? (u ? 1 : 0), mana = u?.manaCost?.[b.k] ?? b.a?.mana ?? 0; cls(b, 'fern', !l); cls(b, 'ohne', l && u && u.mana < mana); set(b.kost, l && mana ? mana : ''); }
    const n = count(p.items); sachen.forEach((s, i) => { if (i < n && !s.firstChild) s.append(img(ICON(ITEMS[i][1]))); });
    // Ausbau
    const bk = sim.barracks.find(x => x.slot === me); set(kTitel, bk?.alive === false ? T('Kaserne gefallen') : T`Kaserne, Stufe ${p.tier}`); set(kGold, num(Math.floor(p.gold)));
    for (const b of waren) { b.now = b.what === 'HeroItem' && p.costs?.Hero != null ? 'Hero' : b.what; const r = shopRow(data, p, b.now), frueh = b.now === 'Hero2' && !p.h2 && r.price != null && sim.time < ab2, ok = r.price != null && p.gold >= r.price && !frueh; const name = b.now === 'Hero' ? T('Held sofort zurückholen') : r.name; set(b.n, name); if (b.ariaLabel !== name) b.ariaLabel = name; set(b.p, frueh ? T`ab ${clock(ab2)}` : r.price == null ? (b.now === 'Hero2' ? '' : T('voll')) : num(r.price)); cls(b, 'geht', ok); cls(b, 'fertig', r.price == null); css(b.sp, '--f', r.price == null || ok ? 0 : Math.min(1, p.gold / r.price).toFixed(2)); const s = ICON(b.now === 'Hero' ? 'up_Hero' : r.icon); if (b.pic._u !== s) { b.pic._u = s; b.pic.src = s; } }
    set(truppen, `${p.unitCount} / ${p.unitCap}`);
    for (const b of freunde.children) { if (!b.p.hero) { const k = sim.barracks.find(x => x.slot === b.p.slot); b.l.set(k?.alive ? k.hp : 0, k?.maxHp || 1); set(b.t, T('Stufe ') + (b.p.tier || 0)); cls(b, 'tot', !k?.alive); continue; } const q = sim.units.get(b.p.heroId), al = b.p.heroAlive && q; b.l.set(al ? q.hp : 0, al ? q.maxHp : 1); set(b.t, al ? q.level : b.p.heroRespawnAt ? Math.max(0, Math.ceil(b.p.heroRespawnAt - sim.time)) + ' s' : ''); cls(b, 'tot', !al); }
    selection(); mini.draw(sim, me, app.view4, innerWidth, innerHeight);
    if (sim.time - lastHist >= 5) { lastHist = sim.time; const v = [0, 0, 0, 0]; for (const q of sim.players) if (q) v[q.team] += q.goldEarned || 0; hist.push({ t: sim.time, v }); }
    if (tafel && now - tafelAt > 900) { tafelAt = now; overview(true); }
    net();
  }
  function xpShare(u) { const L = u.level, prev = 60 * (L - 1) * L, a = u.xp >= prev && u.xpNext > prev ? (u.xp - prev) / (u.xpNext - prev) : u.xp / u.xpNext; return Math.max(0, Math.min(1, a)).toFixed(3); }
  function buffs(u) { const ids = [...new Set((u.buffs || []).map(b => b.id))].filter(i => BUFFS[i]).slice(0, 3), k = ids.join(); if (effekte._k === k) return; effekte._k = k; clear(effekte).append(...ids.map(i => h('span' + (/stun|slow|weaken/.test(i) ? '.weh' : ''), BUFFS[i]))); }
  function selection() {
    const ids = input?.selection || new Set(), by = new Map(); let foe = null; for (const i of ids) { const u = sim.units.get(i); if (!u) continue; if (u.slot !== me) { foe = u; continue; } by.set(u.type, (by.get(u.type) || 0) + 1); }
    let ins = input?.inspect != null ? sim.units.get(input.inspect) || sim.barracks.find(b => b.id === input.inspect) : foe; if (hiddenFrom(ins, myTeam)) ins = null; const k = ins ? 'x' + ins.id + '|' + Math.ceil(ins.hp / 5) : [...by].map(q => q.join('×')).join() + (input?.rally ? 'r' : ''); if (k === chips) return; chips = k; clear(wahl);
    if (ins) { const pl = sim.players[ins.slot], f = h('i', { style: { '--f': ins.hp / ins.maxHp } }); wahl.append(h('div.chip' + (ins.team !== myTeam ? '.feind' : ''), { style: { '--c': TEAM_COLORS[ins.team] } }, h('b', { style: { color: TEAM_COLORS[ins.team] } }, pl?.name || ''), ins.type ? unitName(data, ins.type) : T`Kaserne, Stufe ${ins.tier}`, h('span.lb', f), ` ${Math.ceil(ins.hp)} / ${Math.round(ins.maxHp)}`)); return; }
    if (input?.rally) wahl.append(h('div.chip', h('b', T('Kaserne')), T('Rechtsklick setzt den Sammelpunkt')));
    if (by.size === 1 && by.has(heroId)) return; for (const [t, n] of by) wahl.append(h('button.chip', { type: 'button', onclick: e => input.filterType(t, e.shiftKey) }, h('b', n), unitName(data, t)));
  }
  function net() {
    const s = session.status; if (!s || !session.online) return; const w = s.waitingFor?.length || !s.connected; warten.style.display = w ? '' : 'none'; if (w) { const t = s.connected ? s.waitingText : T('Verbindung unterbrochen'); if (warten._t !== t + s.dropIn) { warten._t = t + s.dropIn; clear(warten).append(h('h2', t), s.dropIn != null ? h('p', T`In ${Math.ceil(s.dropIn)} Sekunden übernimmt der Computer.`) : ''); } }
    for (const n of s.notices || []) if (!notices.has('n' + n.id)) { notices.add('n' + n.id); feed('', n.text, n.kind === 'warn' ? '#ffb09c' : ''); } for (const c of s.chat || []) if (!notices.has('c' + c.id)) { notices.add('c' + c.id); feed('', c.text, '', c.name, `color-mix(in srgb, ${TEAM_COLORS[Math.floor((c.slot || 0) / 3)]} 65%, #fff)`); }
  }
  function chat() { if (!session.online) return; const i = h('input.eingabe.fest', { maxLength: 120, placeholder: T('Nachricht an alle, Eingabetaste sendet'), style: { left: '50%', bottom: '32rem', width: '60rem', transform: 'translateX(-50%)' }, onkeydown(e) { e.stopPropagation(); if (e.key === 'Enter') { if (this.value.trim()) session.chat(this.value.trim()); this.remove(); } if (e.key === 'Escape') this.remove(); }, onblur() { setTimeout(() => this.remove(), 0); } }); el.append(i); i.focus(); }
  return { el, update, vorzeigen, kartenbild: () => mini.vorbereiten(sim), toast, announce, feed, buy, ping, volkstexte: vText, volksbefehl: s => { vLetzte = { s, t: sim.time }; }, orderPing: (x, z, a) => mini.order(x, z, a), overview, chat, hist, get lastSpot() { return lastSpot; }, get overviewOpen() { return !!tafel; }, bind(i) { input = i; }, dispose() { hideTip(); clearTimeout(busy); el.remove(); } };
}
