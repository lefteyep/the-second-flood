import {open} from './browser.mjs'
const out=process.argv[2]; const {page,close}=await open('dev/orcs.html?q=high',{w:1600,h:800}); try{ await page.waitForFunction('window.ready',null,{timeout:120000});
await page.evaluate(()=>{ const F='HU_Footman',X='HU_Crossbow',H=Math.PI/2; view.bars='off'; add(X,0,-2.9,0,H+.35); add(X,0,-1.6,0,H-.5,'attack'); add(X,0,.1,0,-H+.5); add(F,0,1.7,0,H-.3); add(F,0,3.3,0,-H+.4); kamera(.1,-.3,6.0,30); step(6); });
await page.screenshot({path:out,type:'jpeg',quality:93,timeout:90000}); console.log('ok'); } finally{await close()}
