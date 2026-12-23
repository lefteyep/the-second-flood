// Arena in der echten Ansicht mit Truppen: node tools/world/echt.mjs
import { open } from '../browser.mjs';
const b = await open('dev/crowd.html?still&real&pre=75', { w: 1600, h: 900 }); await b.page.waitForFunction(() => window.ready, null, { timeout: 400000 });
for (const [n, x, z, h] of [['e_mitte', 0, 2, 32], ['e_ecke', -56, -54, 36], ['e_feld', 30, 30, 30]]) { const r = await b.page.evaluate(([x, z, h]) => { view.post.dynamic = false; view.cam.th = h; view.cam.height = h; view.cam.focus(x, z, true); step(.05); step(.05); step(.02); return { ...view.stats }; }, [x, z, h]); await b.page.screenshot({ path: `/root/fw/shots/world/${n}.png` }); console.log(n, JSON.stringify(r)); }
await b.close();
