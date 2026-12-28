// node selka-spiel.mjs <Spielordner> <Ausgabe> : Selka im Spiel MIT echten Soldaten (tools/blick.mjs zeigt spaetere Einheiten als weisse Platzhalter), dazu vier Augenblicke des Kerzenflackerns
import fs from 'node:fs'; const [g, out] = process.argv.slice(2); process.chdir(g); const { open } = await import(g + '/tools/browser.mjs'); fs.mkdirSync(out, { recursive: true });
const { page, close } = await open('index.html?roh&ohnevorladen', { w: 1280, h: 800 }), t0 = Date.now();
try {
  await page.evaluate(() => __fwStart({ manual: true, seed: 7, races: null, race: 'Undead', hero: 'HE_Mourner', teamSize: 1 }).then(() => 1));
  const lauf = t => page.evaluate(t => { const f = __fw; f.view.arena && (f.view.arena.dynamic = false); let g = 0; while (f.sim.time < t && g++ < 1e5) { f.session.update(50); f.session.takeEvents(); } for (let i = 0; i < 25; i++) f.step(40, false); return [...new Set([...f.sim.units.values()].map(u => u.type))]; }, t);
  const arten = await lauf(1); const stand = await page.evaluate(a => a.map(n => [n, __fw.view.crowd.types?.get?.(n)?.dummy ?? '?']), arten); console.log('vorher (true = Platzhalter)', JSON.stringify(stand));
  await page.evaluate(async a => { for (const n of a) await __fw.view.crowd.loadType(n); return 1; }, arten);
  console.log('geladen', JSON.stringify(await page.evaluate(a => a.map(n => [n, __fw.view.crowd.types?.get?.(n)?.dummy ?? '?']), arten)), (Date.now() - t0) / 1000);
  const bild = async (n, dz, h, vor = 0) => { const r = await page.evaluate(([dz, h, vor]) => { const f = __fw, v = f.view, c = v.cam, u = f.sim.units.get(f.sim.players.filter(Boolean)[0].heroId); document.getElementById('ui').style.display = 'none'; c.focus(u.x, u.z + dz, true); c.th = c.height = h; c.x = c.tx; c.z = c.tz; for (let i = 0; i < vor; i++) f.step(40, true); f.step(16, true); v.crowd.recs.forEach(r => { r.age = 1; }); for (let i = 0; i < 4; i++) f.step(16, i > 1); return [v.stats.calls, v.stats.units, ...['x', 'z'].map(k => u[k])]; }, [dz, h, vor]); await page.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 92 }); console.log(n, JSON.stringify(r)); };
  await bild('nah', 0, 13); await bild('spiel', 0, 26); for (let i = 0; i < 5; i++) await bild('flacker' + i, -2.2, 6.5, i ? 3 : 0);
} finally { await close(); }
