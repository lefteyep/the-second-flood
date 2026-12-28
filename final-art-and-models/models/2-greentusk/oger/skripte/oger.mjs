// node oger.mjs OUT.png MODE w h : nah, dreh (four teams from behind and front), spiel, paar, taten
import {open} from './browser.mjs'; import fs from 'fs'
const [,, out, mode='spiel', w='1920', h='1080'] = process.argv
const {page,close} = await open('dev/oger.html?q=high',{w:+w,h:+h}); try{
page.on?.('console',m=>/rror|warn/i.test(m.type())&&console.log(m.text().slice(0,200)))
await page.waitForFunction('window.ready',null,{timeout:240000});
await page.evaluate(([m,X])=>{ const O='OR_Ogre',W='OR_Warrior',G='HE_Warlord',F='HU_Footman',H=Math.PI/2; view.bars='off'; const [ar,pi]=X;
 if(m==='nah'){ add(O,+(X[2]??1),0,0,H+.2,'idle').radius=.9; kamera(0,-1.2,+(ar||9),+(pi||24)); }
 else if(m==='dreh'){ [0,1,2,3].forEach(t=>add(O,t,-6+t*4,0,(X[2]==='hinten'?-H:H)+(t-1.5)*.18)); kamera(0,-.8,+(ar||15),+(pi||50)); }
 else if(m==='paar'){ add(W,1,-2.7,.2,H-.1); add(O,1,0,0,H+.1); add(G,1,2.9,.2,H+.2); kamera(.1,-.7,+(ar||11),+(pi||50)); }
 else if(m==='spiel'){ add(O,1,-3,0,H-.9,'attack'); add(O,2,4,-1,H+.9,'attack'); add(O,3,.6,3.2,-H,'idle'); add(O,0,.4,-3.4,H); [[-5,1.6,1],[-1.2,1.4,1],[5.6,1.4,2],[2.2,.6,2],[-.8,-1.2,2],[1.5,-1.8,1]].forEach(([x,z,t],i)=>add(i%2?F:W,t,x,z,i,'attack')); add(G,1,-5.4,-1.6,H+.3); kamera(0,.2,+(ar||19)); }
 else if(m==='taten'){ const L=['run','attack','attack','attack','attack'],S=[0,1,4,5,6],T=[12,11,10,12,14]; const us=L.map((l,i)=>add(O,1,-9+i*4.5,0,H+[0,.2,0,0,.15][i],'idle')); kamera(0,-.4,18,38); step(4); for(let k=0;k<14;k++){ us.forEach((u,i)=>{ if(k===14-T[i]){ if(L[i]==='attack'){u.state='attack';u.attackSeq=S[i];} else u.state='move'; } if(L[i]==='run'&&k>=14-T[i]){u.px=u.x;u.pz=u.z;u.x+=u.dx*.13;u.z+=u.dz*.13;} }); step(1); } return; }
 step(6); },[mode,process.argv.slice(6)]);
await page.screenshot({path:out,type:'png',timeout:240000}); console.log('ok',out)
} finally{await close()}
