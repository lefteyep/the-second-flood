// Steuerung wie in Warcraft: Maus, Tastatur, Touchpad, einfache Fingerbedienung.
import { T } from './texte/index.js';
import { h } from './ui/dom.js';
import { settings } from './ui/settings.js';
import { topModal, toggleFullscreen } from './ui/widgets.js';
import { ability, DENIED } from './ui/texts.js';
import { heightAt } from './shared/map.js';
import { zeiger } from './zeiger.js';
const CAST = { KeyQ: 'Q', KeyW: 'W', KeyE: 'E', KeyR: 'R' }, KEEP = new Set(['F1', 'F2', 'F3', 'F10', 'Tab', 'Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Slash', 'Quote', 'Backspace']);
const PITCH = Math.sin(56 * Math.PI / 180);
export function createInput(app, { canvas, view, sim, session, hud, me, data }) {
  const P = () => sim.players[me], team = P()?.team ?? 0, selection = new Set(), groups = {}, keys = new Set(), off = [], box = h('div.rahmenwahl'); document.body.append(box);
  let mx = innerWidth / 2, my = innerHeight / 2, inside = false, mode = null, aiming = null, aimHeld = false, down = null, right = null, mid = null, lastClick = { t: 0, x: 0, y: 0, id: null }, lastKey = { k: '', t: 0 }, inspect = null, rally = false, enabled = true, queued = null, jumped = null, camT = 0, aussen = null, spur = [0, 0], fahrt = 0, wasAlive = true, heroSel = false, pickT = 0, hoverId = null;
  const on = (t, n, f, o) => { t.addEventListener(n, f, o); off.push(() => t.removeEventListener(n, f, o)); };
  const voll = () => !!document.fullscreenElement, maus = zeiger(); maus.binde(canvas, () => settings.fang !== false && voll() && enabled && !topModal() && !document.body.classList.contains('touch'), t => hud.toast(t));
  // Bis zu zwei eigene Helden: Anzeige und Q W E R gelten für den aktiven
  let aktiv = 0; const alle = () => { const p = P(); return p ? p.h2 ? [p, p.h2] : [p] : []; }, rec = () => alle()[aktiv] || P(), lebt = r => r?.heroAlive ? sim.units.get(r.heroId) : null, hero = () => lebt(rec());
  function setzeHeld(n) { if (n === aktiv || !alle()[n]) return; cancelAim(); queued = null; aktiv = n; wasAlive = !!hero(); }
  const xy = e => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const mine = id => { const u = sim.units.get(id); return u && u.slot === me && !u.fixed; };
  const pick = (x, y) => { try { return view.pick(x, y); } catch { return null; } };
  // Knapp daneben zählt: nächster sichtbarer Gegner im Umkreis von r Bildpunkten um den Mauszeiger
  function near(x, y, r) { let best = null, bd = r; for (const u of sim.units.values()) { if (u.team === team || u.dead || u.m?.invul || sim.hidden?.(u, team)) continue; const g = heightAt(u.x, u.z), a = view.project(u.x, g, u.z), b = view.project(u.x, g + 1.8, u.z); if (a.x < x - 120 || a.x > x + 120) continue; const d = Math.hypot(x - a.x, y - Math.max(Math.min(y, a.y), b.y)) - Math.abs(a.y - b.y) * .3; if (d < bd) { bd = d; best = u; } } return best; }
  const reach = m => m === 'attack' ? 26 : m === 'beute' ? 40 : 14, foe = (p, x, y, m) => { const u = p?.unitId != null ? sim.units.get(p.unitId) : null; return u && u.team !== team ? u : p?.barracksId != null ? u : near(x, y, reach(m)) ?? u; };
  const onScreen = u => { const q = view.project(u.x, heightAt(u.x, u.z) + 1, u.z); return q.x > 40 && q.x < innerWidth - 40 && q.y > 40 && q.y < innerHeight - 190; };
  const look = (x, z) => { camT = performance.now(); view.cam.focus(x, z); };
  const api = {
    selection, get held() { return rec(); }, get heldNr() { return aktiv; }, get mode() { return mode; }, get aiming() { return aiming; }, get inspect() { return inspect; }, get rally() { return rally; },
    setMode(m) { cancelAim(); mode = m; document.body.classList.toggle('ziel-a', m === 'attack' || m === 'beute'); document.body.classList.toggle('ziel-m', m === 'move' || m === 'ping'); },
    select, selectHero, selectAll, castKey, sonder, orderGround, filterType, enable(b) { enabled = b; if (!b) { keys.clear(); cancelAim(); api.setMode(null); drop(); } }, update, stats: { move: 0, amove: 0, cast: 0, select: 0 },
    dispose() { maus.los(); off.forEach(f => f()); box.remove(); document.body.classList.remove('ziel-a', 'ziel-m'); },
  };
  function select(ids, add) { if (!add) selection.clear(); for (const i of ids) selection.add(i); const H = alle(); if (H.length > 1 && !selection.has(H[aktiv]?.heroId) && selection.has(H[1 - aktiv].heroId)) setzeHeld(1 - aktiv); inspect = null; rally = false; heroSel = false; view.setSelection([...selection]); }
  function selectHero(n = aktiv) { if (!alle()[n]) return hud.toast(T('Den zweiten Helden kaufst du mit Taste 6')); const u = lebt(alle()[n]); if (!u) { hud.toast(DENIED.dead); return; } setzeHeld(n); if (dbl('hero' + n) || !onScreen(u)) look(u.x, u.z); select([u.id]); app.sound?.('wahl', u); }
  function selectAll() { const ids = []; for (const u of sim.units.values()) if (u.slot === me && !u.fixed) ids.push(u.id); select(ids); if (dbl('all') && ids.length) center(ids); api.stats.select++; }
  function filterType(t, remove) { const k = [...selection].filter(i => (sim.units.get(i)?.type === t) !== !!remove); select(k); }
  function dbl(k) { const n = performance.now(), r = lastKey.k === k && n - lastKey.t < 380; lastKey = { k, t: r ? 0 : n }; return r; }
  function center(ids) { let x = 0, z = 0, n = 0; for (const i of ids) { const u = sim.units.get(i); if (u) { x += u.x; z += u.z; n++; } } if (n) look(x / n, z / n); }
  function who() { for (const i of selection) if (!mine(i)) selection.delete(i); if (selection.size) return [...selection]; const u = hero(); if (u) { select([u.id]); return [u.id]; } hud.toast(T('Wähle zuerst deine Truppen (F2)')); return null; } // Held tot und nichts gewählt: kein Befehl an das ganze Heer
  function submit(c) { return session.submit(c); }
  function orderGround(x, z, m = 'move') { if (rally) { submit({ t: 'rally', x, z }); hud.toast(T('Sammelpunkt gesetzt')); view.orderMarker(x, z, 'move'); return api.setMode(null); } const t = m === 'attack' ? 'amove' : 'move', ids = who(); if (!ids) return; submit({ t, ids, x, z }); api.stats[t]++; if (mode) api.setMode(null); }
  function orderAt(x, y, m = 'move', quiet) {
    const p = pick(x, y); if (!p) return; const u = quiet || rally ? null : foe(p, x, y, m), b = p.barracksId != null ? sim.barracks.find(q => q.id === p.barracksId) : null;
    if (!quiet && !rally && u && u.team !== team) { const ids = who(); if (!ids) return; submit({ t: 'attack', ids, target: u.id }); api.stats.amove++; if (mode) api.setMode(null); return 'x'; }
    if (!quiet && !rally && b && b.team !== team && b.alive) { const ids = who(); if (!ids) return; if (b.invulnerable) hud.toast(DENIED.invulnerable); submit(b.invulnerable ? { t: 'amove', ids, x: p.x, z: p.z } : { t: 'attack', ids, target: b.id }); api.stats.amove++; if (mode) api.setMode(null); return 'x'; }
    orderGround(p.x, p.z, m);
  }
  // ---------- Fähigkeiten
  function castKey(k, click) {
    const u = hero(); if (!u) return sim.barracks.some(b => b.slot === me && b.alive) ? hud.toast(DENIED.dead) : undefined; const a = ability(data, rec().hero, k, 1); if (!a) return; if (a.passive) return hud.toast(DENIED.passive);
    const no = sim.canCast(u, k); if (no && !soon(u, k, no)) return deny({ cd: 'cooldown', stun: 'stunned' }[no] ?? no);
    if (!a.range) return fire(k, u.x, u.z, null);
    if (mode) api.setMode(null); aiming = k; aimHeld = !click && settings.cast === 'hold'; document.body.classList.add('ziel-a'); preview();
  }
  // Volksbefehle der Tasten T und C; sie hängen immer am ersten Helden
  function sonder(i) {
    const s = hud.volkstexte?.[i], S = sim.sonder, p = P(); if (!s || !S || !p) return; if (s.ziel && mode === 'beute') return api.setMode(null); const h = lebt(p), steht = s.id === 'lager' && S.camps[me];
    if (!h) return deny('dead'); if (!steht && sim.time < (i ? S.ready2 : S.ready)[me]) return deny('cooldown'); hud.volksbefehl(s);
    if (s.ziel) return api.setMode('beute'); if (s.id === 'lager') return submit(steht ? { t: 'camp', off: true } : { t: 'camp', x: h.x, z: h.z }); submit({ t: { stampede: 'stampede', flut: 'tide', wall: 'wall' }[s.id] });
  }
  function beute(x, y) { const u = foe(pick(x, y), x, y, 'beute'), s = hud.volkstexte?.[0]; api.setMode(null); if (!u || u.team === team) { hud.toast(s?.sagen.target); app.sound?.('nein'); return; } if (s) hud.volksbefehl(s); submit({ t: 'prey', target: u.id }); }
  function deny(r) { hud.toast(DENIED[r]); app.sound?.('nein'); }
  // Ein Druck kurz vor Ende von Abklingzeit oder Betäubung geht nicht verloren: er wird gemerkt und beim ersten möglichen Schritt ausgeführt
  function soon(u, k, no) { return no === 'cd' ? u.cd[k] <= .4 : no === 'stun' && u.buffs.every(b => !(b.m?.stun || b.m?.silence) || b.until - sim.time <= .4); }
  function fire(k, x, z, target) { cancelAim(); const u = hero(); if (!u) return; const no = sim.canCast(u, k); if (no && soon(u, k, no)) { queued = { k, x, z, target, until: performance.now() + 700 }; return; } send(k, x, z, target); }
  function send(k, x, z, target) { queued = null; submit({ t: 'cast', key: k, x, z, target, ...(P().h2 ? { id: rec().heroId } : {}) }); api.stats.cast++; }
  function fireAt(px, py) { const k = aiming, p = pick(px, py); if (!p) return cancelAim(); const u = p.unitId != null ? null : near(px, py, 14); fire(k, u ? u.x : p.x, u ? u.z : p.z, u?.id ?? p.unitId ?? null); }
  function cancelAim() { if (aiming) { aiming = null; view.aim(null); if (!mode) document.body.classList.remove('ziel-a'); } }
  function preview() { const p = pick(mx, my); if (p) view.aim({ key: aiming, hero: rec().hero, id: rec().heroId, x: p.x, z: p.z }); }
  // ---------- Maus
  on(canvas, 'contextmenu', e => e.preventDefault()); on(document, 'contextmenu', e => { if (!e.target.closest?.('input')) e.preventDefault(); });
  on(canvas, 'pointerdown', e => {
    canvas.focus?.({ preventScroll: true }); if (!enabled) return; if (e.pointerType === 'touch') return touchDown(e); e.preventDefault(); [mx, my] = xy(e); try { canvas.setPointerCapture(e.pointerId); } catch { /* egal */ }
    if (e.button === 1) { mid = { x: mx, y: my }; return; }
    if (e.button === 2 || (e.button === 0 && e.ctrlKey && /Mac/.test(navigator.platform))) { if (aiming) return cancelAim(); if (mode) return api.setMode(null); if (orderAt(mx, my) !== 'x') right = { t: performance.now(), x: mx, y: my }; return; }
    if (e.button !== 0) return;
    if (aiming) return fireAt(mx, my);
    if (mode === 'ping' || e.altKey) { const p = pick(mx, my); if (p) hud.ping(p.x, p.z); return api.setMode(null); }
    if (mode === 'beute') return beute(mx, my);
    if (mode) return orderAt(mx, my, mode);
    down = { x: mx, y: my, add: e.shiftKey, all: e.ctrlKey };
  });
  on(canvas, 'pointermove', e => {
    if (e.pointerType === 'touch') return touchMove(e); [mx, my] = xy(e); inside = true;
    if (mid) { const s = mpp(); camT = performance.now(); view.cam.pan(-(mx - mid.x) * s, -(my - mid.y) * s / PITCH); mid = { x: mx, y: my }; }
    if (down && Math.hypot(mx - down.x, my - down.y) > 7) { const x = Math.min(mx, down.x), y = Math.min(my, down.y); box.style.cssText = `display:block;left:${x}px;top:${y}px;width:${Math.abs(mx - down.x)}px;height:${Math.abs(my - down.y)}px`; }
  });
  on(window, 'pointermove', e => { if (e.pointerType !== 'touch') { inside = true; aussen = null; if (e.movementX || e.movementY) spur = [e.movementX, e.movementY]; if (e.target !== canvas) { mx = e.clientX; my = e.clientY; } } });
  // Rutscht die Maus über den Rand hinaus (zweiter Bildschirm, Rahmen der Seite), fährt die Kamera in diese Richtung weiter
  on(document.documentElement, 'pointerleave', e => {
    inside = false; if (e.pointerType === 'touch' || maus.gefangen) return; const W = innerWidth, H = innerHeight, x = e.clientX, y = e.clientY, r = 3; let dx = x <= r ? -1 : x >= W - 1 - r ? 1 : 0, dz = y <= r ? -1 : y >= H - 1 - r ? 1 : 0;
    if (!dx && !dz) { const [a, b] = spur, tx = a < 0 ? x / -a : a > 0 ? (W - x) / a : 1e9, ty = b < 0 ? y / -b : b > 0 ? (H - y) / b : 1e9; if (tx < ty) dx = Math.sign(a); else dz = Math.sign(b); }   // schnelle Bewegung: der letzte Punkt liegt noch im Bild
    aussen = { dx, dz, t: performance.now() };
  });
  on(window, 'blur', () => { inside = false; aussen = null; keys.clear(); if (aimHeld) cancelAim(); drop(); });
  on(canvas, 'pointerup', e => {
    if (e.pointerType === 'touch') return touchUp(e); if (e.button === 1) mid = null; if (e.button === 2) right = null; if (e.button !== 0 || !down) return; const d = down; drop();
    if (Math.hypot(mx - d.x, my - d.y) > 7) { let ids = view.unitsInRect(d.x, d.y, mx, my).filter(mine); const sold = ids.filter(i => sim.units.get(i).kind !== 'hero'); void sold; if (!ids.length && d.add) return; api.stats.select++; if (d.add) select(ids, true); else if (ids.length) select(ids); return; }
    click(mx, my, d.add, d.all);
  });
  on(canvas, 'pointercancel', e => { drop(); right = mid = null; touches.delete(e.pointerId); });
  function drop() { down = null; box.style.display = 'none'; }
  function click(x, y, add, all) {
    const p = pick(x, y); if (!p) return; const u = p.unitId != null ? sim.units.get(p.unitId) : null, n = performance.now(), again = u && n - lastClick.t < 380 && lastClick.type === u.type; lastClick = { t: n, type: u?.type };
    if (u && u.slot === me && !u.fixed) {
      if (again || all) { const ids = view.unitsInRect(0, 0, innerWidth, innerHeight).filter(i => mine(i) && sim.units.get(i).type === u.type); return select(ids, add); }
      if (add && selection.has(u.id)) { selection.delete(u.id); view.setSelection([...selection]); return; } select([u.id], add); app.sound?.('wahl', u); return;
    }
    if (add) return; if (u) { inspect = u.id; rally = false; return; }
    if (p.barracksId != null) { const b = sim.barracks.find(q => q.id === p.barracksId); inspect = b.id; rally = false; if (b.slot === me && b.alive) { select([]); rally = true; } return; }
    inspect = null; rally = false;                            // Klick ins Leere behält die Auswahl: schont Anfänger
  }
  on(window, 'wheel', e => { if (!enabled || e.target.closest?.('.schleier, .bild')) return; e.preventDefault(); const f = e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1; let d = e.deltaY * f; if (e.ctrlKey) d *= 6; view.cam.zoom(Math.max(-2.5, Math.min(2.5, d / 100))); }, { passive: false });
  const mpp = () => 2 * (view.cam.height || 30) * Math.tan(19 * Math.PI / 180) / Math.max(1, innerHeight);
  // ---------- Finger: ziehen = Kamera, tippen = wählen oder befehlen, zwei Finger = zoomen
  const touches = new Map(); let tap = null, pinch = 0;
  function touchDown(e) { e.preventDefault(); document.body.classList.add('touch'); touches.set(e.pointerId, xy(e)); tap = touches.size === 1 ? { p: xy(e), t: performance.now() } : null; pinch = 0; if (aiming) { [mx, my] = xy(e); preview(); } }
  function touchMove(e) { const o = touches.get(e.pointerId); if (!o) return; const n = xy(e); touches.set(e.pointerId, n); if (tap && Math.hypot(n[0] - tap.p[0], n[1] - tap.p[1]) > 12) tap = null; if (aiming) { [mx, my] = n; return preview(); } if (touches.size === 1 && !tap) { const s = mpp(); camT = performance.now(); view.cam.pan(-(n[0] - o[0]) * s, -(n[1] - o[1]) * s / PITCH); } if (touches.size === 2) { const [a, b] = [...touches.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) view.cam.zoom((pinch - d) / 40); pinch = d; } }
  function touchUp(e) { touches.delete(e.pointerId); const p = xy(e); if (aiming) return fireAt(...p); if (!tap) return; tap = null; if (mode) { if (mode === 'ping') { const q = pick(...p); if (q) hud.ping(q.x, q.z); return api.setMode(null); } if (mode === 'beute') return beute(...p); return orderAt(...p, mode); } const q = pick(...p), u = q?.unitId != null ? sim.units.get(q.unitId) : null; if (u?.slot === me) return click(...p); if (selection.size || hero()) orderAt(...p, u || q?.barracksId != null || near(...p, 26) ? 'attack' : 'move'); }
  // ---------- Tastatur
  on(window, 'keydown', e => {
    if (e.target.matches?.('input:not([type=range]), textarea, select')) return; const c = e.code;
    if (c === 'Escape' || c === 'F10') { e.preventDefault(); if (e.repeat) return; if (aiming) return cancelAim(); if (mode) return api.setMode(null); const m = topModal(); if (m) return m.closable && m.close(); if (hud.overviewOpen) return hud.overview(false); return app.pauseMenu(); }
    if (KEEP.has(c) || (e.ctrlKey && /^(Digit|Key[ASDEFGHQR])/.test(c))) { if (!topModal() || c !== 'Tab') e.preventDefault(); }
    if (!enabled || topModal()) return; if (e.metaKey) return;
    if (c === 'Tab') { if (!e.repeat) hud.overview(true); return; }
    if (c.startsWith('Arrow')) { keys.add(c); return; } if (e.repeat) return;
    const g = /^Digit([7-9])$/.exec(c); if (g) { const n = g[1]; if (e.shiftKey || e.ctrlKey) { groups[n] = [...selection].filter(mine); hud.toast(groups[n].length ? T`Gruppe ${n} gemerkt` : T('Wähle zuerst Truppen')); } else { const ids = (groups[n] || []).filter(mine); if (!ids.length) return hud.toast(T`Gruppe ${n} ist leer`); select(ids); if (dbl('g' + n)) center(ids); } return; }
    if (e.ctrlKey || e.altKey) return; const s = /^(?:Digit|Numpad)([1-6])$/.exec(c); if (s) return hud.buy(s[1] - 1);
    if (CAST[c]) return aiming === CAST[c] && !aimHeld ? fireAt(mx, my) : castKey(CAST[c]);
    switch (c) {
      case 'KeyT': return sonder(0); case 'KeyC': return sonder(1); case 'KeyA': return api.setMode('attack'); case 'KeyM': return api.setMode('move'); case 'KeyG': return api.setMode('ping');
      case 'KeyS': { const ids = who(); if (ids) submit({ t: 'stop', ids }); return; } case 'KeyH': { const ids = who(); if (!ids) return; submit({ t: 'hold', ids }); } hud.toast(T('Stellung halten')); return;
      case 'F1': return selectHero(0); case 'F3': return selectHero(1); case 'KeyD': return selectHero(); case 'F2': case 'KeyF': return selectAll(); case 'KeyV': return toggleFullscreen(hud.toast);
      case 'Space': { const l = hud.lastSpot, q = l && l !== jumped ? l : hero() || l; jumped = l; if (q) look(q.x, q.z); return; } // erst zum Ereignis, beim nächsten Druck zurück zum Helden
      case 'Enter': case 'NumpadEnter': return hud.chat();
    }
  });
  on(window, 'keyup', e => { const c = e.code; keys.delete(c); if (c === 'Tab') hud.overview(false); if (CAST[c] && aiming === CAST[c] && aimHeld) fireAt(mx, my); });
  // ---------- je Bild
  function update(dt) {
    let dx = 0, dz = 0; if (keys.has('ArrowLeft')) dx--; if (keys.has('ArrowRight')) dx++; if (keys.has('ArrowUp')) dz--; if (keys.has('ArrowDown')) dz++;
    maus.pruefe(); const V = voll();
    if (enabled && settings.edgePan && !topModal() && !mid && (V || document.hasFocus())) {
      if (inside) { const m = V ? 6 : 12; if (mx <= m) dx--; if (mx >= innerWidth - m - 1) dx++; if (my <= m) dz--; if (my >= innerHeight - m - 1) dz++; }
      else if (aussen && (V || performance.now() - aussen.t < 1500)) { dx += aussen.dx; dz += aussen.dz; }        // im Fenster nur kurz, dort will man auch an die Reiter
      dx = Math.sign(dx); dz = Math.sign(dz);
    }
    fahrt = dx || dz ? Math.min(1, fahrt + dt * 6) : 0;                                                         // weich anfahren
    if ((dx || dz) && enabled) { const v = 36 * settings.camSpeed * dt * (.35 + .65 * (view.cam.height || 30) / 30) * (.35 + .65 * fahrt) / Math.hypot(dx, dz); view.cam.pan(dx * v, dz * v); camT = performance.now(); }
    if (!hero() && lebt(alle()[1 - aktiv])) setzeHeld(1 - aktiv);                                                   // fällt der aktive Held, übernimmt der andere
    const n = performance.now(), hu = hero();
    if (queued) { if (!hu || n > queued.until) queued = null; else if (!sim.canCast(hu, queued.k)) send(queued.k, queued.x, queued.z, queued.target); }
    if (hu && selection.has(hu.id)) heroSel = true;
    if (hu && !wasAlive) { for (const i of selection) if (!mine(i)) selection.delete(i); if (!selection.size || heroSel) select([hu.id], true); if (n - camT > 4000 && !onScreen(hu)) look(hu.x, hu.z); } wasAlive = !!hu; // Held ist zurück: gewählt und im Bild, wenn der Spieler nicht gerade woanders hinschaut
    if (right && n - right.t > 190 && Math.hypot(mx - right.x, my - right.y) > 14) { right = { t: n, x: mx, y: my }; orderAt(mx, my, 'move', true); }
    if (n - pickT > 60) {
      pickT = n; let ch = false; for (const i of selection) if (!sim.units.has(i)) { selection.delete(i); ch = true; } if (ch) view.setSelection([...selection]); if (inspect != null && !sim.units.has(inspect) && !sim.barracks.some(b => b.id === inspect && b.alive)) { inspect = null; rally = false; }
      if (aiming) { if (!hero()) cancelAim(); else preview(); } else if (enabled && inside) { const el = document.elementFromPoint(mx, my), p = el === canvas ? pick(mx, my) : null, id = (p ? foe(p, mx, my, mode)?.id : null) ?? p?.unitId ?? null; if (id !== hoverId) { hoverId = id; view.setHover(id); } const u = id != null ? sim.units.get(id) : null, b = p?.barracksId != null ? sim.barracks.find(q => q.id === p.barracksId) : null; if (!mode) document.body.classList.toggle('ziel-a', !!((u && u.team !== team) || (b && b.team !== team && !b.invulnerable))); }
    }
  }
  return api;
}
