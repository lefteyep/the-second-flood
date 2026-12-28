// node fig.mjs ORDNER w h  name:team:dreh:clip:neigung:schritte:abstand ...   mehrere Bilder aus einem Seitenaufruf
import {open} from './browser.mjs'; const [,,dir,w,h,...B]=process.argv; const {page,close}=await open('dev/krabbe.html?q=high&roh&r='+(process.env.R||'Human,Tideshell'),{w:+w,h:+h});
try{ await page.waitForFunction('window.ready',null,{timeout:500000}); const F=process.env.F||'TS_TidePriestess'; let z=0;
for(const b of B){ const [n,team,dr,clip,ne,st,ab]=b.split(':'); await page.evaluate(([F,z,team,dr,ab,ne])=>{ sim.units.clear(); const H=Math.PI/2; view.bars='off'; window.U=add(F,+team,0,0,H+ +dr); U.age=9; const a=add('HU_Footman',0,-1.7,.3,H); kamera(0,-.1,+ab,+ne); step(3); },[F,z++,team,dr,ab,ne]);
 for(let i=0;i<20;i++){ const ok=await page.evaluate(F=>{ step(1); return view.crowd.da?.(F) ?? null; },F); if(ok) break; await new Promise(r=>setTimeout(r,z>1?150:1000)); if(z>1&&i>2) break; }
 const r=await page.evaluate(([clip,st])=>{ let ok='-'; if(clip==='walk'||clip==='attack') U.state=clip; else if(clip!=='idle') ok=view.crowd.react(U.id,clip); step(+st); return ok; },[clip,st]); await page.screenshot({path:dir+'/'+n+'.png',timeout:400000}); console.log(n,r); }
} finally { await close(); }
