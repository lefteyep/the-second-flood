// node tools/fx/strip.mjs id[,id..] | alle     Bildstreifen je Fähigkeit nach shots/vfx/<id>.jpg
import { open } from '../browser.mjs'; import fs from 'node:fs';
const T = { HE_Captain_R: [.2, .45, .6, .8, 1.05, 1.5], HE_StormMage_R: [.35, .64, .74, 1.0, 2.25, 3.9], HE_WarPriest_R: [.3, .55, .8, 1.6, 3.4, 4.7], HE_BladeDancer_R: [.25, .45, .72, 1.2, 1.7, 2.6], HE_Shaman_R: [.35, .64, .85, 1.8, 4.5, 6.9], HE_Warlord_R: [.3, .56, .68, .85, 1.3, 2.6] };
const TE = { }; const ids = process.argv[2] === 'alle' ? ['HE_Captain', 'HE_StormMage', 'HE_WarPriest', 'HE_Warlord', 'HE_BladeDancer', 'HE_Shaman'].flatMap(h => ['Q', 'W', 'R'].map(k => h + '_' + k)) : process.argv[2].split(',');
const { page, close } = await open('dev/vfx.html?w=960&h=600', { w: 960, h: 600 }); try { await page.waitForFunction('window.ready', null, { timeout: 120000 });
  for (const id of ids) { const foe = process.argv.includes('foe'), tel = +(await page.evaluate(i => { const c = i.lastIndexOf('_'); return sim.data.abilities[i.slice(0, c)][i.slice(c + 1)].Telegraph; }, id)); const times = T[id] || [tel * .7, tel + .04, tel + .10, tel + .22, tel + .42, tel + .85];
    const u = await page.evaluate(([i, t, f]) => strip(i, t, { foe: f }), [id, times, foe]); fs.writeFileSync(`shots/vfx/${id}${foe ? '_foe' : ''}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log(id); } } finally { await close(); }
