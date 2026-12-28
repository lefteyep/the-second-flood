// node tools/dunekampf.mjs <folder>: a real fight, Dunefang against Steelcrown footmen, seen with the game camera
import { open } from './browser.mjs'; import fs from 'node:fs'; const dir = 'shots/' + (process.argv[2] || 'kampf'); fs.mkdirSync(dir, { recursive: true });
const { page: p, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 }); p.setDefaultTimeout(240000); p.on('pageerror', e => console.log('ERR', e.message.slice(0, 300)));
try {
  await p.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await p.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Dunefang', hero: 'HE_Varga', teamSize: 1, team: 0, races: { 3: 'Human', 6: 'Human', 9: 'Human' } }).then(() => 1));
  console.log(await p.evaluate(async () => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend', '<style>.eng{display:none!important}</style>');
    const A = ['DF_HyenaWarrior', 'DF_WolfBlade', 'DF_HyenaWarrior', 'DF_WolfBlade', 'DF_HyenaWarrior', 'DF_TuskThrower', 'DF_SaltCaller', 'DF_TuskThrower']; for (const n of [...new Set(A), 'HE_Varga', 'HU_Footman']) await f.view.crowd.loadType(n);
    for (let i = 0; i < 4; i++) f.step(50, false); for (const u of [...s.list]) s.kill(u, null, true); s.waveAt = s.siegeAt = 1e9; s.barracks.forEach(b => b.towerAt = 1e9); f.step(50, false); s.corpses.length = 0;
    const P = s.players.find(q => q && q.race === 'Dunefang'), E = s.players.find(q => q && q.team !== P.team), put = (u, x, z, dz) => { u.x = u.px = x; u.z = u.pz = z; u.dx = 0; u.dz = dz; return u; };
    P.heroAlive = false; const H = put(s.spawnHero(P), 0, 9.5, -1); H.order = { k: 'hold', x: 0, z: 9.5 };
    // Dunefang look towards the camera, so faces and weapons can be judged
    A.forEach((n, i) => put(s.addSoldier(P, n, 0, 0), i < 5 ? (i - 2) * 2.1 + (i > 1 ? .8 : -.8) : (i - 6) * 2.6, i < 5 ? 9 : 5.5, 1)); for (let i = 0; i < 9; i++) put(s.addSoldier(E, 'HU_Footman', 0, 0), (i % 5 - 2) * 2, 13.5 + (i > 4) * 1.8, -1);
    f.view.setSelection([]); return P.race + ' gegen ' + E.race + ', ' + s.list.length + ' Figuren'; }));
  let nr = 0; const foto = async (n, ms, h, x = 0, z = 9.5) => { await p.evaluate(([ms, h, x, z]) => { const f = window.__fw, c = f.view.cam, a = f.view.arena, R = a.render; a.render = () => {}; for (let t = 0; t < ms; t += 50) f.step(50); a.render = R; c.min = 3; c.th = c.height = h; c.focus(x, z, true); for (let i = 0; i < 2; i++) { f.step(16, i > 0); c.th = c.height = h; } }, [ms, h, x, z]); await p.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 92 }); };
  for (const [n, ms, h] of [['0', 300, 14], ['1', 900, 6.5], ['2', 800, 10], ['3', 300, 7], ['4', 300, 7], ['5', 400, 7]]) { await foto(n, ms, h); console.log(n); }
} finally { await close(); }
