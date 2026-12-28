// node krabbe.mjs OUT.png MODE w h
import {open} from './browser.mjs'; import fs from 'fs'
const [,, out, mode='spiel', w='1600', h='900'] = process.argv
const {page,close} = await open('dev/krabbe.html?q=high',{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:170000});
await page.evaluate(m=>{ const F='HU_Footman', O='OR_Warrior', K='OR_WarBeast', H=Math.PI/2; view.bars='off';
 if(m==='spiel'){ add(K,0,-3.4,0,H+.2); add(K,1,4.2,-.4,H-.5,'attack'); for(let i=0;i<5;i++){ add(F,0,-6.2+i*1.3,4.4,H); add(O,1,1.6+i*1.4,4.2,H);} kamera(0,1.2,19); }
 else { add(K,+(m.split(',')[1]||0),0,0,H+ +(m.split(',')[2]||.35),m.split(',')[3]||'idle'); add(F,0,-1.7,.3,H); add(O,1,1.8,.3,H); kamera(0,-.1,+(m.split(',')[6]||6),+(m.split(',')[4]||50)); }
 const cl=m.split(',')[3]; const n=+(m.split(',')[5]||6); if(cl&&!['idle','attack'].includes(cl)&&m!=='spiel'){ step(4); const ok=view.crowd.react(1,cl); step(n); const r=view.crowd.get(1); return [ok,r?.a?.name,r?.tt??r?.time]; } step(n); return 'grund'; },mode).then(x=>console.log(JSON.stringify(x)));
await page.screenshot({path:out,type:'png',timeout:90000}); console.log('ok',out)
} finally{await close()}
