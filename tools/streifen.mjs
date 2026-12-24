// node tools/streifen.mjs <ordner> '<opts>' <spielzeit> <bilder> <ms je bild> 'js zum Ausrichten' [breite] [höhe] [name]: Bildfolge eines Kampfs als Einzelbilder (Oberfläche ausgeblendet)
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, o = '{}', t = '60', n = '12', ms = '50', js = '', w = 960, h = 600, name = 'f'] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html', { w: +w, h: +h });
try {
  await page.evaluate(o => { let z = 7; const zufall = Math.random; Math.random = () => (z = z * 16807 % 2147483647) / 2147483647; const p = window.__fwStart({ manual: true, seed: 7, races: null, ...o }); return Promise.resolve(p).then(() => { Math.random = zufall; }); }, JSON.parse(o));
  await page.evaluate(([t, js]) => { document.getElementById('ui').style.display = 'none'; const f = window.__fw, v = f.view, c = v.cam; v.arena.dynamic = false; let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); f.session.takeEvents(); }
    window.fight = () => { let b = null, bs = -1; for (const u of f.sim.units.values()) { let s = 0, T = new Set(); for (const q of f.sim.units.values()) if ((q.x - u.x) ** 2 + (q.z - u.z) ** 2 < 49) { s++; T.add(q.team); } s *= T.size; if (s > bs) { bs = s; b = u; } } return b; };
    v.bars = 'off'; const R = v.arena.render; v.arena.render = () => {}; window.zeig = R; new Function('f', 'v', 'c', 'fight', js)(f, v, c, window.fight); c.x = c.tx; c.z = c.tz; c.height = c.th; for (let i = 0; i < 90; i++) f.step(33); v.arena.render = R; if (window.nach) window.nach(f, v, c); }, [+t, js]);
  for (let i = 0; i < +n; i++) { await page.evaluate(ms => { const f = window.__fw; f.view.arena.raw.schatten?.(); f.step(ms); }, +ms); await page.screenshot({ path: `shots/${dir}/${name}${String(i).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 88 }); }
  console.log(await page.evaluate(() => { const f = window.__fw, s = f.view.stats; return JSON.stringify([s.calls, s.tris, s.units, f.view.wucht?.stat, f.view.crowd.corpses.length, f.sim.time, f.sim.hash()]); }));
} finally { await close(); }
