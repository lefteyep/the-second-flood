import { open } from '/root/src3/tools/browser.mjs'; import fs from 'node:fs'; const O='/root/anim/film/schau'; fs.rmSync(O,{recursive:true,force:true}); fs.mkdirSync(O,{recursive:true});
const {page,close}=await open('dev/blatt3.html',{w:1280,h:720}); await page.waitForFunction('window.ready'); const J=JSON.parse(fs.readFileSync('/root/anim/orc/out/orc.json')).clips; let k=0;
for(const [n,y,rep] of [['idle2',-35,1],['run2',-60,4],['ready2',-40,.6],['attack',-55,1],['attack2',-40,1],['attack6',-50,1],['victory',-25,1],['death3',-50,1]]){ const c=J.find(c=>c.name===n), N=Math.round((c.frames-(c.loop?1:0))*rep);
 for(let i=0;i<N;i++){ const f=(i%(c.frames-(c.loop?1:0)))/(c.frames-1); const d=await page.evaluate(([n,f,y])=>{sheet(n,[f],[[y,24]],1280,720,6.4);return document.querySelector('canvas').toDataURL('image/jpeg',.9)},[n,f,y]); fs.writeFileSync(`${O}/${String(k++).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64')); } }
console.log(k); await close();
