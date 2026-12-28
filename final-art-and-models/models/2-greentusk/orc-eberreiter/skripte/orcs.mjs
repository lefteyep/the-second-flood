// node tools/orcs.mjs OUT.jpg [zoom] TYPE... : orc animals of four teams in the arena, seen from front, side and back
import { open } from './browser.mjs'; const [out, th = '17', T = 'OR_BoarRider'] = process.argv.slice(2); const { page, close } = await open('index.html?roh', { w: 1600, h: 900 });
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  await page.evaluate(async ([th, T]) => { document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend', '<style>.eng{display:none!important}</style>'); const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th }); const L = [];
    const k = T == 'OR_WarBeast' ? 1.45 : 1; for (const [t, team, x, z, r] of [[T, 1, -3.6 * k, 1.2, .6], [T, 2, 0, 1.6 * k, 3.6], [T, 3, 3.6 * k, 1.2, 2.6], [T, 0, -2 * k, -3.2 * k, 1.6], [T, 2, 2.2 * k, -3.2 * k, 5.2], ['OR_Warrior', 1, -.1, -1.2, .4], ['OR_Warrior', 2, 1.4, -1.0, 3.4]]) { const u = s.add(t, team, x, z); u.state = 'idle'; u.rot = u.yaw = u.dir = r; const f = { x: x + Math.sin(r) * 5, z: z + Math.cos(r) * 5, y: 0 }; try { s.face(u, f); } catch (e) {} L.push(u); }
    const R = s.view.arena.render; s.view.arena.render = () => {}; for (let i = 0; i < 24; i++) s.step(.05); s.view.arena.render = R; s.step(.016); }, [+th, T]);
  await page.screenshot({ path: out, type: 'jpeg', quality: 92 }); console.log(out);
} finally { await close(); }
