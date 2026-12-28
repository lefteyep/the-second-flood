// node tools/rudel.mjs OUT.jpg : wolves, hyenas and mastodon of one race in the real arena (stand-ins for three unit files of a local copy)
import { open } from './browser.mjs'; const [out, th = '17'] = process.argv.slice(2); const { page, close } = await open('index.html?roh', { w: 1600, h: 900 });
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  await page.evaluate(async th => { document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend', '<style>.eng{display:none!important}</style>'); const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th }); window.L = [];
    const W = 'HU_Knight', H = 'OR_BoarRider', M = 'OR_WarBeast'; for (const [t, team, x, z] of [[M, 3, -4.2, -1.2], [W, 3, -.6, 1.7], [W, 3, -1.6, 3.6], [H, 3, -.4, -2.8], [H, 3, -1.4, -4.8], ['OR_Warrior', 1, 2.0, 1.6], ['OR_Warrior', 1, 1.0, 3.7], ['OR_Warrior', 1, 2.0, -2.8], ['OR_Warrior', 1, 1.2, -4.8], ['OR_Warrior', 1, 3.2, -.6]]) { const u = s.add(t, team, x, z); u.state = 'idle'; L.push(u); }
    const o = { x: 0, z: 0 }; [[0, 9], [1, 5], [2, 6], [3, 7], [4, 8]].forEach(([a, b]) => { s.face(L[a], L[b]); s.face(L[b], L[a]); }); const R = s.view.arena.render; s.view.arena.render = () => {}; for (let i = 0; i < 24; i++) s.step(.05); [[0, 9], [1, 5], [3, 7], [4, 8]].forEach(([a, b], i) => s.schlag(L[a], L[b], i * .09, {})); for (let t = 0; t < 480; t += 16) s.step(.016); s.view.arena.render = R; s.step(.016); }, +th);
  await page.screenshot({ path: out, type: 'jpeg', quality: 92 }); console.log(out);
} finally { await close(); }
