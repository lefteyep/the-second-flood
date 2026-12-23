// Kopfloser Test: spielt eine Schlacht, zeichnet den Ausgang auf. node tools/audio/probe.mjs [warm] [sekunden] [name] [x] [z] [h]
import { open } from '../browser.mjs'; import fs from 'node:fs';
const [warm = 120, secs = 20, name = 'schlacht', x = 0, z = 0, h = 32, mus = .5, sfx = .8] = process.argv.slice(2).map((v, i) => i === 2 ? v : +v);
const o = await open('dev/audio.html', { w: 1200, h: 900 }), p = o.page;
try {
  await p.waitForFunction('window.ready'); await p.click('h1'); await p.waitForFunction('audio.ready');
  await p.evaluate(() => { const c = audio.context, s = c.createScriptProcessor(4096, 2, 2); window.rec = []; s.onaudioprocess = e => { rec.push([e.inputBuffer.getChannelData(0).slice(), e.inputBuffer.getChannelData(1).slice()]); }; audio.bus.lim.connect(s); s.connect(c.destination); });
  await p.waitForFunction('audio.stats.loaded > 170', null, { timeout: 90000 }); console.log('Sample-Rate', await p.evaluate('audio.context.sampleRate'), 'Zustand', await p.evaluate('audio.context.state'));
  await p.evaluate(o => battle(o), { warm, x, z, h }); await p.waitForFunction('audio.song?.name === "battle"', null, { timeout: 60000 }); await p.evaluate(([m, s]) => audio.setVolume({ music: m, sfx: s }), [mus, sfx]); await p.waitForTimeout(1500); await p.evaluate('rec.length = 0');
  for (let t = 0; t < secs; t += 5) { await p.waitForTimeout(5000); console.log(await p.evaluate(() => JSON.stringify({ v: audio.stats.voices, ok: audio.stats.played, weg: audio.stats.dropped, heat: +audio.stats.heat.toFixed(2), g: audio.song?.gains.map(v => +v.toFixed(2)), red: +audio.bus.lim.reduction.toFixed(1), l: audio.loops, u: sim.units.size }))); }
  const b = await p.evaluate(() => { const n = rec.length * 4096, f = new Float32Array(n * 2); rec.forEach(([l, r], i) => { for (let k = 0; k < 4096; k++) { f[(i * 4096 + k) * 2] = l[k]; f[(i * 4096 + k) * 2 + 1] = r[k]; } }); const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); });
  fs.writeFileSync(import.meta.dirname + `/.cache/rec_${name}.f32`, Buffer.from(b, 'base64'));
} finally { await o.close(); }
