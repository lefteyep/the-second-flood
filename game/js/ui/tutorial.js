// Sechs kurze Hinweise für das erste Spiel. Jeder wartet auf das, was der Spieler tut.
import { T } from '../texte/index.js';
import { h, clear, store } from './dom.js';
import { settings, change } from './settings.js';
const K = t => h('kbd', t);
export function createTutorial({ sim, me, input, hud, view, session }) {
  const P = () => sim.players[me], hero = () => { const p = P(); return p?.heroAlive ? sim.units.get(p.heroId) : null; }, touch = matchMedia('(pointer: coarse)').matches; let i = -1, offen = false, zeit = 0, since = 0, el = h('div.lehre.tafel.fest', { role: 'status' }), base = {}, leaving = 0, buys = 0, held = false; const offF = session.onFeedback?.(c => { if (c.t === 'buy') buys++; });
  const S = [
    { t: T('Führe deinen Helden'), p: () => [touch ? T('Tippe auf den Boden. Dein Held geht dorthin. ') : [T('Klicke mit der '), h('b', T('rechten Maustaste')), T(' auf den Boden. Dein Held geht dorthin. ')], T('Die Kamera bewegst du am Bildrand oder mit den Pfeiltasten.')], ok: () => input.stats.move > base.move, on() { const u = hero(); if (u) input.select([u.id]); } },
    { t: T('Führe deine Truppen'), p: () => [T('Neue Soldaten kommen alle 8 Sekunden von allein. Wähle alle mit '), K('F2'), T(', drücke '), K('A'), T(' und klicke Richtung Mitte. So greifen sie unterwegs alles an.')], ok: () => input.stats.amove > base.amove },
    { t: T('Setze eine Fähigkeit ein'), p: () => [settings.cast === 'hold' ? [T('Halte '), K('Q'), T(', ziele mit der Maus und lass los. ')] : [T('Drücke '), K('Q'), T(' und klicke auf das Ziel. ')], T('Am besten, wenn Gegner dicht beieinander stehen.')], wait: () => { const u = hero(); if (u) for (const q of sim.units.values()) if (q.team !== u.team && (q.x - u.x) ** 2 + (q.z - u.z) ** 2 < 400) return true; return false; }, ok: () => input.stats.cast > base.cast },
    { t: T('Baue dein Heer aus'), p: () => [T('Besiegte Gegner bringen Gold. Unten rechts gibst du es aus, mit den Tasten '), K('1'), T(' bis '), K('5'), T('. Waffen ('), K('2'), T(') helfen sofort allen Soldaten.')], wait: () => { const p = P(); return Object.values(p.costs || {}).some(c => c != null && c <= p.gold); }, ok: () => buys > base.buys },
    { t: T('Halte die Mitte'), p: () => [T('Wer am Brunnen die meisten Truppen hat, bekommt jede Sekunde extra Gold. Schicke dein Heer dorthin.')], ok: () => { const u = hero(); return sim.center?.team === P().team || (u && u.x * u.x + u.z * u.z < 200); } },
    { t: T('So gewinnst du'), p: () => [T('Zerstöre die Kasernen der anderen Teams. Bis 5:00 sind sie geschützt. Die Brücke dreht alle 3 Minuten: Achte auf die Anzeige oben. '), K(T('Leertaste')), T(' springt zum letzten Ereignis.')], ok: () => sim.time - since > 14 },
  ];
  function show(n) {
    i = n; if (i >= S.length) return end(true); zeit = sim.time; if (S[i].wait && !S[i].wait()) { offen = true; leaving = 0; el.style.display = 'none'; return; } offen = false; el.style.display = ''; since = sim.time; base = { ...input.stats, buys }; S[i].on?.(); leaving = 0; el.classList.remove('gut');
    clear(el).append(h('small', T`Tipp ${i + 1} von ${S.length}`), h('h3', S[i].t), h('p', S[i].p()), h('div.fuss', h('div.punkte', S.map((_, j) => h('i' + (j <= i ? '.war' : '')))), h('div', h('button.textknopf', { type: 'button', onclick: () => show(i + 1) }, T('Weiter')), h('button.textknopf', { type: 'button', onclick: () => end(true) }, T('Tipps ausblenden')))));
  }
  function end(done) { if (done) { store.set('gelernt', true); change('hints', false); } offF?.(); el.remove(); held = true; }
  hud.el.append(el); show(0); void view;
  return { update(now) { if (held) return; if (sim.teamOut?.[P().team]) return end(false); if (offen) { if (S[i].wait() || sim.time - zeit > 90) { const w = S[i].wait; S[i].wait = null; show(i); S[i].wait = w; } return; } if (leaving) { if (now > leaving) show(i + 1); return; } if (S[i].ok()) { leaving = now + 900; el.classList.add('gut'); } }, get step() { return i; }, dispose: () => end(false) };
}
