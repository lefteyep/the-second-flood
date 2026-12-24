// Kampfmusik je Volk: fünf Abschnitte in drei Schichten (Lage, Kampf, Krise), in wechselnder Folge aneinandergereiht.
// Jeder Abschnitt liegt mit seinem Ausklang in der Datei, daher überlappen sie wie bei echten Spielern. Bei langer Ruhe schweigt die Musik eine Weile.
const LAYERS = 3;
export function createVolksmusik({ ctx, man, bus, file, buf }) {
  let s = null, id = 0, h = 0, hand = false;
  const files = race => [1, 2, 3].map(i => man().music[`${race}_${i}`]?.f);
  async function start(race, { at } = {}) {
    if (!man().volk?.[race]) race = 'human'; if (s?.race === race) return; stop(2); const my = ++id, m = man().volk[race]; let bs;
    try { bs = await Promise.all(files(race).map(f => file(f))); } catch (e) { console.warn('Musik fehlt', e?.message || e); return; } if (my !== id) return;
    const c = ctx(), out = c.createGain(); out.connect(bus().duck); const g = [1, 0, 0].map(v => { const q = c.createGain(); q.gain.value = v; q.connect(out); return q; });
    s = { race, m, bs, out, g, mood: [1, 0, 0], moodAt: 0, next: Math.max(c.currentTime + .1, at?.() || 0), from: 0, bag: [], last: -1, src: new Set(), run: 0, calm: 0, pause: false }; h = 0; hand = false; tick();
  }
  function stop(t = 2) {
    id++; if (!s) return; const o = s, c = ctx(), n = c.currentTime; s = null; o.out.gain.setTargetAtTime(0, n, Math.max(.02, t / 3)); for (const q of o.src) try { q.stop(n + t * 1.7); } catch { /* aus */ }
    setTimeout(() => { o.out.disconnect(); if (s?.race !== o.race) for (const f of files(o.race)) buf.delete(f); }, t * 1800);
  }
  function draw() { // Beutel: jeder Abschnitt einmal, nie zweimal derselbe hintereinander
    if (!s.bag.length) { s.bag = [...Array(s.m.n).keys()].sort(() => Math.random() - .5); if (s.bag[0] === s.last) s.bag.push(s.bag.shift()); } return s.last = s.bag.shift();
  }
  function tick() { // kurz vor dem Ende eines Abschnitts den nächsten auf den Schlag genau ansetzen
    if (!s) return; const c = ctx(), n = c.currentTime; if (n < s.next - .8) return; const m = s.m, at = Math.max(n + .04, s.next);
    s.calm = h < .12 ? s.calm + 1 : 0; s.run++;
    if (!hand && s.calm >= 2 && s.run >= 5 && Math.random() < .6) { s.run = 0; s.pause = true; s.from = at; s.next = at + m.sec * 1.5; return; }
    s.pause = false; const k = draw(), off = m.pre + k * m.step;
    s.bs.forEach((b, i) => { const q = c.createBufferSource(); q.buffer = b; q.connect(s.g[i]); q.start(at, off, m.sec + m.tail); s.src.add(q); const o = s; q.onended = () => { o.src.delete(q); q.disconnect(); }; }); s.from = at; s.next = at + m.sec; s.k = k;
  }
  const bar = () => s.m.bpb * 60 / s.m.bpm;
  function heat(v) { // Schichten nur an Taktgrenzen wechseln, mit Trägheit gegen Flattern
    h = v; if (!s || hand) return; const n = ctx().currentTime; if (s.pause && v > .27 && s.next > n + 1) s.next = n + .1; // der Kampf beendet die Stille
    if (n < s.moodAt || n < s.from) return; const two = v > (s.mood[1] ? .16 : .27) ? 1 : 0, three = v > (s.mood[2] ? .4 : .54) ? 1 : 0, w = [three ? .8 : 1, two, three]; if (w.every((q, i) => q === s.mood[i])) return;
    const b = bar(), t = s.from + Math.ceil((n - s.from + .05) / b) * b; set(w, t, n); s.moodAt = t + b * (three ? 6 : 3);
  }
  function set(w, t, n) { w.forEach((v, i) => { const p = s.g[i].gain, up = v > s.mood[i]; p.cancelScheduledValues(n); p.setTargetAtTime(v, up ? Math.max(n, t - .25) : t, up ? .16 : 1.1); }); s.mood = w; }
  return {
    start, stop, tick, heat,
    /** Anflug übersprungen: sofort loslegen statt nach dem Einsatz */
    now() { if (!s) return; const n = ctx().currentTime; if (s.next < n + .35 || (s.run && s.from <= n + .3)) return; for (const q of s.src) try { q.stop(); } catch { /* aus */ } s.src.clear(); s.next = n + .3; tick(); },
    mix(w) { if (!s) return false; hand = true; set([...w], ctx().currentTime, ctx().currentTime); return true; },
    get state() { return s && { name: 'battle', race: s.race, part: s.k, pause: s.pause, mood: [...s.mood], gains: s.g.map(q => +q.gain.value.toFixed(2)), next: +(s.next - ctx().currentTime).toFixed(1) }; }, LAYERS,
  };
}
