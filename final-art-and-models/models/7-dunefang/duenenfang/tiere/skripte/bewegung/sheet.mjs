// node sheet.mjs OUTDIR clip:n clip:n ...   (runs in the game folder)
import { open } from '/root/src3/tools/browser.mjs'; import fs from 'node:fs'; const [dir,...cl]=process.argv.slice(2); fs.mkdirSync(dir,{recursive:true});
const {page,close}=await open('dev/blatt5.html'); await page.waitForFunction('window.ready');
for(const x of cl){ const [n,k='8',v='75.12,-20.50',W='230']=x.split(':'); const fr=k.includes(',')?k.split(',').map(Number):Array.from({length:+k},(_,i)=>i/(+k-1)); const views=v.split(',').map(s=>s.split('.').map(Number)); const d=await page.evaluate(([n,f,v,W])=>{sheet(n,f,v,W,W);return document.querySelector('canvas').toDataURL('image/jpeg',.88)},[n,fr,views,+W]); fs.writeFileSync(`${dir}/${n}.jpg`,Buffer.from(d.split(',')[1],'base64')); }
await close();
