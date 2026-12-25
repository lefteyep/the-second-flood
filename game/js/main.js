// Ablauf des Spiels: Titel -> Auswahl -> Laden -> Schlacht -> Ergebnis. Hält Simulation, Bild, Ton und Oberfläche zusammen.
import { T } from './texte/index.js';
import { eckenVoelker, heldenVerteilen } from './shared/aufstellung.js';
import { h, store, clear, bildUrl } from './ui/dom.js';
import { lager } from './lager.js';
import { settings, onChange, change, touched } from './ui/settings.js';
import { titleScreen, setupScreen, loadingScreen, endScreen, errorScreen, paintPortraits } from './ui/screens.js';
import { lobbyScreen } from './ui/lobby.js';
import { createStufe, STUFEN } from './stufe.js';
import { createVorausschau, kannNochKommen } from './vorausschau.js';
import { DAZU } from './render/ersatz.js';
import { sanft } from './render/luft.js';
import { createHud } from './ui/hud.js';
import { createInput } from './input.js';
import { createTutorial } from './ui/tutorial.js';
import { hdr } from './render/hdr.js';
import { modal, button, settingsBox, keysBox, confirmBox, volkstasten, closeAll, topModal, toggleFullscreen, hideTip } from './ui/widgets.js';
import { aiNames, heroName, raceInfo } from './ui/texts.js';

const PLAYABLE = ['Human', 'Orc', 'Elf', 'Undead', 'Tideshell', 'Bronzehorn', 'Dunefang']; // Völker mit Figuren. Die letzten drei zeigt erst der Schalter neueVoelker in data/browser_tuning.json; zum Ausprobieren reicht ?voelker=neu in der Adresse
if (/[?&]schau\b/.test(location.search)) globalThis.FW_SCHAU ||= { still: /[?&]still\b/.test(location.search) };
const VOELKER_NEU = !!globalThis.FW_SCHAU || new URLSearchParams(location.search).get('voelker') === 'neu';      // FW_SCHAU: die Lagerseite zeigt die drei neuen Völker zum Ansehen (schau.js)
const datei = async n => { const r = await fetch('data/' + n); if (!r.ok) throw new Error('Datei fehlt: ' + n); return n === 'browser_tuning.json' ? JSON.stringify({ ...await r.json(), neueVoelker: true }) : r.text(); };
// Bausteine der Oberfläche. ?ui=neu tauscht sie gegen ./ui2 (Entwurf, wartet auf Freigabe).
const UI = { titleScreen, setupScreen, loadingScreen, endScreen, errorScreen, lobbyScreen, createHud, createTutorial, settingsBox, paintPortraits }, NEU = new URLSearchParams(location.search).get('ui') === 'neu';
const SZENEN = new URLSearchParams(location.search).get('szenen') !== 'alt';   // ?szenen=alt: die bisherigen Kamerafahrten
const VERSION = '0.9.1', mock = window.__fwMock || {}, ui = document.getElementById('ui');
const LEVEL = ['easy', 'normal', 'hard'];
let canvas = document.getElementById('spiel'), view = null, regie = null, screen = null, game = null, audio = null, audioTried = false, raf = 0;
const sleep = ms => new Promise(r => setTimeout(r, ms)), nextFrame = () => new Promise(r => setTimeout(r, 30));

