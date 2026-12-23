import { open } from '/root/fw/tools/browser.mjs';
// node multi.mjs name url t w h  js1 js2 ...  -> name_0.png ...
const [,, name, url, t, w, h, ...js] = process.argv; const log=console.log; console.log=(...a)=>/404|ReadPixels/.test(a.join(' '))||log(...a);
const b = await open(url, { w: +w, h: +h });
try { await b.page.waitForFunction('window.ready', null, { timeout: 90000 });
 await b.page.evaluate(t => { view.post.dynamic = false; document.getElementById('i')&&(document.getElementById('i').style.display='none'); for (let i = 0; i < t * 20; i++) step(.05, false); step(.02); }, +t);
 for (let i = 0; i < js.length; i++) { log(i, JSON.stringify(await b.page.evaluate(async js => { const r = await (0, eval)('(async()=>{' + js + '})()'); if(!window.nostep) step(.016); return r; }, js[i]))); await b.page.screenshot({ path: `/root/fw/shots/render/${name}_${i}.png` }); }
} catch(e){log(e.message.slice(0,1500))} finally { await b.close(); }
