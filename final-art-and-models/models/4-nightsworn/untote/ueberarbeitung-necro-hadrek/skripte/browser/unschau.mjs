// node tools/unschau.mjs <UN_Necromancer|HE_GraveKing> <Ordner> [ansichten] : echte Figur in der Spielansicht, vier Teamfarben, ganze Szene mit Arena. Nur diese Figur und der Fusssoldat werden geladen (dev/crowd.html laedt sonst alle Voelker, zu gross fuer die Cloud)
import { open } from './browser.mjs'; import fs from 'node:fs'; const [typ = 'UN_Necromancer', out = '/tmp/schau', A = 'nah,spiel'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const { page, close } = await open('index.html?roh&ohnevorladen', { w: 1280, h: 800 }), t0 = Date.now(), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(0) + 's', ...a);
try {
  await page.evaluate(t => __fwStart({ manual: true, seed: 7, races: null, race: 'Undead', hero: t.startsWith('HE_') ? t : 'HE_GraveKing', teamSize: 1 }).then(() => 1), typ); log('gestartet');
  log('Platzhalter?', await page.evaluate(async t => { for (const n of [t, 'HU_Footman']) await __fw.view.crowd.loadType(n); return __fw.view.crowd.types?.get?.(t)?.dummy; }, typ));
  const V = { nah: [6.4, 0, 0], spiel: [13.5, 0, 0], film0: [6.4, 0, 0], film1: [6.4, 0, 12], film2: [6.4, 0, 12], angriff: [6.4, 1, 7], bild: [7.6, 0, 0] };
  for (const k of A.split(',')) { const [h, att, vor] = V[k]; const r = await page.evaluate(([typ, h, att, vor]) => { const f = __fw, v = f.view, s = f.sim, c = v.cam; document.getElementById('ui').style.display = 'none'; if (v.arena) v.arena.dynamic = false;
      if (!window.__da) { window.__da = []; const p0 = [...s.units.values()].find(u => u.kind === 'soldier') || [...s.units.values()][0]; s.units.clear(); s.tick = () => { s.events = []; }; for (const p of s.players) if (p) p.heroId = 0; let id = 9e5;
        const add = (type, team, x, z, a) => { const u = { ...p0, id: ++id, type, race: type.startsWith('HU') ? 'Human' : 'Undead', team, slot: team * 3, x, z: z + 6, px: x, pz: z + 6, dx: Math.sin(a), dz: Math.cos(a), state: 'idle', kind: 'soldier', hp: 400, maxHp: 400, buffs: [], attackSeq: 0 }; s.units.set(u.id, u); window.__da.push(u); };
        for (let t = 0; t < 4; t++) add(typ, t, (t - 1.5) * 2.05, 0, [.5, .1, -.2, -.6][t]); add(typ, 0, -1.6, 2.8, Math.PI - .4); add('HU_Footman', 0, .3, 2.6, .1); add(typ, 1, 2.1, 2.8, Math.PI / 2); }
      if (att) window.__da.forEach(u => { u.state = 'attack'; u.attackInterval = 1.6; u.attackHit = .6; u.attackSeq++; });
      c.focus(...(h === 7.6 ? [.2, 5.3] : [.2, 6.6]), true); if (h === 7.6) window.__da.slice(4).forEach(u => s.units.delete(u.id)); c.th = c.height = h; c.x = c.tx; c.z = c.tz; for (let i = 0; i < 6 + vor; i++) f.step(60, i > 4 + vor); v.crowd.recs.forEach(r => { r.age = 1; }); for (let i = 0; i < 3; i++) f.step(16, i > 0); return [v.stats.calls, v.stats.tris, v.stats.units, c.height]; }, [typ, h, att, vor]);
    await page.screenshot({ path: `${out}/${typ}_${k}.jpg`, type: 'jpeg', quality: 93 }); log(k, JSON.stringify(r)); }
} finally { await close(); }
