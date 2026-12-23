// Echte Schlacht (Regelkern + Ansicht): Bilder, Zeichenaufrufe und CPU-Zeit der Effekte -> shots/vfx/b_*.jpg
// node tools/fx/battle.mjs [qualität] [startsekunde] [anzahl]
import { open } from '../browser.mjs'; import fs from 'node:fs';
const q = process.argv[2] || 'high', T0 = +(process.argv[3] || 70), N = +(process.argv[4] || 4);
const { page, close } = await open(`dev/crowd.html?real&still&q=${q}`, { w: 1280, h: 720 });
try { await page.waitForFunction('window.ready', { timeout: 240000 });
  const info = await page.evaluate(async T0 => {
    const v = view.vfx, W = window.W = { u: 0, n: 0, h: 0, hm: 0, um: 0, cast: 0, kinds: {} };
    const ou = v.update, oh = v.handle; v.update = (...a) => { const t = performance.now(); ou(...a); const d = performance.now() - t; W.u += d; W.n++; W.um = Math.max(W.um, d); }; v.handle = (...a) => { const t = performance.now(); const r = oh(...a); W.h += performance.now() - t; const k = a[0].type; W.kinds[k] = (W.kinds[k] || 0) + 1; return r; };
    for (let i = 0; i < T0 * 20; i++) step(.05, false); return { units: sim.units.size, time: sim.time, vfx: !!v };
  }, T0); console.log(JSON.stringify(info));
  for (let k = 0; k < N; k++) { const r = await page.evaluate(async k => {
      // Bis zum nächsten Heldenzauber laufen, dann die Kamera dorthin
      let hit = null; const w = () => { step(.05, false); for (const e of sim.events) view.vfx.handle(e, sim); view.vfx.update(sim, 1, view.vfx.time ?? 0, .05); };
      for (let i = 0; i < 1200 && !hit; i++) { step(.05, false); const e = sim.events.find(e => e.type === 'cast' || e.type === 'effect'); if (e) { const x = e.tx ?? e.x ?? 0, z = e.tz ?? e.z ?? 0; let n = 0; for (const u of sim.units.values()) if (Math.hypot(u.x - x, u.z - z) < 12) n++; if (n > 28) { hit = e; view.cam.focus(x, z, true); } } }
      W.u = W.n = W.h = W.um = 0; for (let i = 0; i < 40; i++) { w(); if (i > 24 && sim.events.some(e => e.type === 'effect')) break; }
      for (let i = 0; i < 3; i++) step(.05); const a = { hit: hit && hit.key + ' ' + hit.hero, units: sim.units.size, stats: view.vfx.stats, calls: view.stats.calls, cpu: view.stats.cpuLast, upd: W.u / W.n, updMax: W.um, handle: W.h / W.n }; return { a, url: document.getElementById('c').toDataURL('image/jpeg', .88) }; }, k);
    console.log(JSON.stringify(r.a)); fs.writeFileSync(`/root/fw/shots/vfx/b_${q}_${k}.jpg`, Buffer.from(r.url.split(',')[1], 'base64')); }
  console.log(JSON.stringify(await page.evaluate('W.kinds')));
} finally { await close(); }
