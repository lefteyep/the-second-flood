// node tools/dunefarben.mjs <folder>: the five upright Dunefang in all four team colours, seen with the game camera
import { open } from './browser.mjs'; import fs from 'node:fs'; const dir = 'shots/' + (process.argv[2] || 'kampf'); fs.mkdirSync(dir, { recursive: true });
const { page: p, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 }); p.setDefaultTimeout(240000); p.on('pageerror', e => console.log('ERR', e.message.slice(0, 300)));
try {
  await p.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await p.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Dunefang', hero: 'HE_Hekka', teamSize: 1, team: 0, races: { 3: 'Human', 6: 'Human', 9: 'Human' } }).then(() => 1));
  console.log(await p.evaluate(async () => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend', '<style>.eng{display:none!important}</style>');
    const A = ['DF_HyenaWarrior', 'DF_WolfBlade', 'DF_HyenaWarrior', 'DF_WolfBlade', 'DF_HyenaWarrior', 'DF_TuskThrower', 'DF_SaltCaller', 'DF_TuskThrower']; for (const n of [...new Set(A), 'HE_Hekka', 'HU_Footman']) await f.view.crowd.loadType(n);
    for (let i = 0; i < 4; i++) f.step(50, false); for (const u of [...s.list]) s.kill(u, null, true); s.waveAt = s.siegeAt = 1e9; s.barracks.forEach(b => b.towerAt = 1e9); f.step(50, false); s.corpses.length = 0;
    const P = s.players.find(q => q && q.race === 'Dunefang'), E = s.players.find(q => q && q.team !== P.team), put = (u, x, z, dz) => { u.x = u.px = x; u.z = u.pz = z; u.dx = 0; u.dz = dz; return u; };
    const Q = [0, 1, 2, 3].map(t => s.players.find(q => q && q.team === t)), T = ['HE_Hekka', 'DF_HyenaWarrior', 'DF_WolfBlade', 'DF_TuskThrower', 'DF_SaltCaller'], out = [];
    Q.forEach((q, r) => T.forEach((n, i) => { if (!q) return; let u; if (n[0] === 'H') { q.heroAlive = false; q.hero = n; q.race = 'Dunefang'; u = s.spawnHero(q); } else u = s.addSoldier(q, n, 0, 0); put(u, (i - 2) * 2.3, 4.5 + r * 2.9, 1); u.speed = 0; u.range = 0; u.atkAt = 1e9; out.push(n + r); }));
    f.view.setSelection([]); return out.join(' '); }));
  let nr = 0; for (const [ms, h] of [[50, 15], [50, 9]]) {
    const r = await p.evaluate(([ms, h]) => { const f = window.__fw, c = f.view.cam; const a = f.view.arena, R = a.render; a.render = () => {}; for (let t = 0; t < ms; t += 50) f.step(50); a.render = R; c.min = 4; c.th = c.height = h; c.focus(0, 9, true); for (const u of f.sim.list) { u.state = 'idle'; u.target = null }; for (let i = 0; i < 2; i++) f.step(16, i > 0); return f.sim.list.map(u => u.type.slice(3) + ':' + Math.round(u.hp) + u.state[0]).join(' '); }, [ms, h]);
    console.log(nr, r); await p.screenshot({ path: `${dir}/${nr++}.jpg`, type: 'jpeg', quality: 90 }); }
} finally { await close(); }