const app = {
  /** Dürfen die Heimatkarten gewählt werden? Schalter heimatkarten in data/browser_tuning.json, ?ohnekarten blendet den Schritt aus */
  get karten() { return !!app.data?.tuning?.heimatkarten && !/[?&]ohnekarten\b/.test(location.search); },
  data: null, version: VERSION, lobby: null, state: 'boot',
  show, quick: () => app.start(app.quickOpts()), tutorial: () => app.start({ ...app.quickOpts(), teamSize: 1, difficulty: 'easy', karte: '', einfuehrung: true }), start, startOnline: (m, l) => startOnline(m, l), leave, pauseMenu,
  toast(t) { if (game) return game.hud.toast(t); const n = h('div.zuruf.an', { style: { position: 'fixed', bottom: '3rem', zIndex: 70 } }, t); document.body.append(n); setTimeout(() => n.remove(), 3500); },
  sound(name, a, b) { try { audio?.ui?.(name, a, b); } catch (e) { warnOnce('Ton', e); } },
  lastOpts() { const o = store.get('match', {}), d = app.data, race = d.races.includes(o.race) ? o.race : d.races[0]; return { race, hero: d.race[race].heroes.includes(o.hero) ? o.hero : d.race[race].heroes[0], teamSize: [1, 2, 3].includes(o.teamSize) ? o.teamSize : 2, difficulty: LEVEL.includes(o.difficulty) ? o.difficulty : store.get('gelernt', false) ? 'normal' : 'easy', bridge: o.bridge !== false, team: o.team >= 0 && o.team < 4 ? o.team : 0, karte: KARTE_FEST ?? (app.karten && FELDER[o.karte] ? o.karte : '') }; },
  quickOpts: () => app.lastOpts(),
  view4: { ground4() { // Kameraausschnitt auf dem Boden für die kleine Karte
    const c = view?.cam; if (!c) return null; const d = c.height || 30, p = (c.pitch || 50) * Math.PI / 180, cy = Math.sin(p) * d, cz = c.z + Math.cos(p) * d, t = Math.tan(19 * Math.PI / 180), a = innerWidth / Math.max(1, innerHeight), out = [];
    for (const [u, v] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { const dy = -Math.sin(p) + v * t * Math.cos(p), dz = -Math.cos(p) - v * t * Math.sin(p), k = cy / Math.max(.05, -dy); out.push({ x: c.x + u * t * a * k, z: cz + dz * k }); } return out;
  } },
};
// ---------- Die drei neuen Völker aus dem Lager (lager.js): Sie erscheinen, sobald ihre Bilder für die Auswahl da sind. Die vier alten Völker warten nie darauf
const daten = { alt: null, neu: null };
async function voelkerDazu() {
  if (!lager?.voelker || VOELKER_NEU) return; await lager.wahl; const m = await import('./sim/data.js'), d = await m.loadData(datei); d.races = d.races.filter(r => PLAYABLE.includes(r)); daten.alt = app.data; daten.neu = d; volkstasten();
  if (!game && (app.state === 'title' || app.state === 'setup')) { app.data = d; screen?.voelkerNeu?.(); }
}
const ausLager = races => lager ? races.filter(r => PLAYABLE.indexOf(r) > 3) : [];
/** holt alles, was diese Völker brauchen, vor der Schlacht herüber: Mitten im Spiel soll nichts mehr nachkommen */
async function volkHolen(races, eilig, sag) { const l = ausLager(races), teil = l.map(() => 0); await Promise.all(l.map((r, i) => lager.gruppe(r, { eilig, stand: f => { teil[i] = f; sag?.(teil.reduce((a, b) => a + b, 0) / l.length); } }))); }
/** volles Modell des eigenen Helden früh holen, damit sein Auftritt es sicher zeigt; bleibt es aus, tritt das Kampfmodell auf */
function vollHolen(held) { const p = `assets/units/voll/${held}.glb`; if (lager?.kennt(p) && !lager.tot) lager.hole(p).catch(e => warnOnce('Volles Modell ' + held, e)); }
/** Lager ausgefallen: Von hier an gibt es nur noch die vier alten Völker */
function ohneLager(e) { console.warn('Neue Völker gehen gerade nicht: ' + e.message); lager.ende(e.message); if (daten.alt) app.data = daten.alt; }
const warned = new Set(); function warnOnce(k, e) { if (!warned.has(k)) { warned.add(k); console.error(k, e); } }
function setScreen(s) { hideTip(); screen?.dispose?.(); screen?.el.remove(); screen = s; if (s) ui.append(s.el); }
function show(name) {
  if (game) endGame(); closeAll(); app.state = name; canvas.style.visibility = 'hidden'; if (daten.neu) app.data = name === 'lobby' || lager.tot ? daten.alt : daten.neu;      // online spielen alle mit den vier Völkern, die jeder sicher hat
  setScreen(name === 'setup' ? UI.setupScreen(app) : name === 'lobby' ? UI.lobbyScreen(app) : UI.titleScreen(app)); music('menu'); vorladen();
}
function film(on) { try { audio?.intro?.(on); } catch (e) { warnOnce('Ton', e); } }
function music(m) { try { audio?.music?.(m); } catch (e) { warnOnce('Musik', e); } }

// ---------- Ton: erst nach dem ersten Klick erlaubt
// Das Tongerät anzulegen hält die Seite an, bis das Betriebssystem antwortet. Darum geschieht das schon vor dem Startbild; der Klick schaltet es nur noch ein.
let tonVor = null;
const tonVorab = () => tonVor ??= (async () => { const m = mock.audio || await import('./audio/audio.js'), t = await (m.createAudio || m.default)({ settings }); if (!/[?&]ohnetonvor\b/.test(location.search)) t.vorbereiten?.(); return t; })();
async function wakeAudio() {
  if (audioTried) return; audioTried = true;
  try { audio = await tonVorab(); audio.unlock?.(); volume(); music(game ? 'battle' : 'menu'); if (game) audio.setMatch?.(game.sim, game.me, view); } catch (e) { warnOnce('Ton fehlt', e); }
}
for (const t of ['pointerdown', 'keydown']) window.addEventListener(t, wakeAudio, { capture: true });
document.addEventListener('click', e => { const b = e.target.closest?.('button'); if (b && !b.disabled) app.sound('klick'); });
function volume() { try { audio?.setVolume?.({ master: settings.master, music: settings.music, sfx: settings.sfx }); } catch (e) { warnOnce('Lautstärke', e); } }
onChange((k, v) => { if (k === 'quality') view?.setQuality?.(v); if (k === 'hdr' && view) hdr(v, canvas); if (['master', 'music', 'sfx'].includes(k)) volume(); });

// ---------- Spiel vorbereiten
for (const t of ['click', 'keyup']) document.addEventListener(t, () => { if (screen?.wahl) vorladen(screen.wahl); });   // jede Änderung der Auswahl
function roster(o) {
  const d = app.data, vorrat = {}, name = r => (vorrat[r] ||= aiNames(r).sort(() => Math.random() - .5)).pop(), me = o.team * 3, zufall = n => Math.floor(Math.random() * n), plaetze = [], fest = { [o.team]: o.race };
  for (let t = 0; t < 4; t++) { if (o.races?.[t * 3] && t !== o.team) fest[t] = o.races[t * 3]; for (let i = 0; i < o.teamSize; i++) plaetze.push({ slot: t * 3 + i, held: t * 3 + i === me ? o.hero : null }); }
  const v = !o.manual && !o.races && vor?.o.race === o.race && vor.o.team === o.team ? vor : null, ecken = v?.ecken || eckenVoelker(d.races, fest, zufall), helden = v && v.o.hero === o.hero && v.o.teamSize === o.teamSize ? v.helden : heldenVerteilen(plaetze, ecken, r => d.race[r].heroes, zufall);
  const out = plaetze.map(({ slot }) => slot === me ? { slot, race: o.race, hero: o.hero, name: o.name || store.get('name', '') || T('Du'), ai: o.auto ? o.difficulty : null } : { slot, race: ecken[Math.floor(slot / 3)], hero: helden[slot], name: name(ecken[Math.floor(slot / 3)]), ai: o.difficulty });
  return { players: out, me, ecken, helden };
}
const mitFlut = o => !!(o.flut || app.data.tuning.match.flut?.an);      // sonst wird ihr Bild gar nicht erst gebaut
const ladung = l => ({ races: [...new Set(l.map(p => p.race))], heroes: [...new Set(l.map(p => p.hero).filter(Boolean))], corners: [0, 1, 2, 3].map(t => l.find(p => Math.floor(p.slot / 3) === t)?.race || 'Human') });
async function baueSicht() {
  if (view) return; const { createView } = await import('./render/view.js');
  try { view = await createView(canvas, { quality: settings.quality }); canvas.addEventListener?.('webglcontextlost', grafikWeg, { once: true }); if (settings.hdr) hdr(true, canvas); } catch (e) { console.error(e); const n = canvas.cloneNode(); canvas.replaceWith(n); canvas = n; throw new Error('grafik'); }
  if (SZENEN) try { regie = (await import('./szenen/regie.js')).createRegie({ view, ton: () => audio, an: () => settings.szenen || 'an' }); } catch (e) { warnOnce('Szenen', e); }
}
// ---------- Vorladen: Solange der Spieler im Menü wählt, entsteht dahinter schon die Schlacht, die er gleich startet: dieselben Völker in denselben Ecken.
// Ein Start wartet auf den Rest davon. Wählt der Spieler anders, bricht das Vorladen am nächsten Halt ab; geladene Bilder und Figuren bleiben.
// Schlachtfelder: Name der Karte in der Auswahl und ihr Eintrag unter match in browser_tuning.json. feld() schaltet genau eines ein, '' = Sonnenuhr. Online wird immer auf der Sonnenuhr gespielt.
const FELDER = { amboss: 'hammer', hafen: 'hafen', hirsch: 'nacht', ochse: 'ochse', glocke: 'glocke', kiefer: 'kiefer', falke: 'schwinge' }, KARTE_FEST = (k => FELDER[k] ? k : undefined)(new URLSearchParams(location.search).get('karte'));
function feld(name = '') { for (const [k, m] of Object.entries(FELDER)) app.data.match[m] = { ...app.data.match[m], an: k === name }; return name || ''; }
let vor = null, vorUhr = 0; const OHNE = /[?&]ohnevorladen\b/.test(location.search) || !!navigator.connection?.saveData;
function vorladen(wahl = app.lastOpts()) { vollHolen(wahl.hero);
  clearTimeout(vorUhr); if (OHNE || globalThis.FW_SCHAU || mock.view || game || app.state === 'loading' || document.hidden) return;
  if (vor && ['race', 'team', 'hero', 'teamSize', 'karte'].every(k => vor.o[k] === wahl[k])) return; const o = { ...wahl };
  vorUhr = setTimeout(async () => {
    const davor = vor, gleich = davor?.o.race === o.race && davor.o.team === o.team && davor.o.karte === o.karte, r = roster(o), l = r.players, ich = vor = { o, ecken: r.ecken, helden: r.helden, aus: false, stand: 0, sag: null }; if (davor) davor.aus = !gleich || davor.aus;
    const weiter = () => !ich.aus && !game, sag = f => { ich.stand = f; ich.sag?.(f); };
    ich.fertig = (async () => {
      await davor?.fertig; if (!weiter()) return; try {
        const { createSim } = await import('./sim/sim.js'); await baueSicht(); if (!weiter()) return; const ab = ausLager(ladung(l).races).length ? .3 : 0; await volkHolen(ladung(l).races, false, f => sag(f * ab)); if (!weiter()) return; await view.load({ ...ladung(l), karte: feld(o.karte), mitFlut: mitFlut({}), warmlauf: false, onProgress: f => sag(ab + f * (.7 - ab)) }); if (!weiter()) return;
        feld(o.karte); await view.vorwaermen?.(createSim({ data: app.data, seed: 1, teamSize: o.teamSize, bridge: true, players: l }), r.me, { weiter, onProgress: f => sag(.7 + f * .3) }); view.setMatch(null); ich.bereit = true;
      } catch (e) { warnOnce('Vorladen', e); }
    })();
  }, 350);
}
async function start(opts = {}) {
  const o = { ...app.lastOpts(), ...opts }; store.set('match', { race: o.race, hero: o.hero, teamSize: o.teamSize, difficulty: o.difficulty, bridge: o.bridge, team: o.team, karte: opts.einfuehrung ? app.lastOpts().karte : o.karte });
  const r = roster(o); return run({ seed: o.seed ?? Math.floor(Math.random() * 2 ** 31), teamSize: o.teamSize, bridge: o.bridge, karte: o.karte, players: r.players, me: r.me, race: o.race, hints: o.hints ?? true, einfuehrung: o.einfuehrung, manual: o.manual, flut: o.flut ?? (Number(new URLSearchParams(location.search).get('flut')) || undefined), again: () => start(opts) });
}
const startOnline = (m, lobby) => run({ seed: m.seed, teamSize: m.teamSize, bridge: m.bridge, players: m.players, me: m.localSlot, race: m.players.find(p => p.slot === m.localSlot)?.race, lobby, hints: false });

// Die Grafikkarte wurde zurückgesetzt (Treiber, Speicher voll): Gepackte Bilder liegen nur noch dort, also mit neuer Leinwand von vorn
function grafikWeg() { endGame(); closeAll(); const n = canvas.cloneNode(); canvas.replaceWith(n); canvas = n; view = regie = null; app.state = 'fehler'; setScreen(UI.errorScreen(app, T('Die Grafikkarte wurde zurückgesetzt'), T('Die Schlacht ist leider verloren gegangen. Starte im Hauptmenü eine neue.'))); }
let ticket = 0;
async function run(o) {
  if (game) endGame(); clearTimeout(vorUhr); const my = ++ticket, stale = () => my !== ticket; closeAll(); app.state = 'loading'; const load = UI.loadingScreen(app, o); setScreen(load); music('menu');
  let wache, tick; const steht = new Promise((_, nein) => { let still = 0; wache = setInterval(() => { if (stale()) clearInterval(wache); else if (!document.hidden && ++still >= 120) { clearInterval(wache); nein(new Error('Laden steht seit zwei Minuten')); } }, 1000); tick = () => { still = 0; }; }); steht.catch(() => {});      // ein Schritt, der nie endet, führt zur Fehlerseite statt zu ewigem Warten
  const tell = (f, l) => { tick(); load.progress(f, l); o.lobby?.setLoading?.(f); };
  try {
    tell(.02, T('Schlachtfeld wird vorbereitet')); await nextFrame();
    const [simMod, sesMod] = await Promise.all([mock.sim || import('./sim/sim.js'), import('./net/session.js')]); if (stale()) return;
    const { races, heroes, corners } = ladung(o.players);
    if (ausLager(races).length) try { await Promise.race([steht, volkHolen(races, true, f => { if (!stale()) tell(.02 + f * .2, T('Die Völker sammeln sich')); })]); if (stale()) return; } catch (e) {
      if (stale()) return; clearInterval(wache); if (vor) { vor.aus = true; await vor.fertig; vor = null; if (stale()) return; } ohneLager(e);
      if (o.again && !ausLager([o.race]).length) return o.again(); show('setup'); return app.toast(T('Dieses Volk ist gerade nicht zu erreichen. Wähle ein anderes.'));
    }
    if (vor) { const v = vor; vor = null; if (v.ecken.join() !== corners.join()) v.aus = true; v.sag = f => { if (!stale()) tell(.05 + f * .7, T('Schlachtfeld wird vorbereitet')); }; v.sag(v.stand); await Promise.race([v.fertig, steht]); if (stale()) return; }
    if (mock.view) view ||= await mock.view.createView(canvas, { quality: settings.quality }); else await baueSicht(); if (stale()) return;
    await Promise.race([steht, view.load({ races, heroes, corners, karte: feld(o.karte), mitFlut: mitFlut(o), warmlauf: !view.vorwaermen, onProgress: (f, l) => { if (!stale()) tell(.05 + f * .7, l); } })]); if (stale()) return;
    feld(o.karte); const sim = simMod.createSim({ data: app.data, seed: o.seed, teamSize: o.teamSize, bridge: o.bridge, players: o.players, flut: o.lobby ? undefined : o.flut });
    await Promise.race([steht, view.vorwaermen?.(sim, o.me, { weiter: () => !stale(), onProgress: f => { if (!stale()) tell(.75 + f * .24, T('Zauber und Truppen werden vorbereitet')); } })]); if (stale()) return;
    const session = o.lobby ? o.lobby.createSession(sim) : new sesMod.LocalSession({ sim, localSlot: o.me });
    if (regie && !o.manual) { regie.neu(); await regie.bereite([o.players.find(p => p.slot === o.me)?.hero].filter(Boolean)); if (stale()) return; }
    tell(1, T('Bereit')); clearInterval(wache); session.setReady?.();
    while (o.lobby && sim.tickCount === 0 && !session.ended) { session.update(50); load.others(session.status.loading); await sleep(50); if (stale()) return session.leave(); }
    if (!o.lobby) session.update(51);                         // erster Schritt: Kasernen und Helden stehen
    begin(o, sim, session); await bedienungZeigen(load.el); if (!stale()) setScreen(null);
  } catch (e) {
    clearInterval(wache); if (stale()) return; console.error(e); app.state = 'fehler';
    setScreen(e.message === 'grafik' ? UI.errorScreen(app, T('Die Grafik startet nicht'), T('Dieses Spiel braucht WebGL 2. Schalte im Browser die Hardwarebeschleunigung ein oder nimm einen aktuellen Browser wie Chrome, Edge oder Firefox.')) : UI.errorScreen(app, T('Das Spiel konnte nicht starten'), T('Beim Laden ging etwas schief. Lade die Seite neu und versuche es noch einmal.')));
  }
}
// Die Bedienoberfläche ist während der Kamerafahrt versteckt. Der Browser malt sie sonst erst danach zum ersten Mal, mitten im Spiel, und hält das Bild an.
// Darum steht sie hier ein paar Bilder lang fertig unter dem Ladebild. Das Ladebild ist dabei ganz leicht durchsichtig, sonst lässt der Browser alles darunter weg.
// Esc außerhalb der Schlacht: erst das oberste Fenster zu, dann einen Schritt zurück
window.addEventListener('keydown', e => { if (e.key !== 'Escape' || e.repeat || game || e.defaultPrevented) return; const m = topModal(); if (m) { if (m.closable) m.close(); } else if (screen?.back) screen.back(); else return; e.preventDefault(); });
async function bedienungZeigen(laden) {
  const g = game; if (!g || g.o.manual) return nextFrame(); const el = g.hud.el, zu = el.classList.contains('zu'); g.vor = !g.session.online;
  const schrift = /[?&]ohnevorhang\b/.test(location.search) ? null : document.querySelector('.film .schrift');   // die Zeile des ersten Auftritts samt weichem Schatten: auch sie einmal vorab malen
  try {
    laden.style.opacity = '.99'; if (schrift) schrift.style.animation = 'none'; el.classList.remove('zu'); g.hud.update(performance.now(), []); if (!/[?&]ohneknoepfe\b/.test(location.search)) g.hud.vorzeigen?.(true);
    await Promise.race([Promise.all([g.hud.kartenbild?.(), ...[...el.querySelectorAll('img')].map(i => i.src ? i.decode().catch(() => {}) : 0)]), sleep(600)]); if (game === g) g.hud.update(performance.now(), []);   // kleine Karte einmal mit ihrem Bild zeichnen
    await Promise.race([sleep(2500), (async () => { for (let i = 0; i < 8 && game === g; i++) { await new Promise(r => requestAnimationFrame(r)); if (g.vor) view.frame(g.session.alpha, 0, []); } await sleep(60); })()]);   // echte Bilder abwarten, höchstens 2,5 s
  } catch (e) { warnOnce('Anzeige', e); } finally { g.hud.vorzeigen?.(false); if (schrift) schrift.style.animation = ''; if (zu && game === g && g.imFilm) el.classList.add('zu'); laden.style.opacity = ''; g.vor = false; g.last = performance.now(); }
}
function begin(o, sim, session) {
  sanft(true);      // ab jetzt lädt alles, was nachkommt, in kleinen Stücken
  canvas.style.visibility = ''; view.setMatch(sim, o.me); view.setSelection([]);
  const hud = UI.createHud(app, { sim, data: app.data, me: o.me, session, view }), input = createInput(app, { canvas, view, sim, session, hud, me: o.me, data: app.data }); hud.bind(input); ui.prepend(hud.el);
  const g = game = { o, sim, session, hud, input, me: o.me, team: Math.floor(o.me / 3), over: false, out: false, tut: null, last: 0, bad: 0 };
  g.off = [session.onFeedback?.(c => { if (c.x != null && ['move', 'amove', 'rally'].includes(c.t)) { view.orderMarker(c.x, c.z, c.t === 'amove' ? 'attack' : 'move'); if (c.t !== 'rally') hud.orderPing?.(c.x, c.z, c.t === 'amove'); } else if (c.t === 'attack') { const u = sim.units.get(c.target) || sim.barracks.find(b => b.id === c.target); if (u) view.orderMarker(u.x, u.z, 'attack'); } try { audio?.feedback?.(c, sim); } catch (e) { warnOnce('Ton', e); } })];
  if (o.hints && (o.manual || !view.film || session.online)) g.tut = UI.createTutorial({ sim, me: o.me, input, hud, view, session, einfuehrung: o.einfuehrung });
  const u = sim.units.get(sim.players[o.me].heroId); if (u) { input.select([u.id]); view.cam.focus(u.x, u.z, true); }
  try { audio?.setMatch?.(sim, o.me, view); } catch (e) { warnOnce('Ton', e); } music('battle'); app.state = 'game'; publish(); setTimeout(() => game === g && UI.paintPortraits(view, new Set(o.players.map(p => p.hero).filter(Boolean))), 300);
  if (u && !o.manual && view.film && !session.online) intro(g, u);   // online läuft die Partie vom ersten Moment an weiter, da darf keine Kamerafahrt davor stehen
  if (!o.manual) nachladen(g);
  canvas.focus({ preventScroll: true }); cancelAnimationFrame(raf); g.last = performance.now(); if (!o.manual) raf = requestAnimationFrame(loop); else step(16);
}
// Figuren, die erst im Lauf der Partie auftreten: Einheiten ab Kasernenstufe 2 und zweite Helden (ab Minute 5). Jede braucht 20 bis 40 MB auf der Grafikkarte, und viele kauft nie jemand.
// Darum kommen vorab nur die Dateien in den Arbeitsspeicher, und die Figur entsteht in kleinen Stücken, sobald ihr Kauf absehbar ist (vorausschau.js)
const VORLAUF = 20, RAEUMEN = !/[?&]ohneraeumen/.test(location.search);      // ?ohneraeumen: nichts freigeben, zum Vergleichen
async function nachladen(g) {
  const C = view.crowd, von = performance.now(); if (!C?.loadType) return; const helden = r => app.data.race[r]?.heroes, alle = new Set(g.o.players.map(p => p.hero)), absehbar = createVorausschau(g.sim, helden, VORLAUF);
  const holen = [...C.rest || []]; if (g.sim.T?.hero2) holen.push(...[...new Set(g.sim.players.flatMap(p => p && helden(p.race) || []))].filter(n => !alle.has(n))); let i = 0, bilder = false;
  const vor = (async () => { for (; i < holen.length && game === g; i++) { await C.vorholen?.(holen[i]); await sleep(300); } })();
  while (game === g && !g.over) {
    for (const n of absehbar()) if (!alle.has(n)) { alle.add(n); for (const x of [n, ...(DAZU[n] || [])]) try { await C.loadType(x); } catch (e) { warnOnce('Figur', e); } if (game !== g) return; }
    if (RAEUMEN && !document.hidden && !g.kauf && !regie?.laeuft) C.raeume?.(kannNochKommen(g.sim, helden, g.team, DAZU));
    if (!bilder && performance.now() - von > 40000) { bilder = true; if (g.sim.T?.hero2) for (const n of helden(g.sim.players[g.me].race)) new Image().src = bildUrl(`art/held_${n}.webp`); }   // Bilder der Heldenwahl
    await sleep(1000);
  }
  await vor;
}
// Kamerafahrten: schwarze Balken und eine Zeile Text, die Bedienoberfläche ist solange ausgeblendet
function curtain(g, title, sub, cls = '', ab) { const n = h('div.film' + cls, ab === undefined ? null : { style: { '--ab': ab + 's' } }, h('div.schrift', h('h2', title), h('p', sub))); ui.append(n); g.hud.el.classList.add(cls === '.flut' ? 'ruht' : 'zu'); return () => { n.classList.add('weg'); setTimeout(() => n.remove(), 500); }; }
function intro(g, u) {
  const p = g.sim.players[g.me], close = curtain(g, heroName(app.data, p.hero), raceInfo(app.data, p.race).name); let on = true; g.imFilm = true;
  const end = e => { if (!on) return; if (e?.key === 'Escape') { e.preventDefault(); e.stopPropagation(); } on = g.imFilm = false; close(); film(false); for (const t of ['pointerdown', 'keydown', 'wheel']) window.removeEventListener(t, end, true); if (game !== g) return; if (view.filming) view.film(null); regie?.beende(); g.hud.el.classList.remove('zu'); if (g.o.hints && !g.over) g.tut = UI.createTutorial({ sim: g.sim, me: g.me, input: g.input, hud: g.hud, view, session: g.session, einfuehrung: g.o.einfuehrung }); };
  for (const t of ['pointerdown', 'keydown', 'wheel']) window.addEventListener(t, end, true); g.off.push(end); film(true);
  if (!regie?.auftritt({ sim: g.sim, u, art: 'anfang', fertig: end, vorhang: ab => { document.querySelector('.film')?.style.setProperty('--ab', ab + 's'); } })) view.film('intro', { x: u.x, z: u.z }, end);
}
/** Die zweite Flut: die Kamera zeigt die Welle, dann das ertrunkene Land. Klick, Taste oder Mausrad bringt die Spielkamera zurück */
function flut(g) {
  if (!view.film || !view.flut || view.filming || document.hidden) return; const u = g.sim.players[g.me], b = g.sim.bById.get(u?.barracksId), close = curtain(g, T('Die zweite Flut'), T('Nichts hält sie auf'), '.flut'); let on = true;
  if (b) view.cam.focus(b.x * .88, b.z * .88 + 3); g.input.enable(false);
  const end = () => { if (!on) return; on = false; close(); for (const t of ['pointerdown', 'keydown', 'wheel']) window.removeEventListener(t, end, true); if (game !== g) return; if (view.flutfilm) view.film(null); if (!g.over) g.input.enable(true); requestAnimationFrame(() => requestAnimationFrame(() => g.hud.el.classList.remove('ruht'))); }; // Kamerasprung und Bedienoberfläche nicht in dasselbe Bild
  for (const t of ['pointerdown', 'keydown', 'wheel']) window.addEventListener(t, end, true); g.off.push(end); view.film('flut', null, end);
}
function finale(g, won) {
  closeAll();
  const w = g.sim.winner, list = [...g.sim.units.values()].filter(u => u.team === w), hero = list.find(u => u.kind === 'hero' && u.slot === g.me) || list.find(u => u.kind === 'hero') || list[0], at = hero ? { x: hero.x, z: hero.z } : { x: 0, z: 6 };
  view.film?.('end', at); view.triumph?.(w); g.off.push(curtain(g, won ? T('Sieg') : T('Niederlage'), won ? T('Alle gegnerischen Kasernen sind gefallen') : T('Die Kasernen deines Teams sind gefallen'), won ? '.sieg' : '.verloren'));
}
const figurDa = u => { const t = view.crowd?.types.get(u.type); return !!t && !t.dummy; };
function kaufszene(g, u) {
  const an = regie.auftritt({ sim: g.sim, u, art: 'kauf', vorhang: ab => curtain(g, heroName(app.data, u.type), raceInfo(app.data, u.race).name, '', ab), fertig: () => { if (game !== g) return; g.kauf = false; if (!g.menue) g.session.pause(false); g.hud.el.classList.remove('zu'); } }); if (an) { g.kauf = true; g.session.pause(true); }
}
// Szenen (szenen/regie.js): Kauf eines weiteren Helden, Fall der eigenen Kasernen, Sieg und Niederlage
function szenen(g, ev) {
  regie.ereignisse(ev, g.sim); if (g.o.manual || g.over) return;
  const w = g.wartet; if (w) { if (w.u.dead || g.sim.over || g.sim.time > w.bis) g.wartet = null; else if (figurDa(w.u) && !regie.laeuft && !view.filming && !g.menue && !g.session.paused) { g.wartet = null; kaufszene(g, w.u); } }
  for (const e of ev) if (e.type === 'upgrade' && (e.what === 'Hero' || e.what === 'Hero2') && e.slot === g.me && g.sim.time > 5) {
    const p = g.sim.players[g.me], u = g.sim.units.get(e.what === 'Hero2' ? p.h2?.heroId : p.heroId); if (!u) continue; if (g.session.online || regie.laeuft) { regie.welle(u); continue; }
    // Wer den Helden im ersten Moment kauft, hat seine Figur noch nicht: die Partie läuft weiter, und der Auftritt kommt nach, sobald sie da ist, höchstens 5 s später
    if (figurDa(u)) kaufszene(g, u); else { regie.welle(u); g.wartet = { u, bis: g.sim.time + 5 }; }
  } else if (e.type === 'teamOut' && e.team === g.team && !g.sim.over) regie.untergang({ sim: g.sim, team: g.team, vorhang: () => { g.hud.el.classList.add('zu'); const n = h('div.film'); ui.append(n); return () => { n.classList.add('weg'); setTimeout(() => n.remove(), 500); if (game === g && !g.schluss) g.hud.el.classList.remove('zu'); }; } });
}
function endszene(g, won, fertig) {
  if (!regie) return false; g.schluss = true; closeAll(); g.hud.el.classList.add('zu'); const balken = h('div.film'); ui.append(balken); g.off.push(() => balken.remove(), () => regie.neu());
  const an = regie.ende({ sim: g.sim, me: g.me, won, fertig, vorhang: ab => { balken.remove(); const zu = curtain(g, won ? T('Sieg') : T('Niederlage'), won ? T('Alle gegnerischen Kasernen sind gefallen') : T('Die Kasernen deines Teams sind gefallen'), won ? '.sieg' : '.verloren', ab); g.off.push(zu); return zu; } });
  if (an) view.triumph?.(g.sim.winner); else balken.remove(); return an;
}
function loop(t) { if (!game) return; raf = requestAnimationFrame(loop); const dt = Math.min(250, Math.max(0, t - game.last)); game.last = t; if (game.vor) return; step(dt); if (game) pace(game, dt); }
// Läuft es zu langsam, wird die Grafik eine Stufe einfacher und kommt später zurück (stufe.js). Nur wenn der Spieler sie nicht selbst gewählt hat. Filme und die Flut zählen nicht.
let stufe = null;
function pace(g, dt) {
  if (touched()) return; stufe ||= createStufe(settings.quality);
  if (document.hidden || g.session.paused || g.sim.time < 6 || view.filming || g.imFilm || g.sim.flut?.laeuft) return stufe.aussetzen();
  const alt = settings.quality, neu = stufe.bild(dt, alt); if (!neu) return; change('quality', neu, true);
  g.hud.feed('', STUFEN.indexOf(neu) < STUFEN.indexOf(alt) ? T('Grafik vereinfacht, damit es flüssig läuft') : T('Grafik wieder eine Stufe schöner'), '#e2bd6b');
}
function step(ms, draw = true) {
  const g = game; if (!g) return; const now = performance.now();
  try {
    g.session.update(ms); const ev = g.session.takeEvents(); g.input.update(Math.min(.1, ms / 1000)); if (regie) szenen(g, ev); if (draw) view.frame(g.session.alpha, regie ? regie.takt(Math.min(.1, ms / 1000)) : Math.min(.1, ms / 1000), ev);
    try { audio?.update?.(ev, g.sim, view); } catch (e) { warnOnce('Ton', e); }
    g.hud.update(now, ev); g.tut?.update(); if (ev.some(e => e.type === 'flut' && e.phase === 'stille')) flut(g); outcome(g, ev); g.bad = 0;
  } catch (e) { warnOnce('Bild', e); if (++g.bad > 60) { ticket++; endGame(); app.state = 'fehler'; setScreen(UI.errorScreen(app, T('Das Spiel ist stehen geblieben'), T('Tut mir leid, hier ging etwas schief. Starte eine neue Schlacht.'))); } }
}
// ---------- Ende
function outcome(g, ev) {
  if (!g.out && !g.sim.over && ev.some(e => e.type === 'teamOut' && e.team === g.team)) {
    g.out = true; g.tut?.dispose(); g.tut = null;
    const melde = () => { if (game !== g || g.over) return; if (regie?.laeuft) return void setTimeout(melde, 300); const m = modal(T('Dein Team ist ausgeschieden'), [h('p', { style: { textAlign: 'center' } }, T('Alle eure Kasernen sind gefallen. Die anderen kämpfen weiter.')), h('div.enden', button(T('Weiter zuschauen'), () => m.close()), button(T('Zum Ergebnis'), () => { m.close(); finish(g, true); }, 'haupt'))]); }; setTimeout(melde, 2800);   // erst nach dem Einsturz der Kaserne
  }
  if (g.session.ended && !g.over) { g.over = true; const r = g.session.ended.reason; const w = g.sim.winner === g.team, schluss = () => game === g && app.state === 'game' && finish(g); if (r !== 'over') setTimeout(schluss, 0); else { g.input.enable(false); if (!endszene(g, w, schluss)) { finale(g, w); setTimeout(schluss, 6500); } music(w ? 'win' : 'lose'); } }
}
function finish(g, early) {
  closeAll(); g.input.enable(false); const over = g.sim.over, won = over && g.sim.winner === g.team, r = g.session.ended?.reason;
  const title = won ? T('Sieg') : r === 'desync' || r === 'connection' ? T('Abbruch') : T('Niederlage'), text = won ? T('Alle gegnerischen Kasernen sind gefallen.') : (over ? T('Die Kasernen deines Teams sind gefallen.') : g.session.ended?.text || T('Die Kasernen deines Teams sind gefallen.'));
  g.hud.el.classList.add('zu'); document.querySelectorAll('.film').forEach(n => n.remove()); setScreen(UI.endScreen(app, { sim: g.sim, data: app.data, me: g.me, hist: g.hud.hist, title, text, won, again: g.o.again, watch: early && !over ? () => { setScreen(null); g.hud.el.classList.remove('zu'); g.input.enable(true); } : null })); app.state = 'end';
}
function endGame() { const g = game; if (!g) return; game = null; sanft(false); ticket++; cancelAnimationFrame(raf); g.off.forEach(f => f?.()); g.tut?.dispose(); g.input.dispose(); g.hud.dispose(); try { g.session.leave(); audio?.setMatch?.(null); } catch (e) { warnOnce('Ende', e); } publish(); }
function leave() { ticket++; if (game?.o.lobby) { app.lobby?.leave?.(); app.lobby?.close?.(); app.lobby = null; } show('title'); }
function pauseMenu() {
  const g = game; if (!g || g.over || topModal()) return; const solo = !g.session.online, res = () => { g.menue = false; if (game === g && solo && !g.kauf && !topModal()) g.session.pause(false); }; g.menue = true; if (solo) g.session.pause(true);   // Szene und Menü halten beide an: weiter geht es erst, wenn keins von beiden mehr offen ist
  let sub = false;
  const m = modal(solo ? T('Pause') : T('Menü'), [h('div.stapel', button(T('Weiterspielen'), () => m.close(), 'haupt'), button(T('Einstellungen'), () => UI.settingsBox()), button(T('Steuerung'), () => keysBox()), button(T('Vollbild'), () => toggleFullscreen(app.toast)), button(T('Aufgeben'), () => confirmBox(T('Aufgeben?'), solo ? T('Diese Schlacht zählt dann als Niederlage.') : T('Der Computer übernimmt dein Heer. Die anderen spielen weiter.'), T('Aufgeben'), () => { m.close(); g.session.pause?.(false); g.session.surrender(); }), 'rot'), button(T('Hauptmenü'), () => confirmBox(T('Schlacht verlassen?'), T('Der Spielstand geht verloren.'), T('Verlassen'), () => leave())))], { onclose: res }); void sub;
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && !game && (app.state === 'title' || screen?.wahl)) vorladen(screen?.wahl); if (document.hidden && game && !game.session.online && !game.over && app.state === 'game' && !game.o.manual) pauseMenu(); });

