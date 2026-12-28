// node tools/hieb.mjs OUTDIR TYPE CLIP zoom : waits until the animal picks one certain blow and films it
import { open } from './browser.mjs'; const [out, T, clip, th = '11'] = process.argv.slice(2); const { page, close } = await open('index.html?roh', { w: 960, h: 600 });
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  console.log(await page.evaluate(async ([T, clip, th]) => { document.getElementById('ui').style.display = 'none'; const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th }); window.draw = on => { const v = s.view.arena; v.__r ??= v.render; v.render = on ? v.__r : () => {}; }; window.a = s.add(T, 1, -1.6, 0); window.b = s.add('OR_Warrior', 2, 2.2, 0); a.state = b.state = 'attack'; s.face(a, b); s.face(b, a); draw(false); for (let i = 0; i < 10; i++) s.step(.05);
    const seen = []; for (let n = 0; n < 30; n++) { s.schlag(a, b, .01); for (let i = 0; i < 3; i++) s.step(.04); const r = s.view.crowd.recs.get(a.id), k = r?.a?.name; seen.push(k); if (k === clip) return 'found ' + seen; for (let i = 0; i < 95; i++) s.step(.04); } return 'not found ' + seen; }, [T, clip, +th]));
  for (let i = 0; i < 8; i++) { await page.evaluate(() => { draw(false); for (let j = 0; j < 5; j++) { if (j === 4) draw(true); s.step(.05); } }); await page.screenshot({ path: `${out}/hieb-${T}-${i}.jpg`, type: 'jpeg', quality: 88 }); }
} finally { await close(); }
