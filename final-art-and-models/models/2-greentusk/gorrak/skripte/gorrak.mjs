// node orcs.mjs OUT.png MODE w h : spiel (game size, 50 degrees), nah (four teams close), paar (beside the Footman), umriss (black outlines, same place as spiel)
import {open} from './browser.mjs'; import fs from 'fs'
const [,, out, mode='spiel', w='1920', h='1080'] = process.argv
const {page,close} = await open('dev/gorrak.html?q=high'+(process.env.ALT?'&orc=alt':''),{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:240000});
const url = await page.evaluate(([m,X])=>{ const F='HU_Footman', O='OR_Warrior', H=Math.PI/2; view.bars='off'; const [,ar,pi]=[0,...X]; const G='HE_Warlord';
 if(m==='spiel'){ [0,1].forEach(t=>{ const x=-4+t*7; add(G,t?1:0,x,0,H+.2,t?'attack':'idle'); add(F,1-t,x+2,-1.5,H-.6,'attack'); add(O,t,x-1.9,-1.4,H+.5); add(F,1-t,x+.3,2.4,H); }); kamera(0,.2,19); }
 else if(m==='nah'){ add(G,1,0,0,H+.15); kamera(0,-1.3,+(ar||7.5),+(pi||26)); }
 else if(m==='dreh'){ [0,1,2,3].forEach(t=>add(G,t,-4.8+t*3.2,0,H+t*Math.PI/2)); kamera(0,-1.5,13,30); }
 else if(m==='taten'){ const L=[['run'],['attack'],['cast','Q'],['cast','W'],['cast','R']], T=[12,9,8,9,10]; const us=L.map((l,i)=>add(G,1,-7.4+i*3.7,0,H+[0,.2,0,0,.15][i],'idle')); kamera(0,-.4,14.5,38); step(4); us.forEach((u,i)=>{ const l=L[i]; u._go=Math.max(...T)-T[i]; }); for(let k=0;k<Math.max(...T);k++){ us.forEach((u,i)=>{ if(k>=u._go){ const l=L[i]; if(k===u._go){ if(l[0]==='attack'){u.state='attack';u.attackSeq=1;} if(l[0]==='cast'){u.castSeq=1;u.castKey=l[1];} if(l[0]==='run')u.state='move'; } if(l[0]==='run'){ u.px=u.x; u.pz=u.z; u.x+=u.dx*.18; u.z+=u.dz*.18; } } }); step(1); } return null; }
 else if(m==='paar'){ add(O,1,-1.9,.1,H-.2); add(G,1,.6,0,H+.2); kamera(0,-.75,7.3,26); }
 step(6); if(m!=='umriss') return null;
 const g=view.scene.getObjectByName('einheiten'), s=view.scene; s.traverse(o=>{ if(o.isLight) o.intensity=0; }); s.children.forEach(c=>{ c.visible = c===g; }); s.environmentIntensity=0; s.fog=null; s.background=new view.THREE.Color(1,1,1);
 view.renderer.setRenderTarget(null); view.renderer.autoClear=true; view.renderer.setClearColor(0xffffff,1); view.renderer.clear(); view.renderer.render(s,view.camera); return view.renderer.domElement.toDataURL('image/png'); },[mode,process.argv.slice(6)]);
if(url) fs.writeFileSync(out,Buffer.from(url.split(',')[1],'base64')); else await page.screenshot({path:out,type:'png',timeout:240000}); console.log('ok',out)
} finally{await close()}
