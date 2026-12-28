// node ox.mjs OUTPREFIX mode,mode,.. [w h] : spiel | nah | paar | film:clip ; several pictures from one page load
import {open} from './browser.mjs'; import fs from 'fs'
const [,, out, modes='spiel', w='1280', h='720'] = process.argv
const {page,close} = await open('dev/ox.html?q=high&roh',{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:90000}); await page.evaluate(async x=>{ window.XX=x; for(const t of [x,'HU_Footman','OR_Warrior']) await view.crowd.loadType(t); },process.env.X||'BH_Ox');
for(const mode of modes.split(',')){
await page.evaluate(async m=>{ sim.units.clear(); view.frame(1,.05,[]); const X=window.XX,F='HU_Footman',O='OR_Warrior',H=Math.PI/2; view.bars='off';
 if(m==='spiel'){ [0,1,2].forEach(t=>{ const x=-6+t*5; add(X,t,x,1.6,H+.5-t*.5); add(X,t,x+1.2,-2.2,H-1.2+t*.9); add(F,t,x+2.3,2.4,H); add(O,t,x-1.6,-1.8,H-.4); }); kamera(0,.2,19,50); }
 else if(m==='nah'){ add(X,1,-1.6,0,H+.55); add(X,0,1.9,-.2,H-.7); kamera(0,-.6,8.5,50); }
 else if(m==='paar'){ add(X,1,.2,0,H-.55); add(F,1,-2.1,.5,H); kamera(-.2,-.6,6.2,26); }
 else if(m==='seite'){ add(X,1,0,0,.22); kamera(0,-.1,6.4,10); }
 else if(m==='oben'){ add(X,1,0,0,H-.12); kamera(0,-.1,6.2,50); }
 else { add(X,1,0,0,.15); kamera(0,-.3,6.4,14); } step(8); },mode);
if(mode.startsWith('film')){ const c=mode.split(':')[1], n=8; 
  const L=await page.evaluate(c=>{ const k=window.clipc=view.crowd.types.get(XX).clips[c]; return k&&{dur:k.dur,frames:k.frames}; },c); console.log(c,L);
  for(let i=0;i<n;i++){ await page.evaluate(([i,n])=>{ const r=[...view.crowd.recs.values()][0]; r.a=clipc; r.pose=clipc; r.rest=99; r.warPose=r.war>0; r.b=null; r.blend=0; r.ta=(clipc.loop?i/n:i/(n-1))*clipc.dur*.999; r.rate=0; const p=r.play; r.play=()=>{}; view.frame(1,0,[]); r.play=p; },[i,n]); await page.screenshot({path:`${out}-${c}-${i}.jpg`,type:'jpeg',quality:85}); }
} else await page.screenshot({path:`${out}-${mode}.png`}); }
console.log('ok'); } finally{await close()}
