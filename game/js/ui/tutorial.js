// Sechs kurze Hinweise für das erste Spiel. Jeder wartet auf das, was der Spieler tut.
import { h, clear, store } from './dom.js';
import { settings, change } from './settings.js';
const K = t => h('kbd', t);
export function createTutorial({ sim, me, input, hud, view, session }) {
  const P = () => sim.players[me], hero = () => { const p = P(); return p?.heroAlive ? sim.units.get(p.heroId) : null; }, touch = matchMedia('(pointer: coarse)').matches; let i = -1, since = 0, el = h('div.lehre.tafel.fest', { role: 'status' }), base = {}, leaving = 0, buys = 0, held = false; const offF = session.onFeedback?.(c => { if (c.t === 'buy') buys++; });
  const S = [
    { t: 'Führe deinen Helden', p: () => [touch ? 'Tippe auf den Boden. Dein Held geht dorthin. ' : ['Klicke mit der ', h('b', 'rechten Maustaste'), ' auf den Boden. Dein Held geht dorthin. '], 'Die Kamera bewegst du am Bildrand oder mit den Pfeiltasten.'], ok: () => input.stats.move > base.move, on() { const u = hero(); if (u) input.select([u.id]); } },
    { t: 'Führe deine Truppen', p: () => ['Neue Soldaten kommen alle 8 Sekunden von allein. Wähle alle mit ', K('F2'), ', drücke ', K('A'), ' und klicke Richtung Mitte. So greifen sie unterwegs alles an.'], ok: () => input.stats.amove > base.amove },
    { t: 'Setze eine Fähigkeit ein', p: () => [settings.cast === 'hold' ? ['Halte ', K('Q'), ', ziele mit der Maus und lass los. '] : ['Drücke ', K('Q'), ' und klicke auf das Ziel. '], 'Am besten, wenn Gegner dicht beieinander stehen.'], ok: () => input.stats.cast > base.cast },
    { t: 'Baue dein Heer aus', p: () => ['Besiegte Gegner bringen Gold. Unten rechts gibst du es aus, mit den Tasten ', K('1'), ' bis ', K('5'), '. Waffen (', K('2'), ') helfen sofort allen Soldaten.'], ok: () => buys > base.buys },
    { t: 'Halte die Mitte', p: () => ['Wer am Brunnen die meisten Truppen hat, bekommt jede Sekunde extra Gold. Schicke dein Heer dorthin.'], ok: () => { const u = hero(); return sim.center?.team === P().team || (u && u.x * u.x + u.z * u.z < 200); } },
    { t: 'So gewinnst du', p: () => ['Zerstöre die Kasernen der anderen Teams. Bis 5:00 sind sie geschützt. Die Brücke dreht alle 3 Minuten: Achte auf die Anzeige oben. ', K('Leertaste'), ' springt zum letzten Ereignis.'], ok: () => sim.time - since > 14 },
  ];
  function show(n) {
    i = n; if (i >= S.length) return end(true); since = sim.time; base = { ...input.stats, buys }; S[i].on?.(); leaving = 0; el.classList.remove('gut');
    clear(el).append(h('small', `Tipp ${i + 1} von ${S.length}`), h('h3', S[i].t), h('p', S[i].p()), h('div.fuss', h('div.punkte', S.map((_, j) => h('i' + (j <= i ? '.war' : '')))), h('div', h('button.textknopf', { type: 'button', onclick: () => show(i + 1) }, 'Weiter'), h('button.textknopf', { type: 'button', onclick: () => end(true) }, 'Tipps ausblenden'))));
  }
  function end(done) { if (done) { store.set('gelernt', true); change('hints', false); } offF?.(); el.remove(); held = true; }
  hud.el.append(el); show(0); void view;
  return { update(now) { if (held) return; if (leaving) { if (now > leaving) show(i + 1); return; } if (S[i].ok()) { leaving = now + 900; el.classList.add('gut'); } }, get step() { return i; }, dispose: () => end(false) };
}
