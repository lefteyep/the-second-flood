import {open} from './browser.mjs'
const [,, out, clip='attack', w='1800', h='760', T='OR_AxeThrower'] = process.argv
const {page,close} = await open('dev/orcs.html?q=high',{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:90000});
await page.evaluate(([T,clip])=>{ const H=Math.PI/2; view.bars='off'; window.U=[0,1,2,3,4].map(i=>add(T,i%4,-4.4+i*2.2,0,H+.5)); kamera(0,-.6,10.5,26); step(3); U[0].state=clip; if(clip==='attack')U[0].attackSeq=1; for(let i=1;i<5;i++){ step(5); U[i].state=clip; if(clip==='attack')U[i].attackSeq=1; } step(4); },[T,clip]); await page.screenshot({path:out,type:'png',timeout:90000}); console.log('ok',out)
} finally{await close()}
