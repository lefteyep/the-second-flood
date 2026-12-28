// node tools/voelkerschau.mjs <ordner> [zusatz] [Volk]: stellt je neuem Volk alle Einheiten, Helden und Kasernenstufen in ihrer Ecke auf und fotografiert sie mit der Spielkamera
import { open } from './browser.mjs'; import fs from 'node:fs';
const dir = process.argv[2] || 'schau', mehr = process.argv[3] || ''; fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen' + mehr, { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Tideshell', hero: 'HE_Iva', teamSize: 1, races: { 3: 'Bronzehorn', 6: 'Dunefang', 9: 'Human' } }).then(() => 1)); // ohne then käme das ganze Spiel als Kopie zurück und die Seite stirbt
  await page.evaluate(async () => { const f = window.__fw, s = f.sim, ui = document.getElementById('ui'); ui.style.display = 'none'; for (const n of ['HE_Anchor', 'HE_Tarek', 'HE_Nara', 'HE_Hekka', 'HE_Rauk']) await f.view.crowd.loadType(n);
    for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0; const U = { Tideshell: ['TS_ShearFighter', 'TS_ShearFighter', 'TS_ShearFighter', 'TS_Harpooner', 'TS_ShieldSoldier', 'HE_Iva'], Bronzehorn: ['BH_MaskWarrior', 'BH_HornArcher', 'BH_Axeman', 'BH_AmberCaller', 'BH_OxRider', 'BH_TentOx', 'HE_Tarek', 'HE_Nara', 'SU_Zeltochse'], Dunefang: ['DF_HyenaWarrior', 'DF_TuskThrower', 'DF_JawHyena', 'DF_JawHyena', 'DF_JawHyena', 'DF_SaltCaller', 'DF_WolfBlade', 'DF_WarMastodon', 'HE_Rauk', 'HE_Hekka'] };
    for (const p of s.players) if (p && U[p.race]) { const b = s.barracks.find(b => b.team === p.team); let x = b.x + 9, z = b.z + 9.5, nr = 0; for (const n of U[p.race]) { const gr = /TentOx|Zeltoch|Mastodon|HarpoonCrab/.test(n) ? 5 : /Rider|Nara/.test(n) ? 3.4 : 2.1; x += gr / 2; const def = s.data.units[n] || s.data.heroes[n] || { Name: n, Radius: 1.9, Range: 0, Bounty: 0, XP: 0, DamageType: 'Normal' }, u = s.base(n.startsWith('HE_') ? 'hero' : 'soldier', n, p, x, z, { ...def, Radius: def.Radius ?? .6 }); const wi = [.35, 1.9, 3.6, .2, .2, 0][nr++] || 0; u.dx = Math.sin(wi); u.dz = Math.cos(wi); u.px = x; u.pz = z; s.put(u); u.x = u.px = x; u.z = u.pz = z; x += gr / 2; } } });
  for (const [n, th, dx] of [['nah', 7.5, 12.3], ['mittel', 13, 14.5]]) {
    await page.evaluate(([th, dx]) => { const f = window.__fw, s = f.sim, b = s.barracks.find(b => b.team === 0); s.update = () => {}; s.tick = () => {}; f.session.pause?.(true); b.tier = 1; const c = f.view.cam; c.focus(b.x + dx, b.z + (9), true); c.th = c.height = th; for (let k = 0; k < 14; k++) f.view.frame(1, .12, []); }, [th, dx]);
    await page.waitForTimeout(200); await page.screenshot({ path: `shots/${dir}/${n}.png` });
  }
} finally { await close(); }
