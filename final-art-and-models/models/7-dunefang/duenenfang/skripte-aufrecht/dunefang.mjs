// node tools/dunefang.mjs <ordner>: the Dunefang beside Rauk and Steelcrown footmen, taken with the game camera
import { open } from './browser.mjs'; import fs from 'node:fs'; const dir = 'shots/' + (process.argv[2] || 'dune'); fs.mkdirSync(dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Dunefang', hero: 'HE_Rauk', teamSize: 1, races: { 3: 'Human', 6: 'Human', 9: 'Human' } }).then(() => 1));
  const A = ['HE_Hekka', 'HE_Rauk', 'DF_HyenaWarrior', 'DF_WolfBlade', 'DF_TuskThrower', 'DF_SaltCaller', 'HU_Footman'];
  console.log(JSON.stringify(await page.evaluate(async A => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; for (const n of A) await f.view.crowd.loadType(n);
    for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0; const p = s.players.find(p => p && p.race === 'Dunefang'), h = s.players.find(p => p && p.race === 'Human'), b = s.barracks.find(b => b.team === p.team); let x = b.x - 7;
    for (const n of A) { const def = s.data.units[n] || s.data.heroes[n] || { Name: n, Radius: 1.2, Range: 0, Bounty: 0, XP: 0, DamageType: 'Normal' }, z = b.z + 9.5, u = s.base(n.startsWith('HE_') ? 'hero' : 'soldier', n, n.startsWith('HU') ? h : p, x, z, { ...def, Radius: def.Radius ?? .6 }); u.dx = 0; u.dz = 1; u.px = x; u.pz = z; s.put(u); u.x = u.px = x; u.z = u.pz = z; x += 2.4; }
    s.update = () => {}; s.tick = () => {}; f.session.pause?.(true); return A.map(n => [n, f.view.crowd.types?.get?.(n)?.dummy]); }, A)));
  for (const [n, h, dx] of [['nah', 11, -2.2], ['mittel', 24, 0], ['nah2', 11, 5]]) { await page.evaluate(([h, dx]) => { const f = window.__fw, s = f.sim, p = s.players.find(p => p && p.race === 'Dunefang'), b = s.barracks.find(b => b.team === p.team), c = f.view.cam; c.focus(b.x + dx, b.z + 9, true); c.th = c.height = h; for (let k = 0; k < 12; k++) f.view.frame(1, .12, []); }, [h, dx]); await page.waitForTimeout(200); await page.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 92 }); }
} finally { await close(); }
