// node tools/blender/kit/sheet.mjs HU_Footman [team 0..3]   -> shots/kit/NAME_3d.jpg (views), _3dtop.jpg (close-up), _3danim.jpg (clips), _3dgame.jpg (game camera, LOD0 + LOD1)
// The exported GLB in three.js with the light of the game: this is the picture that counts.
import { open } from '../../browser.mjs'; import fs from 'node:fs';
const [u, team = '0', only] = process.argv.slice(2), nm = u.split('/').pop(), out = `${import.meta.dirname}/../../../shots/kit/`, { page, close } = await open('dev/kit.html', { w: 800, h: 600 });
try {
  await page.waitForFunction('window.ready'); const inf = await page.evaluate(([u, t]) => load(u, t), [u, +team]); console.log(JSON.stringify(inf));
  const save = async (n, cells, cols) => { if (only && !only.split(',').includes(n)) return; const d = await page.evaluate(([c, k]) => sheet(c, k), [cells, cols]); fs.writeFileSync(out + nm + '_3d' + n + '.jpg', Buffer.from(d.split(',')[1], 'base64')); };
  const H = inf.info.height, wide = H > 2.6 ? 1.35 : 1;
  await save('', [0, 35, 90, 180].map(yaw => ({ yaw, w: 480, h: 760, span: H * 1.22 * wide })), 4);
  await save('top', [-15, 40, 180].map(yaw => ({ yaw, w: 620, h: 760, target: .79, span: H * .52 })), 3);
  await save('low', [-15, 40, 180].map(yaw => ({ yaw, w: 620, h: 760, target: .27, span: H * .60 })), 3);
  const an = []; for (const c of inf.clips) for (const t of c === 'attack' ? [0, .2, .3, .4, .5, .66, .85] : c === 'idle' || c === 'walk' ? [0, 1, 2, 3, 4, 5, 6].map(i => i / 7) : [0, .15, .3, .45, .6, .8, 1]) an.push({ clip: c, t, yaw: c === 'walk' ? 70 : 35, w: 260, h: 280, span: H * 1.75 * wide, target: .5, pitch: -14 });
  await save('anim', an, 7);
  await save('game', [0, 1].flatMap(lod => [0, 60, 130, 200, 270, 330].map(yaw => ({ yaw, lod, clip: 'idle', w: 230, h: 210, px: 100, pitch: -56, target: .45 }))), 6);
} finally { await close(); }
