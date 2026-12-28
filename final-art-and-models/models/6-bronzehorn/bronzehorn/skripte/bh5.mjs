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
[['BH_Axeman',-5,7,1],['BH_MaskWarrior',-3,7,1],['BH_HornArcher',-1,7,1],['BH_AmberCaller',1,7,1],['BH_Axeman',-5,4,-1],['BH_MaskWarrior',-3,4,-1],['BH_HornArcher',-1,4,-1],['BH_AmberCaller',1,4,-1]].forEach(a=>add(a[0],p0,a[1],a[2],a[3]));
    for (const [k, x, z, dz] of [['HE_Tarek', 3.4, 7,1],['HE_Tarek',3.4,4,-1]]) { const u = s.spawnHero(p0, { hero: k, heroLevel: 5, heroXp: 0, brain: { think: 0, retreat: false } }); s.heroPassive(u); s.recalc(u); u.hp = u.maxHp; u.x = u.px = x; u.z = u.pz = z; u.dx = 0; u.dz = dz; } return JSON.stringify({ C, p: pl.map(p => p.race), n: s.list.length, fehlt: f.view.crowd.missing }); }, [n, geg]); console.log(info);
  for (const [i, th, fx] of [[0, 9, -.8], [0, 6.5, 2.6], [0, 6.5, -3.4]]) { await page.evaluate(v => { window.__fx = v; }, fx);
    await page.evaluate(([i, th]) => { const f = window.__fw, c = f.view.cam; for (let k = 0; k < i; k++) f.session.update(50); c.focus(+(window.__fx??-.8), 5.6, true); c.th = c.height = th; for (let k = 0; k < 12; k++) f.step(40, k > 8); }, [i, th]);
    await page.waitForTimeout(300); await page.screenshot({ path: `shots/${dir}/${th}_${fx}.jpg`, type: 'jpeg', quality: 88 }); console.log(th, await page.evaluate(() => { const r = window.__fw.view.renderer?.info?.render; return r ? r.triangles + ' ' + r.calls : ''; }));
  }
} finally { await close(); }
