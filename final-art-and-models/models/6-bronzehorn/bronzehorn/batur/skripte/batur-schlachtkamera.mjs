// node tools/voelkerschau.mjs <ordner> [zusatz] [Volk]: stellt je neuem Volk alle Einheiten, Helden und Kasernenstufen in ihrer Ecke auf und fotografiert sie mit der Spielkamera
import { open } from './browser.mjs'; import fs from 'node:fs';
const dir = process.argv[2] || 'schau', mehr = process.argv[3] || ''; fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen' + mehr, { w: 1280, h: 720 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Bronzehorn', hero: 'HE_Batur', teamSize: 1, races: { 3: 'Dunefang', 6: 'Bronzehorn', 9: 'Dunefang' } }).then(() => 1)); // ohne then käme das ganze Spiel als Kopie zurück und die Seite stirbt
  await page.evaluate(async () => { const f = window.__fw, s = f.sim, ui = document.getElementById('ui'); ui.style.display = 'none'; for (const n of ['HE_Batur','HE_Tarek','BH_Axeman','BH_HornArcher','DF_JawHyena']) await f.view.crowd.loadType(n); // alle vorher, der Reihe nach: mit manual lädt das Spiel späte Figuren nicht nach
    for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0; const U = { Bronzehorn: ['BH_MaskWarrior','BH_Axeman','HE_Tarek','HE_Batur'], Dunefang: ['HE_Varga','HE_Rauk','DF_JawHyena','DF_HyenaWarrior'], Human: ['HE_Captain','HU_Footman','HU_Knight'] };
    for (const p of s.players) if (p && U[p.race]) { const b = s.barracks.find(b => b.team === p.team); let x = b.x - 12, z = b.z + 9.5; for (const n of U[p.race]) { const gr = /TentOx|Zeltoch|Mastodon|HarpoonCrab/.test(n) ? 5 : /Rider|Nara/.test(n) ? 3.4 : 2.1; x += gr / 2; const def = s.data.units[n] || s.data.heroes[n] || { Name: n, Radius: 1.9, Range: 0, Bounty: 0, XP: 0, DamageType: 'Normal' }, u = s.base(n.startsWith('HE_') ? 'hero' : 'soldier', n, p, x, z, { ...def, Radius: def.Radius ?? .6 }); u.dx = 0; u.dz = 1; u.px = x; u.pz = z; s.put(u); u.x = u.px = x; u.z = u.pz = z; x += gr / 2; } } });
  for (const [i, r] of [[0, 'Bronzehorn']].filter(q => !process.argv[4] || q[1] === process.argv[4])) for (const t of [1]) {
    await page.evaluate(([i, t]) => { const f = window.__fw, s = f.sim, b = s.barracks.find(b => b.team === i); s.update = () => {}; s.tick = () => {}; f.session.pause?.(true); b.tier = t; const c = f.view.cam; c.focus(b.x - 11, b.z + 9.5, true); c.th = c.height = 11; for (let k = 0; k < 12; k++) f.view.frame(1, .12, []); }, [i, t]);
    await page.waitForTimeout(200); await page.screenshot({ path: `shots/${dir}/${r}_${t}.jpg`, type: 'jpeg', quality: 88 });
  }
} finally { await close(); }
