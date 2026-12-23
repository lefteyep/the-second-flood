// node tests/render/shot.mjs <name> [--q=high] [--w=1280 --h=720] [--t=3] [--url=dev/crowd.html?still] [--eval=js]
import { open } from '../../tools/browser.mjs';
const a = process.argv.slice(2), o = Object.fromEntries(a.filter(x => x.startsWith('--')).map(x => { const i = x.indexOf('='); return [x.slice(2, i), x.slice(i + 1)]; })), name = a[0];
const b = await open(o.url || `dev/crowd.html?still&q=${o.q || 'high'}&n=${o.n || 288}${o.standins ? '&standins' : ''}`, { w: +(o.w || 1280), h: +(o.h || 720) });
try { await b.page.waitForFunction('window.ready', null, { timeout: 90000 });
  console.log(JSON.stringify(await b.page.evaluate(async ([t, js]) => { view.post.dynamic = false; for (let i = 0; i < t * 20; i++) step(.05, false); step(.02); let r; if (js) r = await (0, eval)('(async()=>{' + js + '})()'); step(.016); return { r, s: view.stats, c: view.crowd.stats, missing: view.crowd.missing.length }; }, [+(o.t || 2), o.eval || ''])));
  await b.page.screenshot({ path: `/root/fw/shots/render/${name}.png` });
} finally { await b.close(); }
