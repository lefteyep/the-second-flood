// node tools/blender/buildings/shots.mjs <szene> ... -> shots/buildings/<szene>.png   (Szenen unten)
import { open } from '../../browser.mjs';
const S = {
  human: { list: [{ race: 'Human', tier: 0, x: -13 }, { race: 'Human', tier: 2, x: 0 }, { race: 'Human', tier: 4, x: 14 }], shot: { d: 42, z: 1 } },
  orc: { list: [{ race: 'Orc', tier: 0, x: -13, team: 1 }, { race: 'Orc', tier: 2, x: 0, team: 1 }, { race: 'Orc', tier: 4, x: 14, team: 1 }], shot: { d: 42, z: 1 } },
  back: { list: [{ race: 'Human', tier: 4, x: 54, z: 68, team: 2 }, { race: 'Orc', tier: 4, x: 68, z: 54, team: 2 }, { race: 'Human', tier: 2, x: 68, z: 68, team: 2 }], shot: { d: 42, x: 62, z: 62 } },
  schaden: { list: [{ race: 'Human', tier: 4, x: -7, hp: 50 }, { race: 'Orc', tier: 4, x: 8, hp: 20, team: 1 }], shot: { d: 35, z: 1, dt: .1, steps: 40 } },
  ruine: { list: [{ race: 'Human', tier: 4, x: -7, alive: false }, { race: 'Orc', tier: 4, x: 7, alive: false }], shot: { d: 35, z: 1, dt: .1, steps: 30 } },
  schild: { list: [{ race: 'Human', tier: 2, x: -7, invulnerable: true, team: 3 }, { race: 'Orc', tier: 2, x: 7, invulnerable: true, team: 2 }], shot: { d: 35, z: 1, dt: .1, steps: 5 } },
};
for (const r of ['Human', 'Orc']) for (const t of [0, 2, 4]) S[`nah_${r}_${t / 2 + 1}`] = { list: [{ race: r, tier: t, team: r === 'Orc' ? 1 : 0 }], shot: { d: [21, 26, 31][t / 2], pitch: 38, yaw: 28, y: [2, 3, 4][t / 2] } };
const names = process.argv.slice(2); const { page, close } = await open('dev/buildings.html', { w: 1280, h: 720 });
try {
  await page.waitForFunction('window.ready', null, { timeout: 170000 });
  for (const n of names) {
    if (n === 'ablauf') {                                                      // Ausbau und Einsturz als Bildfolge
      for (const [k, tier, die] of [['ausbau', 4, 0], ['einsturz', 4, 1]]) { await page.evaluate(([die]) => { set([{ race: 'Human', tier: die ? 4 : 2, x: -7 }, { race: 'Orc', tier: die ? 4 : 2, x: 7, team: 1 }]); shot({ d: 35 }); for (const b of sim.barracks) if (die) { b.alive = false; b.hp = 0; } else b.tier = 4; }, [die]);
        for (let i = 0; i < 4; i++) { await page.evaluate(d => shot(d), { d: 35, dt: .05, steps: die ? [6, 9, 11, 20][i] : [4, 5, 5, 8][i] }); await page.screenshot({ path: `shots/buildings/${k}${i}.png` }); } } continue; }
    const s = S[n]; const r = await page.evaluate(s => { set(s.list.map(o => ({ x: 0, z: 0, ...o }))); return shot({ dt: .05, steps: 3, ...s.shot }); }, s); await page.screenshot({ path: `shots/buildings/${n}.png` }); console.log(n, JSON.stringify(r));
  }
} finally { await close(); }
