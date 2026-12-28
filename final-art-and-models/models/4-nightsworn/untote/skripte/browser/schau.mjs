import { open } from './browser.mjs'; import fs from 'node:fs';
const [T_ = 'UN_GraveGuard', out = 'shots/waechter', q = 'high'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const typen = T_.split(',');
const { page, close } = await open(`dev/waechter.html?still&roh&n=1&only=${T_}&q=${q}`, { w: 1280, h: 720 });
try { await page.waitForFunction('window.ready', null, { timeout: 90000 }); const T0=Date.now();console.log('bereit');
  const S = process.env.NUR ? Object.fromEntries(process.env.NUR.split(',').map(k => [k, { teams: [6.2, 0, -10.4], schlacht: [13.5, 0, -12], aktion: [8.6, 0, -11] }[k]])) : { teams: [6.2, 0, -10.4], schlacht: [13.5, 0, -12] };
  for (const typ of typen) for (const [k, [h, fx, fz]] of Object.entries(S)) { const n = k, ziel = `${out}/${typ}_${k}.jpg`;
    console.log('los',Date.now()-T0);const r = await page.evaluate(async ([typ, n, h, fx, fz]) => {
      const u0 = [...sim.units.values()]; const proto = u0.find(u => u.kind === 'soldier') || u0[0]; sim.units.clear(); sim.tick = () => { sim.events = []; }; for (const p of sim.players) p.heroId = 0; let id = 5000 + Math.random() * 1e5 | 0;
      const add = (type, team, x, z, a, state = 'idle') => { const race = type[0] === 'U' || type.startsWith('HE_') ? 'Undead' : type[0] === 'H' ? 'Human' : 'Orc'; sim.units.set(++id, { ...proto, id, type, race, team, slot: team * 3, x, z, px: x, pz: z, dx: Math.sin(a), dz: Math.cos(a), state, kind: 'soldier', hp: 400, maxHp: 400, buffs: [], attackSeq: 0 }); };
      if (n === 'schlacht') { for (let t = 0; t < 4; t++) for (let i = 0; i < 6; i++) add(typ, t, (t - 1.5) * 5.2 + (i % 3 - 1) * 1.45, ((i / 3 | 0) - 1) * 1.6, [.5, -.4, .2, -.7][t] + (i % 3) * .1, i > 2 ? 'move' : 'idle'); }
      else if (n === 'aktion') { for (let i = 0; i < 6; i++) { add(typ, 0, (i - 2.5) * 2.2, 1.6, .2); add(typ, 1, (i - 2.5) * 2.2, -1.6, .2, 'move'); } }
      else { for (let t = 0; t < 4; t++) add(typ, t, (t - 1.5) * 1.7, 0, [.6, .1, -.2, -.7][t]); add('HU_Footman', 0, -1.7, 2.4, .3); add(typ, 0, 0, 2.4, Math.PI - .5); add('OR_Warrior', 1, 1.9, 2.4, -.3); }
      for (const u of sim.units.values()) { u.z -= n === 'schlacht' ? 12 : 11; u.pz = u.z; } const c = view.cam; c.focus(fx, fz, true); c.th = c.height = h; if (view.arena) view.arena.dynamic = false; for (let i = 0; i < 12; i++) step(.1, false); step(.016, true); view.crowd.recs.forEach(r => { r.age = 1; }); for (let i = 0; i < 4; i++) step(.03, true);
      if (n === 'aktion') { const L = [...sim.units.values()], A = L.filter(u => u.team === 0), G = L.filter(u => u.team === 1); for (let k = 0; k < 14; k++) { A.forEach((u, i) => { u.state = 'attack'; u.attackInterval = 1.5; u.attackHit = .6; if (k === 13 - 2 * (i + 1) + 1) u.attackSeq++; }); G.forEach((u, i) => { u.px = u.x; u.pz = u.z; u.x += u.dx * .12 * (.6 + i * .1); u.z += u.dz * .12 * (.6 + i * .1); }); step(.1, k > 10); } }
      return JSON.stringify([c.height, view.camera?.fov, view.stats.tris, view.stats.units, view.stats.scale]); }, [typ, n, h, fx, fz]);
    console.log('gerechnet',Date.now()-T0);await page.screenshot({ path: ziel, type: 'jpeg', quality: 92 }); console.log(n, r, Date.now()-T0); }
} finally { await close(); }
