// Prüft Darstellung ohne Bildvergleich: Auswahl, Rahmen, Leichen, LOD, Rechenzeit, Speicher. node tests/render/check.mjs [url]
import { open } from '../../tools/browser.mjs';
const b = await open(process.argv[2] || 'dev/crowd.html?still&q=low&n=288', { w: 1280, h: 720 }); let bad = 0; const ok = (n, c, x = '') => { console.log((c ? 'ok   ' : 'FEHL ') + n + ' ' + x); if (!c) bad++; };
try { await b.page.waitForFunction('window.ready', null, { timeout: 90000 });
  const r = await b.page.evaluate(() => { const o = {}; view.post.dynamic = false; for (let i = 0; i < 30; i++) step(.05, false); step(.02); step(.02);
    // Auswahl: Punkt auf dem Körper trifft diese Figur oder eine davor
    let hit = 0, n = 0, front = 0; view.crowd.recs.forEach(r => { if (!r.vis) return; const p = view.project(r.x, r.y + r.t.height * .55, r.z); if (p.x < 0 || p.y < 0 || p.x > 1280 || p.y > 720) return; n++; const k = view.pick(p.x, p.y).unitId; if (k === r.id) hit++; else if (k !== null && view.crowd.get(k).z > r.z - 2) front++; });
    o.pick = [hit, front, n]; const g = view.project(3, 0, 5), q = view.pick(g.x, g.y); o.ground = Math.hypot(q.x - 3, q.z - 5); const hh = view.project(60, 2.5, 60); view.cam.focus(60, 60, true); const h2 = view.project(60, 2.5, 60), q2 = view.pick(h2.x, h2.y); o.hill = Math.hypot(q2.x - 60, q2.z - 60); const bk = sim.barracks.find(b => b.team === 2 && b.slot % 3 === 0); const bp = view.project(bk.x, 5, bk.z); o.barracks = view.pick(bp.x, bp.y).barracksId === bk.id; view.cam.focus(0, 0, true);
    o.rect = view.unitsInRect(0, 0, 1280, 720).length; o.vis = [...view.crowd.recs.values()].filter(r => r.vis).length;
    const cpu = [], sub = []; for (let i = 0; i < 400; i++) { step(1 / 60, false); view.frame(Math.random(), 1 / 60, []); if (i >= 100) { cpu.push(view.stats.cpuLast); sub.push(view.stats.submit); } } cpu.sort((a, b) => a - b); sub.sort((a, b) => a - b); o.cpu = [cpu[150], cpu.reduce((a, b) => a + b) / 300, cpu[285]]; o.submit = sub[150];
    // reine Mengenrechnung + Speicher
    let t = performance.now(); const m0 = performance.memory?.usedJSHeapSize; for (let i = 0; i < 400; i++) view.crowd.update(sim, .5, .001, view.camera, 720, 0); o.crowd = (performance.now() - t) / 400; o.mem = m0 ? (performance.memory.usedJSHeapSize - m0) / 400 : -1;
    // Auflösung passt sich an
    const P = view.post; P.dynamic = true; const s0 = P.scale; for (let i = 0; i < 400; i++) P.adapt(25, 3); const s1 = P.scale; for (let i = 0; i < 4000; i++) P.adapt(16.6, 3); o.scale = [s0, s1, P.scale]; P.dynamic = false;
    // Tod -> Leiche -> weg
    const u = [...sim.units.values()][0]; sim.units.delete(u.id); view.frame(1, .016, [{ type: 'death', id: u.id, utype: u.type, team: u.team, slot: u.slot, kind: u.kind, x: u.x, z: u.z }]); const c0 = view.crowd.corpses.length; const rec = view.crowd.corpses.find(c => c.id === u.id); for (let i = 0; i < 120; i++) view.crowd.update(sim, 1, .1, view.camera, 720, 0); o.death = [!!rec, view.crowd.corpses.length]; o.units = view.crowd.stats; return o; });
  console.log(JSON.stringify(r)); ok('Treffer beim Anklicken', (r.pick[0] + r.pick[1]) / r.pick[2] > .97 && r.pick[0] / r.pick[2] > .6, r.pick.join('/')); ok('Bodenpunkt', r.ground < .05 && r.hill < .1); ok('Kaserne anklickbar', r.barracks);
  ok('Rahmen', r.rect > 0 && r.rect <= r.vis + 5); ok('Rechenzeit unter 4 ms', r.cpu[1] < 4, r.cpu.map(x => x.toFixed(2)).join(' / ') + ' ms (Median / Mittel / 95 %)'); ok('kaum Speichermüll', r.mem < 20000, (r.mem | 0) + ' Byte je Bild'); ok('Auflösung sinkt und steigt', r.scale[1] < r.scale[0] && r.scale[2] > r.scale[1], r.scale.map(x => x.toFixed(2)).join(' -> ')); ok('Leiche entsteht und vergeht', r.death[0] && r.death[1] === 0);
} finally { await b.close(); } process.exit(bad ? 1 : 0);
