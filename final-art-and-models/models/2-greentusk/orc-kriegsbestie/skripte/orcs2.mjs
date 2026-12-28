// node tools/orcs2.mjs OUT.jpg [zoom] : boar rider and war beast beside the new orc warrior, all four teams, in the arena
import { open } from './browser.mjs'; const [out, th = '15'] = process.argv.slice(2); const { page, close } = await open('index.html?roh', { w: 1600, h: 900 });
page.on?.('pageerror', e => console.log('ERR', e.message));
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  await page.evaluate(async ([th]) => { document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend', '<style>.eng{display:none!important}</style>'); const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th });
    for (const [t, team, x, z, r] of [['OR_WarBeast', 1, -4.4, .4, .5], ['OR_WarBeast', 3, 4.6, .6, 2.4], ['OR_BoarRider', 2, .2, 2.4, 3.7], ['OR_BoarRider', 0, -1.2, -3.6, .9], ['OR_BoarRider', 1, 3.2, -3.8, 5.4], ['OR_Warrior', 1, -.9, -.6, .4], ['OR_Warrior', 2, 1.1, -.4, 5.6]]) { const u = s.add(t, team, x, z); u.state = 'idle'; u.rot = u.yaw = u.dir = r; try { s.face(u, { x: x + Math.sin(r) * 5, z: z + Math.cos(r) * 5, y: 0 }); } catch (e) {} }
    const R = s.view.arena.render; s.view.arena.render = () => {}; for (let i = 0; i < 24; i++) s.step(.05); s.view.arena.render = R; s.step(.016); }, [+th]);
  await page.screenshot({ path: out, type: 'jpeg', quality: 92 }); console.log(out);
} finally { await close(); }
