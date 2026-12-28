// node orcs.mjs OUT.png MODE w h : spiel (game size, 50 degrees), nah (four teams close), paar (beside the Footman), umriss (black outlines, same place as spiel)
import {open} from './browser.mjs'; import fs from 'fs'
const [,, out, mode='spiel', w='1920', h='1080'] = process.argv
const {page,close} = await open('dev/orcs.html?q=high'+(process.env.ALT?'&orc=alt':''),{w:+w,h:+h}); try{
await page.waitForFunction('window.ready',null,{timeout:90000});
const url = await page.evaluate(m=>{ const F='HU_Footman', O='OR_Warrior', H=Math.PI/2; view.bars='off';
 if(m==='spiel'||m==='umriss'){ [0,1,2,3].forEach(t=>{ const x=-6.2+t*4.1; add(F,t,x,2.2,H-.2); add(O,t,x+1.7,2.1,H+.15); add(O,t,x-.1,-1.6,H+.7,'attack'); add(F,t,x+1.8,-1.7,H-.6); }); kamera(0,.2,19); }
 else if(m==='nah'){ [0,1,2,3].forEach(t=>add(O,t,-3.45+t*2.3,0,H+.1)); kamera(0,-1.2,11,26); }
 else if(m==='paar'){ add(F,0,-1.05,.1,H-.3); add(O,1,.85,0,H+.25); kamera(.1,-.75,6.3,26); }
 step(6); if(m!=='umriss') return null;
 const g=view.scene.getObjectByName('einheiten'), s=view.scene; s.traverse(o=>{ if(o.isLight) o.intensity=0; }); s.children.forEach(c=>{ c.visible = c===g; }); s.environmentIntensity=0; s.fog=null; s.background=new view.THREE.Color(1,1,1);
 view.renderer.setRenderTarget(null); view.renderer.autoClear=true; view.renderer.setClearColor(0xffffff,1); view.renderer.clear(); view.renderer.render(s,view.camera); return view.renderer.domElement.toDataURL('image/png'); },mode);
if(url) fs.writeFileSync(out,Buffer.from(url.split(',')[1],'base64')); else await page.screenshot({path:out,type:'png',timeout:90000}); console.log('ok',out)
} finally{await close()}
