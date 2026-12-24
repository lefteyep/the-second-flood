// node tools/voelkerschau.mjs <ordner> [zusatz] [Volk]: stellt je neuem Volk alle Einheiten, Helden und Kasernenstufen in ihrer Ecke auf und fotografiert sie mit der Spielkamera
import { open } from './browser.mjs'; import fs from 'node:fs';
const dir = process.argv[2] || 'schau', mehr = process.argv[3] || ''; fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen' + mehr, { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Tideshell', hero: 'HE_Iva', teamSize: 1, races: { 3: 'Bronzehorn', 6: 'Dunefang', 9: 'Human' } }).then(() => 1)); // ohne then käme das ganze Spiel als Kopie zurück und die Seite stirbt
  await page.evaluate(async () => { const f = window.__fw, s = f.sim, ui = document.getElementById('ui'); ui.style.display = 'none'; for (const n of ['HE_Anchor', 'HE_Tarek', 'HE_Nara', 'HE_Hekka', 'HE_Rauk']) await f.view.crowd.loadType(n);
    for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0; const U = { Tideshell: ['TS_ShieldSoldier', 'TS_Harpooner', 'TS_ShearFighter', 'TS_TidePriestess', 'TS_CrabRider', 'TS_HarpoonCrab', 'HE_Iva', 'HE_Anchor'], Bronzehorn: ['BH_MaskWarrior', 'BH_HornArcher', 'BH_Axeman', 'BH_AmberCaller', 'BH_OxRider', 'BH_TentOx', 'HE_Tarek', 'HE_Nara', 'SU_Zeltochse'], Dunefang: ['DF_HyenaWarrior', 'DF_TuskThrower', 'DF_JawHyena', 'DF_JawHyena', 'DF_JawHyena', 'DF_SaltCaller', 'DF_WolfBlade', 'DF_WarMastodon', 'HE_Rauk', 'HE_Hekka'] };
    for (const p of s.players) if (p && U[p.race]) { const b = s.barracks.find(b => b.team === p.team); let x = b.x - 12, z = b.z + 9.5; for (const n of U[p.race]) { const gr = /TentOx|Zeltoch|Mastodon|HarpoonCrab/.test(n) ? 5 : /Rider|Nara/.test(n) ? 3.4 : 2.1; x += gr / 2; const def = s.data.units[n] || s.data.heroes[n] || { Name: n, Radius: 1.9, Range: 0, Bounty: 0, XP: 0, DamageType: 'Normal' }, u = s.base(n.startsWith('HE_') ? 'hero' : 'soldier', n, p, x, z, { ...def, Radius: def.Radius ?? .6 }); u.dx = 0; u.dz = 1; u.px = x; u.pz = z; s.put(u); u.x = u.px = x; u.z = u.pz = z; x += gr / 2; } } });
  for (const [i, r] of [[0, 'Tideshell'], [1, 'Bronzehorn'], [2, 'Dunefang']].filter(q => !process.argv[4] || q[1] === process.argv[4])) for (const t of [1, 5]) {
    await page.evaluate(([i, t]) => { const f = window.__fw, s = f.sim, b = s.barracks.find(b => b.team === i); s.update = () => {}; s.tick = () => {}; f.session.pause?.(true); b.tier = t; const c = f.view.cam; c.focus(b.x + (t > 1 ? 0 : 1), b.z + (t > 1 ? 2 : 6), true); c.th = c.height = t > 1 ? 34 : 24; for (let k = 0; k < 12; k++) f.view.frame(1, .12, []); }, [i, t]);
    await page.waitForTimeout(200); await page.screenshot({ path: `shots/${dir}/${r}_${t}.jpg`, type: 'jpeg', quality: 88 });
  }
} finally { await close(); }
