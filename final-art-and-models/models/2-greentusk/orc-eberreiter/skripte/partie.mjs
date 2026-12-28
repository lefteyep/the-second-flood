// node tools/partie.mjs ROOT OUT [seed]: a real match, orcs with boar riders and war beasts against humans, elves and orcs, computer plays all; strips of walking, hitting and falling seen in the running game
import { game } from './lib.mjs'; import fs from 'node:fs'; const [root, out, seed = 7, wants = 'walk:OR_BoarRider,walk:OR_WarBeast,attack:OR_BoarRider,attack:OR_WarBeast,death:OR_BoarRider,death:OR_WarBeast,far:OR_BoarRider'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const { page, close } = await game(root, { w: 960, h: 600, t: .1, opts: { race: 'Orc', team: 0, teamSize: 1, seed: +seed, races: { 0: 'Orc', 3: 'Human', 6: 'Orc', 9: 'Elf' } } });
const T0 = Date.now(), W = wants.split(',').map(s => s.split(':')); const say = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(0) + 's', ...a);
try {
  await page.evaluate(() => { document.getElementById('ui') && (document.getElementById('ui').style.display = 'none'); const f = __fw; f.view.film(null); f.view.film = () => {}; const lk = window.look; window.look = (d, x, z) => { lk(d, x, z); f.view.cam.trauma = 0; }; window.near = u => [...f.sim.units.values()].filter(q => q.team !== u.team && (q.x - u.x) ** 2 + (q.z - u.z) ** 2 < 36).length;
    window.tick = draw => { for (const p of f.sim.players) if (p) { if (!p.ai) p.ai = 'normal'; if (p.race === 'Orc') { p.tier = p.slot === 0 ? 5 : 3; } } f.sim.siegeAt = Math.min(f.sim.siegeAt, f.sim.time + 6); f.step(40, draw); };
    window.pick = (k, t) => { const L = [...f.sim.units.values()].filter(u => u.type === t && u.hp > 0); const s = L.filter(u => k === 'attack' ? u.state === 'attack' && near(u) > 0 : k === 'walk' || k === 'far' ? u.state !== 'attack' && u.state !== 'stun' && Math.hypot(u.x - u.px, u.z - u.pz) > .03 : u.hp < u.maxHp * .35); return s.sort((a, b) => a.hp - b.hp)[0]; };
    f.view.arena.raw || 0; });
  let units = await page.evaluate(() => __fw.sim.data.race.Orc.units); say('orc units', units);
  // run without drawing until both are about
  for (const [k, t] of W) {
    let hit = null, n = 0; while (!hit && n++ < 60 && Date.now() - T0 < 500000) hit = await page.evaluate(([k, t]) => { const f = __fw; for (let i = 0; i < 40; i++) { tick(false); if (f.sim.over) return { over: true }; const u = pick(k, t); if (u && f.sim.time > 8) return { id: u.id, time: f.sim.time, state: u.state, hp: u.hp / u.maxHp }; } return null; }, [k, t]);
    if (!hit || hit.over) { say(k, t, 'not seen', JSON.stringify(hit)); continue; } say(k, t, JSON.stringify(hit));
    const fr = await page.evaluate(([k, t, id]) => { const f = __fw, R = []; let pos = null, dead = 0; const step = k === 'walk' ? 3 : 5; const u0 = f.sim.units.get(id); pos = { x: u0.x, z: u0.z };
      for (let i = 0, g = 0; i < 8 && g < 500; g++) { const u = f.sim.units.get(id); if (u && u.hp > 0) pos = { x: u.x, z: u.z }; else dead++; if (k === 'death' && !dead) { tick(false); continue; } look(k === 'far' ? 34 : t === 'OR_WarBeast' ? 12 : 8.5, pos.x, pos.z); if (k === 'death') for (let j = 0; j < 4; j++) tick(false); else for (let j = 0; j < step - 1; j++) tick(false); look(k === 'far' ? 34 : t === 'OR_WarBeast' ? 12 : 8.5, pos.x, pos.z); tick(true); R.push(f.view.renderer.domElement.toDataURL('image/jpeg', .85)); i++; } return R; }, [k, t, hit.id]);
    fr.forEach((s, i) => fs.writeFileSync(`${out}/${k}-${t}-${i}.jpg`, Buffer.from(s.split(',')[1], 'base64'))); say(' frames', fr.length);
  }
} finally { await close(); }