// ---------- enges Fenster
const eng = h('div.eng', h('div', h('h2', T('Hier ist es zu eng für eine Schlacht')), h('p', T('Das Spiel braucht ein breiteres Fenster. Öffne es im Vollbild oder drehe dein Gerät quer.')), h('button.knopf.haupt', { type: 'button', onclick: () => toggleFullscreen(app.toast) }, T('Vollbild')), h('button.knopf', { type: 'button', onclick: () => { eng.off = true; fit(); } }, T('Trotzdem weiter')))); document.body.append(eng);
function fit() { eng.classList.toggle('an', !eng.off && (innerWidth < 720 || innerHeight < 380)); view?.resize?.(); }
addEventListener('resize', fit);

// ---------- Prüfhilfen
function publish() { window.__fw = { app, view, get vorgeladen() { return !vor ? null : vor.bereit ? 'fertig' : vor.stand; }, sim: game?.sim, session: game?.session, hud: game?.hud, input: game?.input, tut: game?.tut, regie, settings, step, finish: () => game && finish(game), get audio() { return audio; }, get state() { return app.state; } }; }
window.__fwStart = async o => { await ready; await start({ hints: false, ...o }); return window.__fw; };
const ready = (async () => {
  fit(); publish(); if (NEU) try { Object.assign(UI, await (await import('./ui2/index.js')).open(app)); } catch (e) { console.error('Neue Oberfläche', e); }
  const boot = UI.loadingScreen(app, null); boot.el.querySelector('h2').textContent = ''; setScreen(boot); boot.progress(.3, '');
  try { const m = await import('./sim/data.js'); app.data = await m.loadData(VOELKER_NEU ? datei : undefined); feld(app.lastOpts().karte); app.data.races = app.data.races.filter(r => PLAYABLE.includes(r)); if (app.data.races.some(r => PLAYABLE.indexOf(r) > 3)) volkstasten(); await Promise.race([document.fonts?.ready, sleep(1500)]); } catch (e) { console.error(e); setScreen(UI.errorScreen(app, T('Das Spiel konnte nicht laden'), T('Eine Datei fehlt. Lade die Seite neu.'))); throw e; }
  if (!/[?&]ohnetonvor\b/.test(location.search)) await tonVorab().catch(e => { tonVor = null; warnOnce('Ton fehlt', e); }); if (globalThis.FW_SCHAU) return void (await import('./schau.js')).schau({ app, ui, lager }); show('title'); voelkerDazu().catch(e => console.warn('Neue Völker bleiben weg: ' + e.message));
})(); ready.catch(() => {});
void clear;
