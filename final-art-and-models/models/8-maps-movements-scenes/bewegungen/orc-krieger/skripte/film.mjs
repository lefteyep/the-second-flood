// node film.mjs part parts frames start height w h
import { open } from '/root/src3/tools/browser.mjs'; import fs from 'node:fs';
const [part, parts, frames, start, hgt, w, h, dir] = process.argv.slice(2); const O='/root/anim/film/'+(dir||'a'); fs.mkdirSync(O,{recursive:true});
const { page, close } = await open('dev/crowd.html?q='+(process.env.Q||'high')+'&still&n=80&only=HU_Footman,OR_Warrior', { w:+w, h:+h }); await page.waitForFunction('window.ready'); const t0=Date.now();
const info=await page.evaluate(([start,hgt])=>{ let s=77; Math.random=()=>(s=(s*48271)%2147483647)/2147483647; if(view.arena)view.arena.dynamic=false; const fixr=()=>{for(const u of sim.units.values()){u.radius=u.type==='OR_Warrior'?1.12:.85;if(u.hp>170)u.hp=u.maxHp=170;}};fixr();const tk=sim.tick;sim.tick=x=>{fixr();tk(x)};view.cam.pitch=50;view.cam.flat=0;view.cam.min=5;
 // nur Fusssoldaten, keine Helden im Bild
 for(const u of [...sim.units.values()]) if(u.kind==='hero'||u.team>1||(u.team?!/OR_/.test(JSON.stringify(u.type||u.def||u)):!/HU_/.test(JSON.stringify(u.type||u.def||u)))) sim.units.delete(u.id); [...sim.units.values()].forEach((u,i)=>{const k=u.team?1:-1,j=i>>1;u.x=u.px=k*(5+(j%2)*1.7);u.z=u.pz=9+(j>>1)*2.3-3;u.cool=0});
 for(let i=0;i<start*24;i++){step(1/24,false);view.crowd.update(sim,1,1/24,view.camera||view.cam.camera,900,0);}
 let b=null,bs=-1; for(const u of sim.units.values()){let n=0,T=new Set(); for(const q of sim.units.values()) if((q.x-u.x)**2+(q.z-u.z)**2<20){n++;T.add(q.team);} n*=T.size; if(n>bs){bs=n;b=u;}} b={x:.3,z:11};const c=view.cam; c.focus(b.x,b.z,true); c.tx=c.x=b.x;c.tz=c.z=b.z; c.th=c.height=+hgt; return [b.x,b.z,bs,Object.keys(c).join()]; },[+start,+hgt]); if(part==='0')console.log(info,Date.now()-t0);
const n=Math.ceil(frames/parts), a=part*n; await page.evaluate(k=>{for(let i=0;i<k;i++){step(1/24,false);view.crowd.update(sim,1,1/24,view.camera||view.cam.camera,900,0);}},a);
const t1=Date.now(); for(let i=a;i<Math.min(a+n,+frames);i++){ const d=await page.evaluate(()=>{const a=performance.now();step(1/24);const c=document.getElementById("c"),u=c.toDataURL("image/jpeg",.93);window.tt=performance.now()-a;return u;}); fs.writeFileSync(`${O}/${String(i).padStart(4,"0")}.jpg`,Buffer.from(d.split(",")[1],"base64")); }
if(part==='0')console.log((Date.now()-t1)/n,'ms/frame'); await close();
