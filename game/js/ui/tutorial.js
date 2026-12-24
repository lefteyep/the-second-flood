// Tipps für neue Spieler. Erst eine kurze Einführung (SCHRITTE: wartet auf das, was der Spieler tut), danach einzelne Tipps (TIPPS)
// genau dann, wenn sie helfen: der Held fällt, das Gold reicht, die Brücke dreht. Immer nur einer, jeder nur einmal.
// Liest nur den Stand der Simulation. In den Sätzen steht [Q] für eine Taste und *Wort* für Fettdruck.
import { T } from '../texte/index.js';
import { h, clear, store, css, clock, num, dec } from './dom.js';
import { settings, change, onChange } from './settings.js';
import { ability } from './texts.js';
import { abilitySpec } from '../sim/abilities.js';
const PAUSE = 14, GEDULD = 45;            // Sekunden zwischen zwei Tipps; so lange wartet ein Schritt der Einführung höchstens
const satz = s => s.split(/(\[[^\]]+\]|\*[^*]+\*)/).map(t => t[0] === '[' ? h('kbd', t.slice(1, -1)) : t[0] === '*' ? h('b', t.slice(1, -1)) : t);
const GESEHEN = 'tippsGesehen';
/** Alle Tipps und die Einführung wieder von vorn */
export function tippsVonVorn() { store.set(GESEHEN, {}); change('tipps', true); }
/** einfuehrung: vom Titelbild gestartet, dann läuft sie in jedem Fall */
export function createTutorial({ sim, me, input, hud, view, session, einfuehrung = false }) {
  const M = sim.data.match, touch = matchMedia('(pointer: coarse)').matches, P = () => sim.players[me], team = P().team, kaserne = sim.barracks.find(b => b.slot === me);
  const rec = () => input.held || P(), hero = () => { const r = rec(); return r?.heroAlive ? sim.units.get(r.heroId) : null; }, frei = () => sim.time >= (M.barracksInvulnerableUntil || 0);
  const nah = (u, r, held) => { for (const q of sim.units.values()) if (q.team !== u.team && (!held || q.kind === 'hero') && (q.x - u.x) ** 2 + (q.z - u.z) ** 2 < r * r) return true; return false; };
  const kauf = k => { const p = P(), c = p.costs?.[k]; return c != null && p.gold >= c; }, ware = n => () => hud.el.querySelectorAll('.ware')[n - 1], teil = s => () => hud.el.querySelector(s);
  let gesehen = store.get(GESEHEN, {}), buys = 0, base = {}; const offF = session.onFeedback?.(c => { if (c.t === 'buy') buys++; }), cam = () => ({ x: view.cam.x, z: view.cam.z, h: view.cam.height });
  // Die erste Fähigkeit, die der Held gerade einsetzen kann, und wie man sie zielt
  const zauber = () => { const u = hero(); return u && ['Q', 'W', 'R'].find(k => !sim.canCast(u, k)); };
  const nurHeld = (k, id = rec().hero) => { const s = abilitySpec(sim.data, id, k); return !!s && (!!s.heroOnly || s.fx?.some(f => f.heroes)); };       // trifft nur Helden
  const zielen = (k, id = rec().hero) => { const s = abilitySpec(sim.data, id, k), a = ability(sim.data, id, k, 1); if (!a?.range || s.aim === 'self') return touch ? T('Tippe unten auf das Bild der Fähigkeit. Sie wirkt sofort.') : T`Drücke [${k}]. Sie wirkt sofort um deinen Helden.`;
    const wen = s.aim === 'ally' || ['heal', 'save', 'buff'].includes(s.ai) ? 0 : nurHeld(k, id) ? 2 : 1;
    if (touch) return [T('Tippe unten auf die Fähigkeit und dann auf deine Truppen.'), T('Tippe unten auf die Fähigkeit und dann auf die Gegner.'), T('Tippe unten auf die Fähigkeit und dann auf einen gegnerischen Helden.')][wen];
    return (settings.cast === 'hold' ? [T`Halte [${k}], ziele auf deine Truppen und lass los.`, T`Halte [${k}], ziele auf die Gegner und lass los.`, T`Halte [${k}], ziele auf einen gegnerischen Helden und lass los.`] : [T`Drücke [${k}] und klicke auf deine Truppen.`, T`Drücke [${k}] und klicke auf die Gegner.`, T`Drücke [${k}] und klicke auf einen gegnerischen Helden.`])[wen]; };
  const taste = k => () => [...hud.el.querySelectorAll('.taste')].find(b => b.k === k);
  // ---------- Einführung. ok: geschafft, wann: erst dann zeigen, lesen: Sekunden, nach denen es von selbst weitergeht
  const SCHRITTE = [
    { id: 'ziel', t: T('Dein Ziel'), p: () => T`Zerstöre die Kasernen der anderen Teams und schütze deine eigene. Bis ${clock(M.barracksInvulnerableUntil || 0)} sind alle unverwundbar.`, zeig: teil('.kopf'), lesen: 11 },
    { id: 'held', t: T('Führe deinen Helden'), p: () => touch ? T('Tippe auf den Boden. Dein Held geht dorthin.') : T('Klicke mit der *rechten Maustaste* auf den Boden. Dein Held geht dorthin.'), zeig: teil('.bildnis'), an() { const u = hero(); if (u) input.select([u.id]); }, wann: hero, ok: () => input.stats.move > base.move },
    { id: 'kamera', t: T('Sieh dich um'), p: () => touch ? T('Ziehe mit einem Finger das Bild. Mit zwei Fingern gehst du näher heran.') : T('Mit dem *Mausrad* gehst du näher heran. Maus am Bildrand oder Pfeiltasten bewegen die Kamera.'), ok: () => Math.abs(view.cam.height - base.cam.h) > 1.5 || Math.hypot(view.cam.x - base.cam.x, view.cam.z - base.cam.z) > 9 },
    { id: 'truppen', t: T('Führe dein Heer'), p: () => touch ? T('Soldaten kommen von allein. Tippe links auf F2, dann auf A und dann in die Mitte.') : T('Soldaten kommen von allein. [F2] wählt alle. Dann [A] und ein Klick in die Mitte: Sie greifen unterwegs alles an.'), zeig: teil('.karteklein'), wann: () => P().unitCount > 0, ok: () => input.stats.amove > base.amove },
    { id: 'mitte', t: T('Haltet die Mitte'), p: () => T`Habt ihr dort klar mehr als die Hälfte der Truppen, bekommt jeder im Team ${dec(M.centerHoldBonusGoldPerSecond)} Gold pro Sekunde extra.`, zeig: teil('.karteklein'), lesen: 12, ok: () => sim.center?.team === team },
    { id: 'zauber', t: () => { const a = ability(sim.data, rec().hero, zauber() || 'Q', 1); return a?.name || T('Setze eine Fähigkeit ein'); }, p: () => T('Dein Held hat Fähigkeiten. ') + zielen(zauber() || 'Q'), zeig: () => taste(zauber() || 'Q')(), wann: () => { const k = zauber(), u = hero(); return k && nah(u, 14, nurHeld(k)); }, ok: () => input.stats.cast > base.cast },
    { id: 'kaufen', t: T('Gib dein Gold aus'), p: () => touch ? T('Besiegte Gegner bringen Gold. Tippe rechts unten auf Waffen: Das hilft sofort allen Soldaten.') : T('Besiegte Gegner bringen Gold. [2] kauft Waffen und hilft sofort allen Soldaten. [1] holt neue Truppen.'), zeig: ware(2), wann: () => kauf('Weapon'), ok: () => buys > base.buys },
  ];
  // ---------- Tipps zur rechten Zeit. eilig: unterbricht die Einführung und wartet keine Pause ab. Der erste passende gewinnt
  const vText = hud.volkstexte || [];
  const TIPPS = [
    { id: 'gefallen', eilig: true, t: T('Dein Held kommt wieder'), p: () => { const c = P().costs?.Hero, s = Math.ceil((rec().heroRespawnAt || 0) - sim.time); return c == null || touch ? T`In ${s} Sekunden steht er wieder an deiner Kaserne. Dein Heer kämpft weiter.` : T`In ${s} Sekunden steht er wieder an deiner Kaserne. Mit [5] kommt er für ${num(c)} Gold sofort.`; }, zeig: teil('.bildnis'), wann: () => !P().h2 && !P().heroAlive && P().heroRespawnAt - sim.time > 5 && kaserne.alive, ok: () => P().heroAlive },
    { id: 'rueckzug', eilig: true, t: T('Zieh dich zurück'), p: () => T('Dein Held ist fast besiegt, und das bringt dem Gegner viel Gold. An deiner Kaserne heilt er schnell.'), zeig: teil('.bildnis'), wann: () => { const u = hero(); return u && u.hp < u.maxHp * .35 && nah(u, 14) && kaserne.alive && Math.hypot(u.x - kaserne.x, u.z - kaserne.z) > 20; } },
    { id: 'angriff', eilig: true, t: T('Deine Kaserne wird angegriffen'), p: () => touch ? T('Fällt sie, kommen keine neuen Soldaten mehr. Schicke dein Heer zurück.') : T('Fällt sie, kommen keine neuen Soldaten mehr. [Leertaste] zeigt sie dir, [F2] wählt dein Heer.'), zeig: teil('.karteklein'), wann: () => frei() && kaserne.alive && sim.time - (kaserne.lastHit ?? -99) < 3 },
    { id: 'verloren', eilig: true, t: T('Es ist noch nicht vorbei'), p: () => T('Deine Kaserne ist gefallen, aber dein Team steht noch. Kämpfe mit deinem Helden weiter.'), wann: () => !kaserne.alive && !sim.teamOut?.[team] },
    { id: 'feuer', eilig: true, t: T('Die Kasernen brennen'), p: () => T('Nur das Team, das die Mitte hält, bleibt verschont. Geht jetzt dorthin.'), zeig: teil('.karteklein'), wann: () => sim.burning && M.burnSparesCenter },
    { id: 'bruecke', eilig: true, t: T('Die Brücke dreht sich gleich'), p: () => T('Danach führen die Wege woanders hin. Wer auf ihr steht, fährt mit.'), zeig: teil('.kopf'), wann: () => sim.bridge?.enabled !== false && sim.bridge?.state === 'warn' },
    { id: 'bereit', eilig: true, t: T('Gleich wird es ernst'), p: () => T`Ab ${clock(M.barracksInvulnerableUntil)} kann jede Kaserne fallen. Sammle dein Heer und achte auf deine eigene.`, zeig: teil('.kopf'), wann: () => { const r = M.barracksInvulnerableUntil - sim.time; return r > 5 && r < 32; } },
    { id: 'zweiter', t: T('Ein zweiter Held'), p: () => touch ? T('Dein Gold reicht für einen zweiten Helden. Tippe rechts unten auf das sechste Bild.') : T('Dein Gold reicht für einen zweiten Helden: [6]. Mit [F1] und [F3] wechselst du zwischen beiden.'), zeig: ware(6), wann: () => sim.time >= (sim.T?.hero2At ?? 300) && !P().h2 && kauf('Hero2'), ok: () => !!P().h2 },
    { id: 'stufe6', t: T('Die stärkste Fähigkeit'), p: () => T('Dein Held hat Stufe 6 erreicht. ') + zielen('R'), zeig: taste('R'), wann: () => { const u = hero(); return u && u.level >= 6 && !sim.canCast(u, 'R') && nah(u, 16, nurHeld('R')); }, ok: () => (hero()?.cd?.R || 0) > 0 },
    { id: 'lernen', t: T('Dein Held wird stärker'), p: () => T('Er lernt mit jeder Stufe von allein dazu. Nur wenn er bei den Kämpfen ist, sammelt er viel Erfahrung.'), zeig: teil('.stufe'), wann: () => { const u = hero(); return u && u.level >= 2 && u.level < 6; } },
    { id: 'kaserne', t: T('Bessere Soldaten'), p: () => touch ? T('Baue deine Kaserne aus. Dann kommt mit jeder Welle auch eine stärkere Einheit.') : T('Mit [1] baust du die Kaserne aus. Dann kommt mit jeder Welle auch eine stärkere Einheit.'), zeig: ware(1), wann: () => P().tier === 0 && kauf('Tier') && kaserne.alive, ok: () => P().tier > 0 },
    { id: 'belagern', t: T('Greife eine Kaserne an'), p: () => touch ? T('Wähle dein ganzes Heer und schicke es gemeinsam zu einer Kaserne. Allein fällt sie kaum.') : T('Wähle mit [F2] dein ganzes Heer, dann *Rechtsklick* auf eine gegnerische Kaserne. Allein schafft es dein Held kaum.'), zeig: teil('.karteklein'), wann: () => sim.time > (M.barracksInvulnerableUntil || 0) + 25 && P().unitCount > 12 && kaserne.alive },
    { id: 'voll', t: T('Dein Heer ist voll'), p: () => T('Neue Soldaten kommen erst, wenn andere fallen. Greif an oder kaufe Verbesserungen.'), zeig: teil('.truppenzeile'), wann: () => P().unitCount >= P().unitCap },
    { id: 'schluss', t: T('Die letzte Schlacht'), p: () => T('Kasernen heilen nicht mehr und nehmen jede Minute mehr Schaden. Jetzt lohnt sich jeder Angriff.'), zeig: teil('.kopf'), wann: () => sim.finalPhase && !sim.burning && kaserne.alive },
    { id: 'volk', t: vText[0]?.name || '', p: () => T`Das kann nur dein Volk. Drücke [${vText[0].key}] und zeige mit der Maus auf das Bild, um mehr zu lesen.`, zeig: teil('.volkstasten'), wann: () => vText.length > 0 && sim.time > 60 && !!hero() && !touch },
    { id: 'gegenstand', t: T('Stärke deinen Helden'), p: () => touch ? T('Ein Gegenstand macht deinen Helden und die Soldaten um ihn stärker.') : T('[5] kauft einen Gegenstand. Er macht deinen Helden und die Soldaten um ihn stärker.'), zeig: ware(5), wann: () => sim.time > 120 && P().costs?.Hero == null && !(P().items?.length || P().items) && kauf('HeroItem') },
    { id: 'finden', t: T('Held aus den Augen verloren?'), p: () => T('[F1] wählt ihn. Zweimal schnell gedrückt springt die Kamera zu ihm. [Tab] zeigt alle Spieler.'), zeig: teil('.seitentasten'), wann: () => !touch && sim.time > 150 && !!hero() },
  ];
  // ---------- Anzeige
  const el = h('div.lehre.tafel.fest', { role: 'status' }), balken = h('i'); el.style.display = 'none'; hud.el.append(el);
  let jetzt = null, zeit = 0, dauer = 0, zuletzt = sim.time, ruhe = 2, fertig = 0, ziel = null, los = false, weg = false, wartet = 0, an = einfuehrung || settings.tipps;
  if (einfuehrung) for (const s of SCHRITTE) delete gesehen[s.id]; else if (store.get('gelernt', false) && !Object.keys(gesehen).length) for (const s of SCHRITTE) gesehen[s.id] = 1;     // kennt die Einführung schon
  const offen = () => SCHRITTE.filter(s => !gesehen[s.id]), merke = id => { gesehen[id] = 1; store.set(GESEHEN, gesehen); if (!offen().length) store.set('gelernt', true); };
  function markiere(e) { if (ziel === e) return; ziel?.classList.remove('zeigtauf'); ziel = e || null; ziel?.classList.add('zeigtauf'); }
  function zeige(s) {
    jetzt = s; zeit = 0; fertig = 0; base = { ...input.stats, buys, cam: cam() }; s.an?.(); const text = s.p(), kurs = SCHRITTE.includes(s); dauer = kurs ? s.lesen || GEDULD : Math.max(9, 5 + text.length * .075);
    el.classList.remove('gut'); el.classList.toggle('kurs', kurs); clear(el).append(...(kurs ? [h('small', T`Einführung ${SCHRITTE.indexOf(s) + 1} von ${SCHRITTE.length}`)] : []), h('h3', typeof s.t === 'function' ? s.t() : s.t), h('p', satz(text)),
      h('div.fuss', h('button.textknopf', { type: 'button', onclick: () => { merke(s.id); zu(kurs ? .3 : PAUSE); } }, kurs ? T('Weiter') : T('Verstanden')), h('button.textknopf.leise', { type: 'button', onclick: aus }, T('Tipps ausschalten'))), h('div.frist', balken)); css(balken, 'width', '100%'); el.style.display = ''; markiere(s.zeig?.());
  }
  function zu(pause) { jetzt = null; ruhe = pause; el.style.display = 'none'; markiere(null); }
  function aus() { store.set('gelernt', true); change('tipps', false); an = false; zu(0); hud.toast(T('Tipps sind aus. In den Einstellungen kannst du sie wieder einschalten.')); }
  const offS = onChange((k, v) => { if (k !== 'tipps') return; an = v; if (!v) return jetzt && zu(0); gesehen = store.get(GESEHEN, {}); });
  function naechster(eilig) { return TIPPS.find(t => !gesehen[t.id] && (!eilig || t.eilig) && t.wann()); }
  return {
    update() {
      if (weg) return;
      const dt = Math.max(0, Math.min(.5, sim.time - zuletzt)); zuletzt = sim.time; if (!an || sim.over || sim.teamOut?.[team] || hud.el.classList.contains('zu')) return jetzt && !an ? zu(0) : undefined;      // im Film und bei der Pause steht auch der Tipp still
      if (jetzt) {
        const kurs = SCHRITTE.includes(jetzt); if (!el.matches(':hover')) zeit += dt; if (jetzt.lesen || !kurs) css(balken, 'width', Math.max(0, 100 - 100 * zeit / dauer).toFixed(1) + '%');
        if (fertig) { if ((fertig -= dt) <= 0) { merke(jetzt.id); zu(kurs ? .5 : PAUSE); } return; }
        if (zeit > .8 && jetzt.ok?.()) { fertig = .9; el.classList.add('gut'); return; }
        if (!jetzt.eilig && !jetzt.lesen && zeit > 3) { const t = naechster(true); if (t) return zeige(t); }          // der unterbrochene kommt später noch einmal
        if (zeit >= dauer) { merke(jetzt.id); zu(kurs ? .5 : PAUSE); } return;
      }
      ruhe -= dt; const e = naechster(true); if (e && los) return zeige(e); if (ruhe > 0) return; los = true;
      const s = offen().find(x => !x.wann || x.wann()); if (s) return zeige(s);
      if (offen().length && (wartet += dt) < 60) return;                                                          // letzte Schritte warten auf Gold oder Gegner; nach einer Minute kommen auch andere Tipps
      const t = naechster(false); if (t) zeige(t);
    },
    get step() { return jetzt?.id ?? null; }, dispose() { if (weg) return; weg = true; offF?.(); offS(); markiere(null); el.remove(); },
  };
}
