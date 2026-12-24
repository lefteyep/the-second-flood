// Ton: Klänge im Raum, Schleifen nach Lage, Stimmen der Helden und Völker (stimmen.js), Musik je Volk aus Abschnitten in drei taktgleichen Schichten (musik.js).
// Öffentlich: createAudio() -> { load, unlock, setMatch, setListener, handle, update, ui, feedback, music, setVolume, muted, stats }
// Zwei Aufrufarten für update: update(sim, dt) nach handle(...)/setListener(...) oder kurz update(events, sim, view).
import { BLITZE } from '../sim/flut.js';
import { SOUND, WEAPON, eintrag, volkId, ROLLE, GESCHOSS, FOLGE, UI, pickAbility, voiceOf, isFemale, deathSound, hitSound, SHOOT, IMPACT, cavalryKind } from './sounds.js';
import { createVolksmusik } from './musik.js';
import { createStimmen } from './stimmen.js';

const BASE = new URL('../../assets/audio/', import.meta.url), MAXV = 44;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, db = v => 10 ** (v / 20), rnd = (a, b) => a + (b - a) * Math.random();

export function createAudio({ settings } = {}) {
  let ctx = null, man = null, manP = null, muted = false, dead = false;
  const vol = { master: settings?.master ?? .8, music: settings?.music ?? .5, sfx: settings?.sfx ?? .8 };
  const buf = new Map(), pend = new Map(), last = new Map(), lastVar = new Map(), active = new Map();   // Puffer, laufende Ladevorgänge, Abspielzeiten
  const voices = new Set(), loops = new Map(); let bus = {}, L = { x: 0, z: 0, h: 30 }, sim = null, me = -1, scanAt = 0, prevT = 0, wantMusic = null, heat = 0, centerTeam = -1, queue = [], working = 0;
  const st = { played: 0, dropped: 0, get voices() { return voices.size; }, get loaded() { return buf.size; }, get heat() { return heat; } };

  // ---------- Aufbau
  function graph() {
    if (ctx || dead) return ctx;
    const AC = globalThis.AudioContext || globalThis.webkitAudioContext; if (!AC) { dead = true; return null; }
    try { ctx = new AC({ sampleRate: 44100, latencyHint: 'interactive' }); } catch { try { ctx = new AC(); } catch { dead = true; return null; } }
    const G = (v, to) => { const g = ctx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
    const lim = ctx.createDynamicsCompressor(); Object.entries({ threshold: -5, knee: 4, ratio: 18, attack: .002, release: .14 }).forEach(([k, v]) => { lim[k].value = v; });
    const out = G(.92, ctx.destination); lim.connect(out); const master = G(0, lim);
    const glue = ctx.createDynamicsCompressor(); Object.entries({ threshold: -17, knee: 10, ratio: 2.6, attack: .006, release: .2 }).forEach(([k, v]) => { glue[k].value = v; });
    const sfx = G(1, master); glue.connect(sfx); const music = G(1, master), duck = G(1, music);
    bus = { master, sfx, fx: G(1, glue), amb: G(1, glue), big: G(1, sfx), ui: G(1, sfx), music, duck, lim }; applyVol(0); return ctx;
  }
  function applyVol(t = .05) {
    if (!ctx) return; const n = ctx.currentTime, s = (p, v) => t ? p.setTargetAtTime(v, n, t) : p.setValueAtTime(v, n), sq = v => clamp(+v || 0, 0, 1) ** 1.7;
    s(bus.master.gain, muted ? 0 : sq(vol.master)); s(bus.sfx.gain, sq(vol.sfx) * 1.15); s(bus.music.gain, clamp(+vol.music || 0, 0, 1) ** 1.2 * 1.9);
  }
  /** Tongerät schon vor dem ersten Klick anlegen; es bleibt still, bis unlock() es einschaltet */
  function vorbereiten() { graph(); }
  function unlock() { graph(); if (ctx?.state === 'suspended') ctx.resume().catch(() => {}); if (ctx && !manP) load(); return ctx?.state === 'running'; }

  // ---------- Laden: erst Oberfläche und Kampf, dann der Rest im Hintergrund, Helden je nach Schlacht zuerst
  // Veröffentlichte Fassung: alle Geräusche liegen hintereinander in einer Datei (man.pack: Name -> [Start, Länge])
  const packs = new Map();   // Stimmen liegen in eigenen Paketen je Volk und Held, geladen wird nur, wer mitspielt
  const get = f => fetch(new URL(f, BASE)).then(r => { if (!r.ok) throw new Error(f); return r.arrayBuffer(); });
  const pack = n => { let p = packs.get(n); if (!p) packs.set(n, p = get(n).catch(e => { packs.delete(n); throw e; })); return p; };
  const bytes = f => { const q = man?.pack?.[f]; return q ? pack(q[2] || 'sfx.bin').then(b => b.slice(q[0], q[0] + q[1])) : man?.pack && /^(sfx|voice)\//.test(f) ? Promise.reject(new Error(f)) : get(f); };   // im gepackten Bau fehlen Töne abgeschalteter Völker: nicht erst danach fragen
  const manifest = () => manP ??= fetch(new URL('manifest.json', BASE)).then(r => { if (!r.ok) throw new Error('Ton-Verzeichnis fehlt'); return r.json(); }).then(m => man = m).catch(e => { manP = null; throw e; });
  function file(f, loop) {
    if (buf.has(f)) return Promise.resolve(buf.get(f)); if (pend.has(f)) return pend.get(f);
    const p = bytes(f).then(a => new Promise((ok, no) => { const q = ctx.decodeAudioData(a, ok, no); q?.catch?.(() => {}); }))
      .then(b => { if (loop) seam(b, loop); buf.set(f, b); return b; }).finally(() => pend.delete(f)); pend.set(f, p); return p;
  }
  function seam(b, [a, e]) { // MP3 rundet am Rand: letzte 15 ms der Schleife weich in die 15 ms vor dem Anfang überblenden
    const n = Math.round(.015 * b.sampleRate), A = Math.round(a * b.sampleRate), E = Math.round(e * b.sampleRate); if (A < n || E > b.length) return;
    for (let c = 0; c < b.numberOfChannels; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) { const w = i / n; d[E - n + i] = d[E - n + i] * (1 - w) + d[A - n + i] * w; } }
  }
  function want(names, front) { if (!man) return; const fs = names.flatMap(n => (man.sfx[n]?.f || []).map(f => [f, man.sfx[n].loop])).filter(([f]) => !buf.has(f) && !pend.has(f)); const set = new Set(fs.map(f => f[0])); queue = queue.filter(q => !set.has(q[0])); front ? queue.unshift(...fs) : queue.push(...fs); pump(); }
  function pump() { while (working < 5 && queue.length) { const [f, l] = queue.shift(); if (buf.has(f)) continue; working++; file(f, l).catch(() => {}).finally(() => { working--; pump(); }); } }
  async function load(onProgress) {
    if (!graph()) return; try { await manifest(); } catch (e) { console.warn(e.message); return; }
    const all = Object.keys(man.sfx), first = all.filter(n => /^(ui_|denied|count)/.test(n)), voice = n => man.sfx[n].f[0].startsWith('voice/'), core = all.filter(n => !first.includes(n) && !voice(n) && !/^(HE_|gen_)/.test(n)), rest = all.filter(n => !voice(n) && /^(HE_|gen_)/.test(n));
    want(first); want(core); want(rest); if (wantMusic) music(wantMusic); if (sim) prefer();
    if (onProgress) { const n = [...first, ...core].flatMap(k => man.sfx[k].f); let d = 0; await Promise.all(n.map(async f => { while (!buf.has(f) && !dead && (queue.some(q => q[0] === f) || pend.has(f))) await new Promise(r => setTimeout(r, 60)); onProgress(++d / n.length); })); }
  }
  function prefer() { // Helden dieser Schlacht zuerst, der eigene ganz vorn; dazu die Rufe der beteiligten Völker
    const own = sim?.players?.[me], P = (sim?.players || []).filter(p => p && p !== own), rolle = q => ROLLE[q] || q, h = [...new Set(P.map(p => p.hero).filter(Boolean).map(rolle))], v = [...new Set([own, ...P].filter(Boolean).map(p => volkId(p.race)))], all = Object.keys(man.sfx).filter(n => de ? !man.sfx[n + '_de'] : !/_de$/.test(n));
    want(all.filter(n => h.some(x => n.startsWith(x + '_'))), true); want(all.filter(n => v.some(x => n.endsWith('_' + x) || n.endsWith(`_${x}_de`))), true); if (own?.hero) want(all.filter(n => n.startsWith(rolle(own.hero) + '_')), true);
    if (sim.glocke?.R?.an) want(['glocke_schlag', 'glocke_blick', 'auferstehung', 'auftakt_glocke'], true); if (sim.nacht?.R?.an) want(['auftakt_nacht'], true); if (sim.kiefer?.R?.an) want(['kiefer_heulen', 'kiefer_zu', 'kiefer_auf', 'kiefer_jagd', 'loop_dune', 'auftakt_kiefer'], true); if (sim.schwinge?.R?.an) want(['schwinge_ruf', 'schwinge_auf', 'schwinge_rasseln', 'schwinge_schlag', 'schwinge_wurf', 'loop_hoehe', 'auftakt_falke'], true); if (sim.ochse?.R?.an) want(['ochse_warn', 'ochse_kippt', 'ochse_steht', 'loop_ochse', 'auftakt_ochse'], true);
  }

  // ---------- eine Stimme abspielen
  /** o: { x, z, vol(dB), prio, rate, bus, at } ohne x: mittig */
  function play(name, o = {}) {
    if (!ctx || !man || ctx.state !== 'running' || muted) return null; const d = eintrag(name), m = man.sfx[name]; if (!m) return null;
    const now = ctx.currentTime, gap = d.gap ?? .03; if (now + (o.at || 0) - (last.get(name) ?? -9) < gap) { st.dropped++; return null; }
    let g = db((d.vol || 0) + (o.vol || 0)), p = 0, cut = 0, score = (o.prio ?? d.prio ?? 1);
    if (o.x != null) {
      const dx = o.x - L.x, dz = o.z - L.z, h = clamp(L.h, 12, 60), r = Math.hypot(dx, dz), ref = h * .75 * (d.far || 1), k = r / ref; g *= clamp(34 / (h + 6), .55, 1.15) / (1 + k * k * .9);
      if (g < .012) { st.dropped++; return null; } p = clamp(dx / (h * .85 + Math.abs(dx) * .35), -1, 1) * .85; const f = 19000 * Math.exp(-r / (h * 2.2 * (d.far || 1))) * clamp(30 / h, .6, 1); if (f < 15000) cut = Math.max(700, f); score += clamp(g, 0, 1);
    } else score += 1;
    const n = active.get(name) || 0; if (n >= (d.max ?? 4) || voices.size >= MAXV) { // schwächste Stimme weicht
      let w = null; for (const v of voices) if ((n < (d.max ?? 4) || v.name === name) && (!w || v.score < w.score)) w = v; if (!w || w.score >= score) { st.dropped++; return null; } stopVoice(w, .03);
    }
    let i = Math.floor(Math.random() * m.f.length); if (o.variant != null) i = o.variant % m.f.length; else if (m.f.length > 1 && i === lastVar.get(name)) i = (i + 1) % m.f.length; let b = buf.get(m.f[i]) || m.f.map(f => buf.get(f)).find(Boolean); lastVar.set(name, i);
    if (!b) { want([name], true); if (d.wait && !o.late) { const t0 = now; file(m.f[i]).then(() => { if (ctx.currentTime - t0 < .7) play(name, { ...o, late: true }); }).catch(() => {}); } return null; }
    const s = ctx.createBufferSource(), a = ctx.createGain(); s.buffer = b; s.playbackRate.value = (o.rate || 1) * 2 ** (rnd(-1, 1) * (d.pitch ?? .7) / 12); a.gain.value = g * db(rnd(-1, 1) * (d.jit ?? 1.2));
    let node = s; if (cut) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = cut; f.Q.value = .4; node.connect(f); node = f; } node.connect(a); node = a; if (o.x != null && ctx.createStereoPanner) { const q = ctx.createStereoPanner(); q.pan.value = p; node.connect(q); node = q; }
    node.connect(bus[o.bus || d.bus || 'fx']); const v = { name, score, s, a, node }; voices.add(v); active.set(name, n + 1); last.set(name, now + (o.at || 0)); st.played++;
    s.onended = () => { if (voices.delete(v)) active.set(name, Math.max(0, (active.get(name) || 1) - 1)); try { node.disconnect(); } catch { /* schon weg */ } }; s.start(now + (o.at || 0)); if (d.duck) duck(d.duck, b.duration); return v;
  }
  function stopVoice(v, t) { const n = ctx.currentTime; v.a.gain.cancelScheduledValues(n); v.a.gain.setTargetAtTime(0, n, t / 3); try { v.s.stop(n + t * 2); } catch { /* läuft nicht mehr */ } if (voices.delete(v)) active.set(v.name, Math.max(0, (active.get(v.name) || 1) - 1)); }
  let duckTo = 0; function duck(dbv, dur) { const n = ctx.currentTime; if (duckTo > n + dur && dbv > -5) return; duckTo = n + dur; const g = bus.duck.gain; g.cancelScheduledValues(n); g.setTargetAtTime(db(dbv), n, .05); g.setTargetAtTime(1, n + clamp(dur * .7, .4, 3), .6); }

  // ---------- Dauerklänge
  function loop(name, level, p = 0) {
    if (!man || !ctx) return; let l = loops.get(name); const m = man.sfx[name]; if (!m) return;
    if (!l) { if (level < .01) return; const b = buf.get(m.f[0]); if (!b) { want([name], true); return; } const s = ctx.createBufferSource(), g = ctx.createGain(), q = ctx.createStereoPanner?.() || ctx.createGain(); s.buffer = b; s.loop = true; [s.loopStart, s.loopEnd] = m.loop; g.gain.value = 0; s.connect(g).connect(q).connect(bus.amb); s.start(0, rnd(m.loop[0], m.loop[1] - .1)); loops.set(name, l = { s, g, q, off: 0 }); }
    const n = ctx.currentTime; l.g.gain.setTargetAtTime(level * db(eintrag(name).vol || 0), n, level > .01 ? .35 : .5); l.q.pan?.setTargetAtTime(clamp(p, -1, 1) * .7, n, .3);
    if (level > .01) l.off = 0; else if (!l.off) l.off = n; else if (n - l.off > 4) { try { l.s.stop(); } catch { /* aus */ } l.g.disconnect(); loops.delete(name); }
  }
  const quiet = () => { for (const k of [...loops.keys()]) loop(k, 0); };

  // ---------- Musik
  const volk = createVolksmusik({ ctx: () => ctx, man: () => man, bus: () => bus, file, buf });
  let song = null, songId = 0;
  const SONG = { menu: ['menu'], final: ['final'], win: ['human_sieg'], lose: ['defeat'] }, ALIAS = { victory: 'win', defeat: 'lose', sieg: 'win', niederlage: 'lose' };
  async function music(name) {
    name = ALIAS[name] || name; wantMusic = name; if (!ctx || !man) return; if (song?.name === name) return; const id = ++songId, race = volkId(sim?.players?.[me]?.race);
    const files = name === 'win' && man.music[race + '_sieg'] ? [race + '_sieg'] : SONG[name];
    const end = (t) => { if (!song) return; const o = song, n = ctx.currentTime; song = null; o.out.gain.cancelScheduledValues(n); o.out.gain.setTargetAtTime(0, n, t / 3); for (const s of o.src) try { s.stop(n + t * 1.7); } catch { /* aus */ } setTimeout(() => { o.out.disconnect(); if (['menu', 'win', 'lose', 'final'].includes(o.name) && song?.name !== o.name) for (const f of o.files) buf.delete(man.music[f].f); }, t * 1800); };
    if (name === 'battle') { end(2.2); if (sim) volk.start(race, { at: () => filmEnd }); return; }   // ohne Schlacht: setMatch holt es nach
    volk.stop(name === 'win' || name === 'lose' ? .5 : name === 'final' ? 1.6 : 2.2);
    if (!files) return end(1.5); if (name === 'win' || name === 'lose') end(.7);
    let bs; try { bs = await Promise.all(files.map(f => file(man.music[f].f, man.music[f].loop))); } catch (e) { console.warn('Musik fehlt', e?.message || e); return; } if (id !== songId) return;
    end(name === 'final' ? 1.2 : 2.2); const n = ctx.currentTime + .08, out = ctx.createGain(); out.connect(bus.duck); out.gain.setValueAtTime(0, n); out.gain.linearRampToValueAtTime(1, n + (name === 'win' || name === 'lose' ? .02 : name === 'final' ? .5 : 1.2)); const src = [], g = [];
    bs.forEach((b, i) => { const s = ctx.createBufferSource(), a = ctx.createGain(), l = man.music[files[i]].loop; s.buffer = b;  if (l) { s.loop = true; [s.loopStart, s.loopEnd] = l; } s.connect(a).connect(out); s.start(n, l ? l[0] : 0); src.push(s); g.push(a); });
    song = { name, src, g, out, files, t0: n }; if (name === 'win' || name === 'lose') src[0].onended = () => { if (song?.src === src) { song = null; if (wantMusic === name) wantMusic = null; } };
  }
  // ---------- Anflug: eigener Einsatz des Volkes, Schlag auf den Helden bei 4,3 s; Überspringen blendet ihn aus
  let sting = null, filmEnd = 0;
  function intro(on) {
    if (!ctx || !man || !sim) return; const n = ctx.currentTime, race = volkId(sim.players?.[me]?.race), hero = sim.players?.[me]?.hero, m = man.music[race + '_intro'];
    if (!on) { if (!filmEnd) return; const early = n < filmEnd - 2; filmEnd = 0; if (early) for (const v of [...voices]) if (/^auftakt_/.test(v.name)) stopVoice(v, .4); if (sting?.g && early) { sting.g.gain.setTargetAtTime(0, n, .15); try { sting.s.stop(n + 1); } catch { /* aus */ } } if (early) { volk.now(); if (!sting?.said) talk.line(hero, 'start', { prio: 9 }); } clearTimeout(sting?.t); sting = null; return; }
    if (!m) return; const karte = sim.nacht?.R?.an ? 'auftakt_nacht' : sim.glocke?.R?.an ? 'auftakt_glocke' : sim.kiefer?.R?.an ? 'auftakt_kiefer' : sim.schwinge?.R?.an ? 'auftakt_falke' : sim.ochse?.R?.an ? 'auftakt_ochse' : '', vor = karte === 'auftakt_ochse' ? 3.4 : karte ? 2.4 : 0; if (karte) play(karte); filmEnd = n + 8.2 + vor;   // auf diesen Karten beginnt der Flug 2,4 s früher (Ochse 3,4 s), bei Hirsch, König, Wolfsschädel, Falke oder Ochse
    const me_ = sting = { t: 0 }; file(m.f).then(b => { if (sting !== me_) return; const late = ctx.currentTime - n - vor; if (late > 2.5) return; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.connect(g).connect(bus.duck); s.start(late < 0 ? n + vor : 0, Math.max(0, late)); Object.assign(me_, { s, g }); s.onended = () => buf.delete(m.f); }).catch(() => {});
    me_.t = setTimeout(() => { if (sting === me_) { me_.said = true; talk.line(hero, 'start', { prio: 9 }); } }, 4700 + vor * 1000);
  }

  // ---------- Ereignisse
  const D = () => sim?.data, def = t => D()?.units?.[t] || D()?.heroes?.[t], teamOf = s => Math.floor(s / 3), mine = u => u && u.slot === me;
  const talk = createStimmen({ play, de: () => de, man: () => man, now: () => ctx.currentTime, dur: n => buf.get(man.sfx[n]?.f[0])?.duration || 1.8, heard: (x, z) => Math.hypot(x - L.x, z - L.z) < L.h * 1.3 });
  /** Sprache der Rufe: 'de' nimmt die deutschen Fassungen (…_de), wo es sie gibt. Sonst Englisch */
  let de = settings?.voice === 'de'; function setVoice(l) { de = l === 'de'; if (sim && man) prefer(); }
  const flug = new Map(); const folge = new Map(); let nacht = 0, strom = false, schlagNr = 0, entfaltet = false, ackAt = 0, alarmAt = 0, hitTok = 6, dieTok = 4;
  function alarm(x, z) { if (!ctx || ctx.currentTime < alarmAt) return; alarmAt = ctx.currentTime + 9; play('alarm'); }
  let vorFlut = null, schlug = false, donner = 0;
  function handle(events, s = sim, slot = me) {
    if (!events?.length || !ctx || !man) return; if (s !== sim || slot !== me) setMatch(s, slot); const my = teamOf(me), hits = [], hero = sim.players?.[me]?.heroId, eigen = id => sim.players?.[me]?.heroIds?.includes(id) ?? id === hero, U = id => sim.units.get(id);
    for (const e of events) switch (e.type) {
      case 'swing': { const u = U(e.id); if (!u) break; const big = u.radius >= .85; if (u.kind === 'hero' || big || Math.random() < .22) play(WEAPON[def(u.type)?.Weapon]?.[1] || (big && man.sfx.swing_h ? 'swing_h' : 'swing'), { x: u.x, z: u.z, vol: mine(u) && u.kind === 'hero' ? 2 : big ? 0 : -4, prio: mine(u) ? 2 : .5 }); if (u.kind !== 'hero' ? Math.random() < .05 : !talk.fight(u, mine(u)) && Math.random() < .12 && !talk.has(u.type)) say(u, 'attack', -4); break; }
      case 'hit': { if (e.spell || e.dtype === 'Pierce') break; const t = U(e.target), a = U(e.id); if (a && a.melee === false) break; hits.push({ e, a, t, d: (e.x - L.x) ** 2 + (e.z - L.z) ** 2 - (a?.id === hero ? 1e4 : 0) }); break; }
      case 'shoot': { const q = sim.projectiles.get(e.proj), u = U(e.id), k = q?.kind || 'bolt', x = u?.x ?? q?.x, z = u?.z ?? q?.z; const g = GESCHOSS[u?.type]; if (g) { if (flug.size > 99) flug.clear(); flug.set(e.proj, g[1]); } if (x != null) play(g?.[0] || SHOOT[k] || (/^(fire|magic)/.test(k) ? 'magicshot' : 'bow'), { x, z, prio: u?.id === hero ? 3 : undefined }); break; }
      case 'impact': { const w = e.wucht, n = flug.get(e.proj) || IMPACT[e.kind] || 'magichit'; flug.delete(e.proj); play(n, { x: e.x, z: e.z, vol: w ? (w.kraft - .4) * 5 : 0 }); if (w && /^(bolthit|axehit|harpune_treffer|zahn_treffer)$/.test(n) && (w.stoff === 'schild' || w.stoff === 'stahl')) play(w.stoff === 'schild' ? 'shield' : 'steel', { x: e.x, z: e.z, vol: -6, rate: 1.12, prio: .5 }); break; }
      case 'death': { if (e.flut) break; const own = e.slot === me; if (e.kind === 'hero' && !e.clone) { talk.killed(e, U(e.killer), own, hero); play('hero_death', own ? { vol: 2, prio: 9 } : { x: e.x, z: e.z, vol: -4 }); break; } if (e.kind === 'summon' || e.clone) { play('magichit', { x: e.x, z: e.z, rate: .8 }); break; } if (dieTok < 1) break; dieTok--; const [n, r] = deathSound(e, def(e.utype), man.sfx); play(n, { x: e.x, z: e.z, rate: r }); break; }
      case 'gold': if (e.slot === me) play('gold', { vol: e.reason === 'kill' ? 0 : 4 }); break;
      case 'cast': talk.cast(e, eigen(e.id)); // auch der Zauberklang
      case 'effect': if (e.hero === 'HE_MothSeer' && e.key === 'W' && e.type === 'effect' && e.targets?.length && man.sfx.maelis_band_a) { e.targets.slice(0, 5).forEach((q, i) => { const u = U(q); if (u) play('maelis_band_' + 'abcde'[i], { x: u.x, z: u.z, at: i * .11, vol: eigen(e.id) ? 3 : -1, prio: eigen(e.id) ? 7 : 4 }); }); break; } ability(e, e.type === 'cast' ? 'cast' : 'hit', eigen(e.id)); break;
      case 'heal': { const t = U(e.target); if (events.some(q => q.type === 'effect' && q.hero === 'HE_MothSeer' && q.key === 'W' && q.targets?.includes(e.target))) break; if (t && e.amount > 25) play('heal', { x: t.x, z: t.z }); break; }
      case 'levelup': { const u = U(e.id); if (eigen(e.id)) play('levelup'); else if (u) play('levelup', { x: u.x, z: u.z, vol: -9, prio: 1 }); break; }
      case 'respawn': { const u = U(e.id); if (e.id === hero || mine(u)) { play('respawn'); if (u) talk.line(u.type, 'start', { at: .7 }); } else if (u) play('respawn', { x: u.x, z: u.z, vol: -8, prio: 1 }); break; }
      case 'upgrade': if (e.slot === me) { const t = /^Tier/.test(e.what); play(t ? 'tier_up' : 'purchase'); if (t) play('ruf_' + volkId(sim.players?.[me]?.race), { at: 1.1 }); } break;
      case 'hammer': { const n = { warn: 'hammer_warn', schlag: 'hammer_schlag', glut: 'hammer_glut', sterneisen: 'hammer_sterneisen', kalt: 'hammer_kalt' }[e.state]; if (n) play(n, /warn|sterneisen/.test(n) ? {} : { x: 0, z: 0 }); if (e.state === 'schlag') play('magma_bruch', { x: 0, z: 0, at: .7 }); break; }   // Karte Amboss
      case 'nacht': if (e.state === 'warn') { nacht = 1; play('nacht_warn'); } else if (e.state === 'nacht') { nacht = 2; play('nacht_beginn'); } else { for (const v of [...voices]) if (/^nacht_/.test(v.name)) stopVoice(v, .5); if (nacht === 2 && !sim.flut?.laeuft) play('nacht_ende'); nacht = 0; } break;   // Karte Hirsch; kommt die große Flut dazwischen, bricht alles ab und bleibt still
      case 'strom': { const H = sim.hafen, q = { x: -70 * (H?.dx || 0), z: -70 * (H?.dz || 0) }; if (e.state === 'warn') play('strom_warn', q); else if (e.state === 'bruch') { play('strom_bruch', q); strom = true; } else if (strom) { strom = false; play('strom_zu', { x: 0, z: 0 }); } break; }   // Karte Hafen; 'zu' ohne 'bruch' heißt: die große Flut hat die Warnung abgebrochen
      case 'bridge': if (e.state === 'warn') play('bridge_warn', { vol: Math.hypot(L.x, L.z) > 55 ? -5 : 0 }); else if (e.state === 'idle') play('bridge_stop', { x: 0, z: 0 }); break;
      case 'center': if (e.team === my) play('center'); else if (centerTeam === my) play('center_lost'); centerTeam = e.team; break;
      case 'barracksHit': { const b = sim.barracks.find(b => b.id === e.id); play('building_hit', { x: b?.x ?? e.x, z: b?.z ?? e.z }); break; }
      case 'barracksDown': play('building_collapse', { x: e.x, z: e.z, vol: e.slot === me ? 5 : 0, prio: 8 }); break;
      case 'teamOut': play('team_out', { vol: e.team === my ? 2 : -3 }); break;
      case 'siege': if (e.slot === me) play('siege'); else { const u = U(e.id); if (u) play('siege', { x: u.x, z: u.z, vol: -5 }); } break;
      // Die zweite Flut: Musik verstummt mit den Waffen, dann nur noch Wasser; das Rauschen der Wand folgt der Front (scan)
      case 'flut': if (e.phase === 'zeichen') play('flut_zeichen'); else if (e.phase === 'horn') play('flut_horn'); else if (e.phase === 'horizont') play('flut_eis', { at: 2 }); else if (e.phase === 'stille') { vorFlut = wantMusic; music('keine'); } else if (e.phase === 'sinkt') play('flut_ablauf'); else if (e.phase === 'vorbei' && vorFlut) { music(vorFlut); vorFlut = null; } break;
      // Volksbefehle von Bronzehorn, Tideshell und Dunefang
      case 'campPitch': play('lager_auf', { x: e.x, z: e.z }); break;
      case 'campPack': { const u = U(e.id); if (u) play('lager_ab', { x: u.x, z: u.z }); break; }
      case 'stampede': play('ochsensturm', { x: e.x, z: e.z, vol: e.slot === me ? 2 : 0 }); break;
      case 'shieldwall': play('schildwall', { x: e.x, z: e.z, vol: e.slot === me ? 2 : 0 }); break;
      case 'tide': { const n = e.flood ? 'gezeit_flut' : 'gezeit_ebbe'; if (e.team === my) play(n); else for (const u of sim.units.values()) if (u.team === e.team && u.kind === 'hero' && !u.dead) { play(n, { x: u.x, z: u.z, vol: -3, prio: 2 }); break; } break; }
      case 'prey': { const u = U(e.target); if (u) play('beute', { x: u.x, z: u.z, vol: e.team === my || mine(u) ? 2 : 0 }); break; }
      case 'kiefer': if (e.state === 'heulen') play('kiefer_heulen'); else if (e.state === 'zu') { stop('kiefer_heulen', .25); play('kiefer_zu'); } else if (e.state === 'auf') { stop('kiefer_heulen', .6); if (!sim.flut?.laeuft) play('kiefer_auf'); if (e.team >= 0) play('kiefer_jagd', { at: 1.1, vol: e.team === my ? 4 : 0 }); } break;   // Karte Kiefer; das Heulen dauert genau bis zum Biss
      case 'schwinge': if (e.state === 'ruf') { entfaltet = false; play('schwinge_ruf'); } else if (e.state === 'auf') { if (!entfaltet) play('schwinge_auf'); entfaltet = false; } else if (e.state === 'rasseln') play('schwinge_rasseln'); else if (e.state === 'schlag') { stop('schwinge_rasseln', .2); play('schwinge_schlag'); } break;   // Karte Falke; das Ausbreiten beginnt vor 'auf', siehe scan()
      case 'schwingeWurf': { const u = U(e.id); if (u) { const o = { x: u.x, z: u.z, vol: u.id === hero ? 4 : 0, prio: u.id === hero ? 8 : undefined }; play('schwinge_wurf', o); say(u, 'hurt', u.id === hero ? 3 : -1); } break; }
      case 'ochse': if (e.state === 'warn') play('ochse_warn'); else if (e.state === 'kippt') { stop('ochse_warn', .25); play('ochse_kippt'); } else if (e.state === 'steht') { stop('ochse_warn', .6); stop('ochse_kippt', .5); if (!sim.flut?.laeuft) play('ochse_steht'); } break;   // Karte Ochse; Warnung und Kippen dauern je 10 s wie im Bild
      case 'rise': { const u = U(e.id); if (u) play('auferstehung', { x: u.x, z: u.z, vol: -7, prio: 1 }); break; }
      case 'glocke': if (e.state === 'blick') { if (schlagNr < 12) play('glocke_schlag'); play('glocke_blick', { at: .3 }); (e.ids || []).slice(0, 4).forEach((id, i) => { const u = U(id); if (u) play('auferstehung', { x: u.x, z: u.z, at: 1.3 + i * .32 }); }); }
        else if (e.state === 'zu') { if (schlagNr < 12) play('glocke_schlag'); play('glocke_zu', { at: 1.5 }); } else if (e.state === 'ende' && !sim.flut?.laeuft) play('glocke_ende'); if (e.state !== 'ende') schlagNr = 0; break;   // Karte Glocke; die zwölf Schläge zählt scan() mit
      case 'finalPhase': play('final_phase'); music('final'); break;
      case 'firstBlood': play('first_blood'); break;
      case 'streak': play('streak', { variant: e.count >= 7 ? 2 : e.count >= 5 ? 1 : 0, vol: e.slot === me ? 1 : teamOf(e.slot) === my ? -2 : -5 }); break;
      case 'denied': if (e.slot === me) play('denied'); break;
      case 'over': heat = 0; quiet(); if (wantMusic !== 'win' && wantMusic !== 'lose') music(e.winner === my ? 'win' : 'lose'); break;
    }
    hits.sort((a, b) => a.d - b.d); for (const h of hits) { if (hitTok < 1) break; hitTok--; const [n, r, v] = hitSound(h.e, def(h.a?.type), def(h.t?.type)); play(n, { x: h.e.x, z: h.e.z, rate: r, vol: (v || 0) + (h.a?.id === hero ? 3 : 0) + (h.e.crit ? 2 : 0) + (h.e.wucht ? (h.e.wucht.kraft - .45) * 5 : 0), prio: h.a?.id === hero ? 3 : undefined }); if (h.e.crit) play('flesh', { x: h.e.x, z: h.e.z }); if (h.t && h.t.kind !== 'hero' && h.t.race && (h.e.wucht ? h.e.wucht.kraft > .5 : h.e.crit) && Math.random() < .3) say(h.t, 'hurt', -3); }
  }
  const stop = (name, t) => { for (const v of [...voices]) if (v.name === name) stopVoice(v, t); };
  function ability(e, part, own) {
    const F = FOLGE[`${e.hero}_${e.key}`]; if (F) { const i = folge.get(e.id) || 0; if (part === 'cast') folge.set(e.id, 0); else { folge.set(e.id, i + 1); if (F[i] === null) return; part = F[i] || 'hit'; } }
    const r = pickAbility(e.hero, e.key, part, D()?.abilities?.[e.hero]?.[e.key], man.sfx); if (!r) return; if (part === 'ende') part = 'hit'; const target = part === 'hit' && !['self', 'dir'].includes(r.at) && e.tx != null, p = part === 'hit' && e.points?.[0], x = p ? p[0] : target ? e.tx : e.x, z = p ? p[1] : target ? e.tz : e.z;
    play(r.name, { x, z, rate: r.rate, vol: own ? 3 : e.key === 'R' ? 0 : -2, prio: own ? 7 : e.key === 'R' ? 5 : 3 });
  }
  function say(u, kind, v = 0, center) { const w = voiceOf(u.race || def(u.type)?.Race, man.sfx, kind); if (!w) return; const f = isFemale(u.type) && man.sfx[`ack_${w.id}f`] && u.kind === 'hero'; const k = f ? `ack_${w.id}f` : `${kind}_${w.id}`; play(de && man.sfx[k + '_de'] ? k + '_de' : k, { ...(center ? {} : { x: u.x, z: u.z }), vol: v, rate: w.rate * (u.radius >= .85 ? .8 : 1) }); }
  function feedback(c, s = sim) { // Antwort auf eigene Befehle
    if (!ctx || !man || !s) return; if (c.t === 'rally') return void play('ui_click'); if (!['move', 'amove', 'attack', 'hold', 'stop'].includes(c.t)) return; const n = ctx.currentTime; if (n < ackAt) return; const P = s.players[me], ids = Array.isArray(c.ids) ? c.ids : null; let u = ids ? s.units.get(ids[0]) : s.units.get(P?.heroId); const hid = ids && P?.heroIds?.find(i => ids.includes(i)); if (hid) u = s.units.get(hid) || u; if (!u && P) u = { race: P.race, type: '', kind: 'soldier', radius: .5 }; if (!u) return;
    const kind = c.t === 'attack' || c.t === 'amove' ? 'attack' : 'move', d = u.kind === 'hero' && talk.line(u.type, kind, { prio: 8 }); if (d) { ackAt = n + d + rnd(1.5, 4.5); return; } if (talk.busy) return;
    ackAt = n + (Math.random() < .3 ? 2.2 : 1.1); say(u, c.t === 'attack' || c.t === 'amove' ? 'attack' : 'ack', 0, true);
  }

  // ---------- je Bild
  function setListener(x, z, h) { L.x = x || 0; L.z = z || 0; L.h = h || 30; }
  function setMatch(s, slot = -1, view) { if (s !== sim) { filmEnd = 0; talk.reset(); } sim = s || null; me = slot ?? -1; heat = 0; centerTeam = sim?.center?.team ?? -1; if (view?.cam) setListener(view.cam.x, view.cam.z, view.cam.height); if (!sim) quiet(); else if (man) { prefer(); if (wantMusic === 'battle') music('battle'); } }
  function update(a, b, view) {
    if (!ctx) return; let dt = b; if (Array.isArray(a) || (a == null && typeof b === 'object')) { if (view?.cam) setListener(view.cam.x, view.cam.z, view.cam.height); if (b) handle(a || [], b, me); dt = 0; } else if (a && a !== sim) setMatch(a, me);
    volk.tick(); const n = ctx.currentTime; dt = clamp(n - prevT, 0, .25) || dt || 0; prevT = n; hitTok = Math.min(6, hitTok + dt * 34); dieTok = Math.min(3, dieTok + dt * 7); if (!sim || !man || n < scanAt) return; scanAt = n + .16; scan();
  }
  let tick = -1, still = 0;
  function scan() {
    still = sim.tickCount === tick ? still + 1 : 0; tick = sim.tickCount; if (sim.over || still > 3) { quiet(); return; } // Ende oder Pause
    const R = L.h * 1.15, S = { march: [0, 0], hooves: [0, 0], boars: [0, 0], fight: [0, 0] }, add = (k, w, dx) => { S[k][0] += w; S[k][1] += w * dx; }; let near = 0, own = 0, ownFight = 0, heroHot = 0;
    for (const u of sim.units.values()) { const dx = u.x - L.x, dz = u.z - L.z, r = Math.hypot(dx, dz), w = 1 / (1 + (r / R) ** 3), f = u.state === 'attack' || u.state === 'cast'; if (u.slot === me) { own++; if (f) ownFight++; if (u.kind === 'hero' && u.hp < u.maxHp * .4 && f) heroHot = .25; }
      if (w < .04) continue; near += w; if (f) add('fight', w, dx / R); else if (u.state === 'move') { const c = cavalryKind(u.type, def(u.type)); add(c || 'march', w * (c ? 2.2 : 1), dx / R); } }
    const lv = (k, full) => clamp(Math.sqrt(S[k][0] / full), 0, 1) * (S[k][0] > .35 ? 1 : 0), pn = k => S[k][0] ? S[k][1] / S[k][0] : 0, f = S.fight[0], zoom = clamp(32 / (L.h + 4), .6, 1.1), dc = Math.hypot(L.x, L.z);
    const F = sim.flut, fs = F?.laeuft ? sim.time - F.t0 : -1; let wand = 0; while (fs >= 0 && donner < BLITZE.length && fs > BLITZE[donner][0] + .08) { const [t, , x, n] = BLITZE[donner++]; if (fs < t + 1) play('flut_donner_' + n, { x: L.x + x, z: L.z - 40 }); } if (fs < 0) donner = 0; if (fs > 44) { const d = L.z + 8 - F.front; wand = d > 0 ? 1 / (1 + (Math.max(0, d) / 70) ** 1.6) : .30 * clamp((74 - fs) / 5, 0, 1); if (d < 24 && !schlug) { schlug = true; play('flut_schlag'); } } else schlug = false; loop('loop_flut', wand);
    loop('loop_march', lv('march', 60) * zoom, pn('march')); loop('loop_hooves', lv('hooves', 26) * zoom, pn('hooves')); loop('loop_boars', lv('boars', 26) * zoom, pn('boars'));
    const c = (v, a, b) => clamp((v - a) / (b - a), 0, 1); loop('loop_crowd1', c(f, .8, 5) * (1 - .6 * c(f, 18, 36)), pn('fight')); loop('loop_crowd2', c(f, 5, 28) * (1 - .5 * c(f, 40, 75)), pn('fight')); loop('loop_crowd3', c(f, 26, 80), pn('fight') * .6);
    const wueste = !!sim.kiefer?.R?.an, Fl = sim.schwinge, hoch = !!Fl?.R?.an, ochse = !!sim.ochse?.R?.an; loop('loop_wind', (wueste || hoch || ochse ? .4 : 1) * (.6 + .4 * c(L.h, 24, 46))); loop('loop_canyon', wueste || ochse ? 0 : Math.exp(-(((dc - 31) / 17) ** 2)));   // Wüste und Ochsenrücken haben keine Schlucht
    if (Fl?.phase === 'warnung' && !entfaltet && Fl.auf - sim.time <= 1.4) { entfaltet = true; play('schwinge_auf'); }   // 1,35 s Ausbreiten, der schwere Schlag fällt auf 'auf'
    loop('loop_hoehe', hoch ? .7 + .3 * c(L.h, 24, 46) : 0); loop('loop_schwinge', Fl?.phase === 'offen' || Fl?.phase === 'schluss' ? clamp(1.3 - Math.hypot(Math.abs(L.x) - 28, L.z) / 30, 0, 1) : 0);   // auf den offenen Schwingen
    loop('loop_ochse', ochse ? 1 : 0);   // Schritt, Atem, Planken und Taue
    loop('loop_dune', wueste ? .75 + .25 * c(L.h, 24, 46) : 0); loop('loop_sand', wueste ? clamp(1.25 - Math.hypot(L.x, L.z + 60) / 42, 0, 1) : 0, -L.x / 40);   // aus den Nüstern des Schädels rinnt Sand
    loop('loop_water', c(24 - dc, 0, 18)); let fire = 0, fp = 0; const flame = (x, z, g, rr) => { const d = Math.hypot(x - L.x, z - L.z), w = g / (1 + (d / rr) ** 2.5); if (w > fire) { fire = w; fp = (x - L.x) / rr; } };
    for (const b of sim.barracks || []) flame(b.x, b.z, !b.alive ? 1 : b.hp < b.maxHp * .5 ? .85 : .3, 16); for (const z of sim.zones || []) if (/Shaman|fire|feuer|ash|brand|pyro|flam/i.test(z.kind)) flame(z.x, z.z, 2.2, 20); loop('loop_fire', fire, fp);
    const H = sim.hafen, hq = H ? L.z * H.dx - L.x * H.dz : 0; loop('loop_strom', H?.phase === 'strom' ? clamp(1.2 - Math.abs(hq) / 50, .3, 1) : 0, H ? hq * H.dz / 40 : 0);
    const N = sim.nacht, nachts = N?.phase === 'nacht'; loop('loop_nacht', nachts ? 1 : 0); if (nachts && duckTo < ctx.currentTime + .75) duck(-7, 1.7);   // nachts tritt die Musik zurück
    let mond = 0, mp = 0; if (nachts) for (const k of N.kegel) { const w = clamp(1.3 - Math.hypot(k.x - L.x, k.z - L.z) / 30, 0, 1); if (w > mond) { mond = w; mp = (k.x - L.x) / 30; } } loop('loop_mond', mond, mp);   // Mondlicht klingt, wo es gerade steht
    const hs = sim.hammer?.fiel >= 0 ? sim.time - sim.hammer.fiel : -1; loop('loop_magma', hs > 1 && hs < 46 ? clamp(1.2 - dc / 45, 0, 1) * clamp((46 - hs) / 24, 0, 1) : 0, -L.x / 60);   // das Magma erkaltet nach dem Schlag
    const G = sim.glocke, gl = G?.phase === 'laeuten' ? 12 - (G.schlag - sim.time) : -1, nr = Math.floor(gl + .2); if (gl < 0) schlagNr = 0; else if (nr > schlagNr && nr <= 12) { schlagNr = nr; play('glocke_schlag', { at: Math.max(0, nr - gl), vol: nr * .55 - 6.6 }); }   // zwölf Schläge, jede Sekunde einer, immer näher
    loop('loop_wach', G?.phase === 'wach' ? 1 : 0);
    loop('loop_sterneisen', sim.hammer?.phase === 'glut' ? clamp(1.2 - dc / 45, 0, 1) : 0, -L.x / 60);
    const ecke = new Map(); for (const b of sim.barracks || []) { const n = 'loop_ecke_' + volkId(sim.players?.[b.slot]?.race); if (!b.alive || !man.sfx[n]) continue; const w = clamp(1.25 - Math.hypot(b.x - L.x, b.z - L.z) / 48, 0, 1); if (w >= (ecke.get(n)?.[0] ?? 0)) ecke.set(n, [w, (b.x - L.x) / 40]); } for (const [n, [w, p]] of ecke) loop(n, w, p);
    loop('loop_bridge', sim.bridge?.state === 'turn' ? clamp(1.25 - dc / 75, .3, 1) : 0, -L.x / 60);
    const target = clamp(f / 75, 0, 1) * .5 + (own ? ownFight / own : 0) * .3 * Math.min(1, own / 6) + heroHot + (alarmAt > ctx.currentTime ? .25 : 0) + (sim.time > 900 ? .08 : 0); heat += (Math.min(1, target) - heat) * (target > heat ? .09 : .022); volk.heat(heat);
  }

  if (globalThis.document) { for (const t of ['pointerdown', 'keydown', 'click']) document.addEventListener(t, unlock, { capture: true, passive: true }); if (globalThis.navigator?.userActivation?.hasBeenActive) unlock(); }
  return { setVoice,
    load, vorbereiten, unlock, handle, update, music, intro, feedback, setMatch, setListener, play,
    ui(name) { unlock(); const n = UI[name] || (man?.sfx['ui_' + name] ? 'ui_' + name : name); if (n === 'alarm') alarm(); else play(n); },
    setVolume(v) { Object.assign(vol, v); applyVol(); }, get muted() { return muted; }, set muted(v) { muted = !!v; applyVol(); }, get context() { return ctx; }, get listener() { return L; }, stats: st,
    /** nur für die Tonprobe: Schichten von Hand mischen */ mix(w) { return volk.mix(w); },
    get song() { return song ? { name: song.name } : volk.state; }, get loops() { return Object.fromEntries([...loops].map(([k, l]) => [k, +l.g.gain.value.toFixed(3)])); }, get bus() { return bus; }, get ready() { return !!man; },
    dispose() { if (globalThis.document) for (const t of ['pointerdown', 'keydown', 'click']) document.removeEventListener(t, unlock, { capture: true }); quiet(); songId++; volk.stop(0); ctx?.close?.(); ctx = null; dead = true; },
  };
}
export default createAudio;
