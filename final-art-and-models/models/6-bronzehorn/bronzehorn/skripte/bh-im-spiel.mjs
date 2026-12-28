import {open} from './browser.mjs'
const [,,out,dist='7',pitch='30']=process.argv; const {page,close}=await open('dev/bh.html?q=high',{w:1600,h:800}); try{ await page.waitForFunction('window.ready',null,{timeout:240000});
await page.evaluate(([d,p])=>{ const H=Math.PI/2; view.bars='off'; const W='BH_MaskWarrior',T='HE_Tarek',O='BH_OxRider',F='HU_Footman'; add(W,0,-3.6,0,H+.2); add(W,0,-2.3,0,-H+.4); add(T,0,-.7,0,H-.2); add(T,0,.9,0,-H+.5); add(O,0,3.2,0,H-.5); add(F,0,-4.8,0,H); kamera(-.3,-.2,+d,+p); step(6); },[dist,pitch]);
await page.screenshot({path:out,type:'jpeg',quality:92,timeout:90000}); console.log('ok'); } finally{await close()}
