// Große Zauber mitten in der echten Schlacht: Vorwarnung, Einschlag, Ausklang -> shots/vfx/u.jpg   node tools/fx/ultis.mjs [qualität] [ids]
import { open } from '../browser.mjs'; import fs from 'node:fs';
const q = process.argv[2] || 'high', ids = (process.argv[3] || 'HE_StormMage_R,HE_Warlord_R,HE_Captain_R,HE_Shaman_R').split(',');
const { page, close } = await open(`dev/crowd.html?real&still&q=${q}`, { w: 1280, h: 720 });
try { await page.waitForFunction('window.ready', { timeout: 240000 });
  const url = await page.evaluate(async ids => { const v = view.vfx, C = document.getElementById('c'), sh = document.createElement('canvas'), ts = [.8, .12, .3, .9]; sim.data.abilities.XX_Neu = { Q: { DisplayDE: 'Frostnova', Effect: 'Schaden im Kreis', Radius: 4, Range: 9 }, W: { DisplayDE: 'Mondlanze', Effect: 'Schaden in einer Linie', Radius: 2, Range: 9 }, E: { Effect: 'passiv' }, R: { DisplayDE: 'Seuche', Effect: 'Gift in einem Kreis', Radius: 6, Range: 0 } }; sh.width = 640 * 4; sh.height = 360 * ids.length; const g = sh.getContext('2d');
    for (let i = 0; i < 2100; i++) step(.05, false); const go = dt => { step(dt, false); for (const e of sim.events) v.handle(e, sim); v.update(sim, 1, 0, dt); };
    for (let r = 0; r < ids.length; r++) { let bx = 0, bz = 0, bn = -1; const U = [...sim.units.values()]; for (const a of U) { let n = 0; for (const b of U) if (Math.hypot(a.x - b.x, a.z - b.z) < 7) n++; if (n > bn) { bn = n; bx = a.x; bz = a.z; } }
      view.cam.focus(bx, bz, true); v.reset(); step(.016); const cut = ids[r].lastIndexOf('_'), hero = ids[r].slice(0, cut), key = ids[r].slice(cut + 1), a = sim.data.abilities[hero][key], team = r % 2; const caster = U.find(u => u.team === team) || U[0]; const R = +a.Radius || 3, L = +a.Range || 0, line = /Linie|Sturmlauf|Kegel/.test(a.Effect), x = line ? bx - L * .5 : bx, T = 1;
      const near = U.filter(u => Math.hypot(u.x - bx, u.z - bz) < Math.max(R, L * .5)).map(u => u.id), e = { id: caster.id, hero, key, x, z: bz, tx: line ? x + L : bx, tz: bz, dx: 1, dz: 0, radius: R, length: L, telegraph: T, targets: near };
      v.handle({ type: 'cast', ...e }, sim); let t = 0; for (let k = 0; k < 4; k++) { if (k === 1) { while (t < T) { go(.05); t += .05; } v.handle({ type: 'effect', ...e }, sim); t = 0; } while (t < ts[k] - .03) { go(.05); t += .05; if (k && hero === 'HE_StormMage' && key === 'R' && Math.abs(t % .8) < .04) v.handle({ type: 'effect', ...e, radius: 4.5, tx: bx + 3, tz: bz - 2, x: bx + 3, z: bz - 2 }, sim); } view.frame(1, .016, []); g.drawImage(C, k * 640, r * 360, 640, 360); }
    } return sh.toDataURL('image/jpeg', .9); }, ids);
  fs.writeFileSync('/root/fw/shots/vfx/u.jpg', Buffer.from(url.split(',')[1], 'base64'));
} finally { await close(); }
