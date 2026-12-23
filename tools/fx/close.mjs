// node tools/fx/close.mjs id:zeit[,..] [abstand]   einzelne Nahbilder nebeneinander -> shots/vfx/close.jpg
import { open } from '../browser.mjs'; import fs from 'node:fs';
const { page, close } = await open('dev/vfx.html?w=960&h=600', { w: 960, h: 600 }); try { await page.waitForFunction('window.ready'); const L = process.argv[2].split(','), d = +(process.argv[3] || 15);
  const u = await page.evaluate(async ([L, d, foe]) => { const o = document.createElement('canvas'); o.width = 1920; o.height = 600 * Math.ceil(L.length / 2); const x = o.getContext('2d'); for (let i = 0; i < L.length; i++) { const [id, t] = L[i].split(':'); cam(0, 4, d); const im = new Image(); im.src = strip(id, [+t], { cols: 1, cw: 960, ch: 600, foe }); await im.decode(); x.drawImage(im, (i % 2) * 960, (i >> 1) * 600); } return o.toDataURL('image/jpeg', .92); }, [L, d, process.argv.includes('foe')]);
  fs.writeFileSync('shots/vfx/close.jpg', Buffer.from(u.split(',')[1], 'base64')); } finally { await close(); }
