// film of the flood movements: node flutschau.mjs OUTDIR BANK.json Title dist cy   (tier.glb must hold that figure)
import { open } from '/root/src3/tools/browser.mjs'; import fs from 'node:fs'; const [O,bank,title,dist,cy]=process.argv.slice(2); fs.mkdirSync(O,{recursive:true});
const {page,close}=await open('dev/blatt5.html',{w:1280,h:720}); await page.waitForFunction('window.ready'); const J=JSON.parse(fs.readFileSync(bank)).clips; let k=0; const lab=[];
for(const [n,y,rep,t] of [['awe',35,.75,'stares at the wave'],['panic',50,1.2,'flees'],['brace',35,.75,'braces'],['swept',60,1,'is swept away']]){ const c=J.find(c=>c.name===n), per=c.frames-1, N=Math.round(per*rep), a=k;
 for(let i=0;i<N;i++){ const d=await page.evaluate(([n,f,y,s,D,C])=>{roll(s);window.CY=C;sheet(n,[f],[[y,20]],1280,720,D);return document.querySelector('canvas').toDataURL('image/jpeg',.9)},[n,(i%per)/per,y,(c.speed||0)*i/30,+dist,n==='swept'?1:+cy]); fs.writeFileSync(`${O}/${String(k++).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64')); } lab.push([a,k-1,`${title} ${t}`]); }
fs.writeFileSync(O+'/lab.json',JSON.stringify(lab)); console.log(title,k); await close();
