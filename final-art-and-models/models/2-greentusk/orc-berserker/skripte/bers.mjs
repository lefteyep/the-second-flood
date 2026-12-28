// node tools/bers.mjs OUTDIR mode... : berserker in the real game light. vier = four teams from in front, hinten, nah, paar
import {open} from './browser.mjs'; import fs from 'fs'; const [,,D,...M]=process.argv; fs.mkdirSync(D,{recursive:true}); const E=[]; const {page,close}=await open('dev/orcs.html?q=high&roh',{w:1600,h:900}); page.on('pageerror',e=>E.push(String(e))); try{ await page.waitForFunction('window.ready',null,{timeout:90000});
for(const m of M){ await page.evaluate(m=>{ const H=Math.PI/2,T='OR_Berserker'; view.bars='off'; if(window.leer) leer();
 if(m==='vier'){ [0,1,2,3].forEach(t=>add(T,t,-4.2+t*2.8,0,H+.1,window.__clip)); kamera(0,-1.2,13,26); }
 if(m==='hinten'){ [0,1,2,3].forEach(t=>add(T,t,-4.2+t*2.8,0,-H+.25,window.__clip)); kamera(0,-1.,13,26); }
 if(m==='nah'){ add(T,0,-1.3,0,H+.35); add(T,1,1.5,0,H-.7); kamera(0,-.9,6.5,26); }
 if(m==='kampf'){ const B=[[-2.2,0],[.2,.7],[2.6,-.1],[-.9,-2.3],[1.7,-2.5]]; B.forEach(([x,z],i)=>add(T,0,x,z,.15+i*.12,i%4===3?'idle':'attack')); [[-.6,.5],[1.75,1.],[4.1,.2],[.6,-2.],[3.2,-2.3]].forEach(([x,z],i)=>add('HU_Footman',1,x,z,Math.PI-.1*i,'attack')); add('OR_Warrior',0,-3.6,-1.9,.2,'attack'); kamera(.6,-1.6,11); }
 if(m==='paar'){ add('OR_Warrior',0,-3.2,0,H); add(T,0,-.6,0,H); add('OR_AxeThrower',0,1.9,0,H); add('HU_Footman',1,4,0,H); kamera(.3,-1.,12,26); }
 step(m==='kampf'?9:6); },m); await page.screenshot({path:D+'/'+m+'.jpg',type:'jpeg',quality:92,timeout:90000}); console.log(m,'errors',E.length,E.slice(0,2)); if(M.length>1) break; } } finally{await close()}
