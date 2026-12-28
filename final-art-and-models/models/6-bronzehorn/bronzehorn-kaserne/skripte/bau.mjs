// node bau.mjs OUTPREFIX mode,mode [w h]
import {open} from './browser.mjs'
const [,, out, modes='drei', w='1500', h='850'] = process.argv
const {page,close} = await open('dev/bau.html?q=high&roh&cx=0&cz=0',{w:+w,h:+h}); page.on('console',m=>/error/i.test(m.type())&&console.log(m.text().slice(0,300))); try{
await page.waitForFunction('window.ready',null,{timeout:90000}); await page.evaluate(async()=>{ window.MAPJ=await import('../js/shared/map.js'); }); await page.evaluate(async()=>{ for(const t of ['HU_Footman','OR_Warrior','BH_Ox','BH_TentOx']) await view.crowd.loadType(t).catch(()=>{}); });
for(const mode of modes.split(',')){ await page.evaluate(m=>{ const OZ=(m==='nah'||m==='eins'||m==='zwei'||m==='ruine')?15:0, kamera=(x,z,d,p)=>window.kamera(x,z+OZ,d,p), add=(t,a,x,z,f,s)=>window.add(t,a,x,z+OZ,f,s); sim.units.clear(); view.frame(1,.05,[]); const a=view.arena, S=a.group; (window.G||[]).forEach(g=>g.removeFromParent()); window.G=[]; const F=['#3a6fd0','#c02a22','#3c9a3f','#d2a62c'];
 const put=(n,x,z,t,r=0)=>{ const g=a.raw.baue(n,F[t]); g.position.set(x,0,z+OZ); g.rotation.y=r; (window.WO||=view.scene).add(g); G.push(g); return g; }; view.bars='off';
 const H=Math.PI/2;
 if(m==='drei'){ put('bronzehorn_halle1',-12.5,0,1); put('bronzehorn_halle2',-1.5,0,1); put('bronzehorn_halle3',12.5,-.5,1); kamera(0,-1.5,27,34); }
 if(m==='spiel'){ put('bronzehorn_halle1',-13,-3,0); put('bronzehorn_halle2',-1.5,-3,1); put('bronzehorn_halle3',12,-3,2); for(let i=0;i<8;i++) add('HU_Footman',i%3,-12+i*3,5+i%2,H); kamera(0,0,27,50); }
 if(m==='nah'){ put('bronzehorn_halle3',0,-2,1); add('HU_Footman',1,-1,6.6,H); add('OR_Warrior',2,1.2,7,H); kamera(0,-1,15,40); }
 if(m==='vergleich'){ put('menschen_halle3',-14,-2,1); put('bronzehorn_halle3',0,-2,1); put('elfen_halle3',14,-2,1); kamera(0,0,27,50); }
 if(m==='oben'){ put('bronzehorn_halle3',0,0,0); kamera(0,0,20,86); }
 if(m==='ruine'){ put('bronzehorn_ruine',0,0,1); kamera(0,0,13,48); }
 if(m==='eins'){ put('bronzehorn_halle1',0,-1,1); kamera(0,0,10,42); }
 if(m==='zwei'){ put('bronzehorn_halle2',0,-1,1); kamera(0,0,13,42); }
 if(m[0]==='v'&&m[1]==='o'){ const n=+m[4], c=[-60,-66]; put('bronzehorn_halle'+n,c[0],c[1],1,0); G.at(-1).position.y=MAPJ.heightAt(c[0],c[1]); add('HU_Footman',1,c[0]-3,c[1]+8.4,H); add('HU_Footman',1,c[0]+3.4,c[1]+8.2,H); kamera(c[0],c[1]-6.5,31,34); }
 if(m[0]==='e'&&m[1]==='c'){ const n=+m[4], c=[-68,-68], y=Math.atan2(-c[0],-c[1]); put('bronzehorn_'+(n>3?'ruine':'halle'+n),c[0],c[1],1,y); G.at(-1).position.y=MAPJ.heightAt(c[0],c[1]); const u=[Math.sin(y),Math.cos(y)]; for(let i=0;i<5;i++) add('HU_Footman',1,c[0]+u[0]*(8+i%2)+u[1]*(i-2)*1.7,c[1]+u[1]*(8+i%2)-u[0]*(i-2)*1.7,Math.atan2(u[1],u[0])); kamera(c[0]+u[0]*2,c[1]+u[1]*2,n>2?21:17,n>2?46:44); }
 step(8); view.arena.raw.schatten(); step(2); },mode); await page.screenshot({path:`${out}-${mode}.jpg`,type:'jpeg',quality:90}); }
console.log('ok'); } finally{await close()}
