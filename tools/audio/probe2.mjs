// Prüft Stimmen und Volksmusik kopflos: node tools/audio/probe2.mjs [volk] [sekunden]. Schreibt den Ausgang nach .cache/probe_<volk>.f32
import { open } from '../browser.mjs'; import fs from 'node:fs';
const [race = 'Human', secs = 40, warm = 60, wucht = 0, url = 'dev/audio.html'] = process.argv.slice(2); const o = await open(url, { w: 800, h: 600 }), p = o.page;
try {
  await p.waitForFunction('window.ready'); await p.click('h1'); await p.waitForFunction('audio.ready');
  await p.evaluate(async ([race, warm, wucht]) => {
    performance.setResourceTimingBufferSize(2000); const c = audio.context, s = c.createScriptProcessor(4096, 2, 2); window.rec = []; s.onaudioprocess = e => rec.push([e.inputBuffer.getChannelData(0).slice(), e.inputBuffer.getChannelData(1).slice()]); audio.bus.lim.connect(s); s.connect(c.destination);
    window.log = []; const { loadData } = await import('../js/sim/data.js'), { createSim } = await import('../js/sim/sim.js'), data = await loadData(), R = data.races.find(r => r.toLowerCase() === race.toLowerCase()), pl = [];
    for (let s = 0; s < 6; s++) { const r = s < 1 ? R : data.races[(s + data.races.indexOf(R)) % data.races.length], hs = data.race[r].heroes; pl.push({ slot: s, race: r, hero: hs[s % hs.length], name: 'S' + s, ai: 'normal' }); }
    const sim = window.sim = createSim({ data, seed: 5, teamSize: 3, bridge: true, players: pl }), v = { cam: { x: 0, z: 0, height: 32 } }; for (let i = 0; i < warm * 20; i++) sim.tick([]);
    const now = () => +c.currentTime.toFixed(1); window.t0 = c.currentTime; audio.setMatch(sim, 0); audio.music('battle'); audio.intro?.(true); setTimeout(() => audio.intro?.(false), 7200);
    let last = performance.now(), acc = 0, wk = 0; setInterval(() => { const n = performance.now(); acc += n - last; last = n; const ev = []; while (acc >= 50) { acc -= 50; sim.tick([]); ev.push(...sim.events); } if (wucht) for (const e of ev) if (e.type === 'hit' || e.type === 'impact') e.wucht = { kraft: Math.random(), stoff: ['schild', 'stahl', 'leder', 'stein'][wk++ % 4], schwer: Math.random() < .2 }; audio.update(ev, sim, v); }, 16);
    setInterval(() => { const h = sim.players[0].heroId; if (h) audio.feedback({ t: Math.random() < .5 ? 'move' : 'attack', ids: [h] }, sim); }, 3000);
  }, [race, +warm, +wucht]).catch(e => console.log('Fehler', e.message));
  for (let t = 0; t < +secs; t += 5) { await p.waitForTimeout(5000); console.log(await p.evaluate(() => JSON.stringify({ t: +(audio.context.currentTime - t0).toFixed(1), v: audio.stats.voices, ok: audio.stats.played, weg: audio.stats.dropped, heat: +audio.stats.heat.toFixed(2), song: audio.song }))); }
  const names = await p.evaluate(() => performance.getEntriesByType('resource').filter(e => /assets\/audio/.test(e.name)).map(e => [e.name.split('/audio/')[1], e.encodedBodySize])); console.log('geladen', names.length, 'MB', (names.reduce((a, b) => a + b[1], 0) / 1e6).toFixed(2), 'Musik', names.filter(n => /music/.test(n[0])).map(n => n[0]).join(' '), 'Helden', [...new Set(names.filter(n => /voice\/HE/.test(n[0])).map(n => n[0].split('_')[1]))].join(' '));
  await p.evaluate("audio.music('win')"); await p.waitForTimeout(1500); console.log('Sieg:', await p.evaluate(() => JSON.stringify(audio.song) + ' ' + performance.getEntriesByType('resource').filter(e => /sieg|victory/.test(e.name)).map(e => e.name.split('/').pop())));
  const b = await p.evaluate(() => { const n = rec.length * 4096, f = new Float32Array(n * 2); rec.forEach(([l, r], i) => { for (let k = 0; k < 4096; k++) { f[(i * 4096 + k) * 2] = l[k]; f[(i * 4096 + k) * 2 + 1] = r[k]; } }); const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); });
  fs.mkdirSync(import.meta.dirname + '/.cache', { recursive: true }); fs.writeFileSync(import.meta.dirname + `/.cache/probe_${race}.f32`, Buffer.from(b, 'base64'));
} finally { await o.close(); }
