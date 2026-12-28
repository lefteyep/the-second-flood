// node tools/bhschlacht.mjs <ordner> [je Seite] [Gegner] : grosse Schlacht mit allen Bronzehorn-Figuren gegen ein anderes Volk
import { open } from './browser.mjs'; import fs from 'node:fs';
const dir = process.argv[2] || 'schlacht', n = +(process.argv[3] || 60), geg = process.argv[4] || 'Orc'; fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(g => window.__fwStart({ manual: true, seed: 7, race: 'Bronzehorn', hero: 'HE_Tarek', teamSize: 1, races: { 3: g } }).then(() => 1), geg);
  const info = await page.evaluate(async ([n, geg]) => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; const A = ['BH_MaskWarrior', 'BH_MaskWarrior', 'BH_Axeman', 'BH_Axeman', 'BH_HornArcher', 'BH_AmberCaller', 'BH_OxRider'], pl = s.players.filter(Boolean), p0 = pl.find(p => p.race === 'Bronzehorn'), p1 = pl.find(p => p.race === geg) || pl.find(p => p !== p0), B = Object.keys(s.data.units).filter(k => s.data.units[k].Race === p1.race || s.data.units[k].race === p1.race);
    const C = B.length ? B : [...new Set([...s.units.values()].filter(u => u.player === p1 || u.p === p1).map(u => u.type || u.t))]; for (const k of ['HE_Tarek', 'HE_Nara', ...A]) await f.view.crowd.loadType(k); for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0;
    const cx = 0, cz = 4, add = (k, p, x, z, dz) => { const d = s.data.units[k] || s.data.heroes[k], u = s.base(k.startsWith('HE_') ? 'hero' : 'soldier', k, p, x, z, { ...d, Radius: d.Radius ?? .6 }); u.dx = 0; u.dz = dz; s.put(u); u.x = u.px = x; u.z = u.pz = z; };
    for (let i = 0; i < n; i++) { const r = Math.floor(i / 12), c = i % 12 - 5.5; const k = r === 0 ? A[i % 4] : r === 1 ? A[2 + i % 2] : r === 2 ? (i % 3 ? 'BH_HornArcher' : 'BH_AmberCaller') : (i % 3 ? A[i % 4] : 'BH_OxRider'); add(k, p0, cx + c * 1.8 + (r % 2) * .8, cz + 3 + r * 2.3, -1); if (C.length) add(C[i % C.length], p1, cx + c * 1.8, cz - 3 - r * 2.2, 1); }
    for (const [k, x, z] of [['HE_Nara', cx + 4, cz + 4.4], ['HE_Tarek', cx - 3, cz + 1.6]]) { const u = s.spawnHero(p0, { hero: k, heroLevel: 5, heroXp: 0, brain: { think: 0, retreat: false } }); s.heroPassive(u); s.recalc(u); u.hp = u.maxHp; u.x = u.px = x; u.z = u.pz = z; u.dx = 0; u.dz = -1; } return JSON.stringify({ C, p: pl.map(p => p.race), n: s.list.length, fehlt: f.view.crowd.missing }); }, [n, geg]); console.log(info);
  for (const [i, th] of [[2, 12], [70, 16], [110, 26]]) {
    await page.evaluate(([i, th]) => { const f = window.__fw, c = f.view.cam; for (let k = 0; k < i; k++) f.session.update(50); c.focus(0, 5.5, true); c.th = c.height = th; for (let k = 0; k < 12; k++) f.step(40, k > 8); }, [i, th]);
    await page.waitForTimeout(300); await page.screenshot({ path: `shots/${dir}/${th}.jpg`, type: 'jpeg', quality: 88 }); console.log(th, await page.evaluate(() => { const r = window.__fw.view.renderer?.info?.render; return r ? r.triangles + ' ' + r.calls : ''; }));
  }
} finally { await close(); }
