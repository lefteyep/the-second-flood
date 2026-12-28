// node gk.mjs OUT.png MODE w h [dist pitch extra]
import {open} from './browser.mjs'
const [,, out, mode='nah', w='1400', h='1000'] = process.argv
const {page,close} = await open('dev/gorrak.html?q=high&roh&ohnevorladen',{w:+w,h:+h}); try{
page.on?.('console',m=>/rror/i.test(m.type())&&console.log(m.text().slice(0,300)))
await page.waitForFunction('window.ready',null,{timeout:240000});
for(const [m,o,...X] of mode.split(',').map(s=>{const [m,...x]=s.split(':');return [m,out.replace('.png',`-${s.replace(/:/g,'_')}.png`),...x]})){
await page.evaluate(([m,X])=>{ sim.units.clear(); const G='HE_Warlord',W='OR_Warrior',H=Math.PI/2; view.bars='off'; const [ar,pi,ex]=X;
 if(m==='nah'){ add(G,+(ex??1),0,0,H+.2,'idle').radius=.9; kamera(0,-1.2,+(ar||9),+(pi||24)); }
 else if(m==='hinten'){ add(G,+(ex??1),0,0,-H+.3,'idle').radius=.9; kamera(0,-1.2,+(ar||9),+(pi||24)); }
 else if(m==='seite'){ add(G,1,-1.6,0,H+1.4,'idle').radius=.9; add(G,1,1.8,0,-H-.9,'idle').radius=.9; kamera(0,-1,+(ar||9),+(pi||30)); }
 else if(m==='dreh'){ [0,1,2,3].forEach(t=>add(G,t,-6+t*4,0,(ex==='h'?-H:H)+(t-1.5)*.18)); kamera(0,-.8,+(ar||15),+(pi||50)); }
 else if(m==='paar'){ add(W,1,-2.7,.2,H-.1); add(G,1,0,0,H+.1); add(G,1,3,.2,-H+.2); kamera(.1,-.7,+(ar||11),+(pi||50)); }
 step(6); },[m,X]);
await page.screenshot({path:o,type:'png',timeout:240000}); console.log('ok',o)}
} finally{await close()}
