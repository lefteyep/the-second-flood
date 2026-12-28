import {open} from './browser.mjs'
const [,, out, w='1900', h='900'] = process.argv
const {page,close} = await open('dev/orcs.html?q=high',{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:90000});
await page.evaluate(()=>{ const H=Math.PI/2; view.bars='off'; add('HU_Footman',0,-4.2,.1,H-.2); add('OR_Ogre',2,-2.1,0,H+.1); add('OR_AxeThrower',2,0,0,H+.25); add('OR_Berserker',2,2.1,0,H+.1); add('OR_Warrior',1,4.3,0,H+.2); kamera(.1,-.75,9.6,30); step(6); }); await page.screenshot({path:out,type:'png',timeout:90000}); console.log('ok',out)
} finally{await close()}
