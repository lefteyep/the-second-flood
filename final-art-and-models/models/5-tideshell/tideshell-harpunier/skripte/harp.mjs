// node tide.mjs OUT.png MODE w h
import {open} from './browser.mjs'
const [,, out, mode='spiel', w='1920', h='1080'] = process.argv
const {page,close} = await open('dev/orcs.html?q=high',{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:90000});
await page.evaluate(m=>{ const F='HU_Footman', O='OR_Warrior', T='OR_AxeThrower', H=Math.PI/2; view.bars='off';
 if(m==='spiel'){ [0,1,2,3].forEach(t=>{ const x=-6.4+t*4.1; add(F,t,x,2.2,H-.2); add(T,t,x+1.35,2.2,H+.1); add(O,t,x+2.7,2.1,H+.1); add(T,t,x-.1,-1.6,H+.6,'attack'); add(T,t,x+1.9,-1.7,H-.7); }); kamera(0,.2,19); }
 else if(m==='nah'){ [0,1,2,3].forEach(t=>add(T,t,-3.45+t*2.3,0,H+.1+(t%2?.5:-.4))); kamera(0,-1.2,11,26); }
 else if(m==='paar'){ add(F,0,-2.1,.1,H-.2); add(T,2,0,0,H+.15); add(O,1,2.0,0,H+.2); kamera(.1,-.75,7.2,26); }
 else if(m==='solo'){ add(T,0,-.8,0,H+.35); add(T,0,1.0,0,-H+.5); kamera(.1,-.75,5,24); }
 step(6); },mode); await page.screenshot({path:out,type:'png',timeout:90000}); console.log('ok',out)
} finally{await close()}
