import {open} from './browser.mjs'
const [,,out,dist='7',pitch='30']=process.argv; const {page,close}=await open('dev/bh2.html?q=high',{w:1800,h:900}); try{ await page.waitForFunction('window.ready',null,{timeout:240000});
await page.evaluate(([d,p])=>{ const H=Math.PI/2; view.bars='off'; const F='HU_Footman'; for(const [n,x,z,f] of [['BH_MaskWarrior',-3,1.6,.2],['BH_HornArcher',-1.5,1.7,-.25],['BH_Axeman',0,1.8,.1],['BH_AmberCaller',1.5,1.7,-.1],['HU_Footman',2.9,1.6,0],['BH_OxRider',-3.2,-2.2,.5],['HE_Tarek',0,-1.2,.1],['HE_Nara',3.1,-2.2,-.5]]) add(n,0,x,z,H+f); kamera(.2,-1.6,+d,+p); step(6); },[dist,pitch]);
await page.screenshot({path:out,type:'jpeg',quality:92,timeout:90000}); console.log('ok'); } finally{await close()}
