// Regeln online mit Flut, Speicherbus: zwei bis vier Menschen, Verzögerung, Verlust
import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { World, startMatch, rng } from './world.mjs'; import { loadData } from '../../game/js/sim/data.js'; import { createSim } from '../../game/js/sim/sim.js';
const n=+process.argv[2]||2;
const data=await loadData(async f=>{const s=await readFile(new URL('../../game/data/'+f,import.meta.url),'utf8');if(!f.endsWith('browser_tuning.json'))return s;const j=JSON.parse(s);const q=j.match?.flut??j.flut;Object.assign(q,{an:true,chance:1,von:120,bis:740,vorsprung:9});return JSON.stringify(j);});
const w=new World(n),T=Array.from({length:n},(_,i)=>w.add('S'+i,{lag:30+370/Math.max(1,n-1)*i,jitter:30,loss:.01}));
await startMatch(w,T,m=>createSim({data,seed:m.seed,teamSize:m.teamSize,bridge:m.bridge,players:m.players}),{teamSize:2,ai:'normal'});
T.forEach((t,i)=>{const r=rng(i+5),s=t.S=t.session,me=t.match.localSlot;t.hash=new Map();t.fl=[];t.tot=0;const H=t.sim.hash.bind(t.sim);t.sim.hash=()=>{const h=H();t.hash.set(t.sim.tickCount,h);return h;};
 t.onFrame=()=>{for(const e of s.takeEvents()){if(e.type==='flut')t.fl.push([e.phase,t.sim.tickCount,Math.round(w.time)]);if(e.flut)t.tot++;}if(r()>2/60)return;const x=r()*100-50,z=r()*100-50,k=r();s.submit(k<.4?{t:'amove',ids:'all',x,z}:k<.7?{t:'cast',key:'QWER'[Math.floor(r()*4)],x,z}:{t:'buy',item:['Hero','Tier','Weapon'][Math.floor(r()*3)]});};});
const end=()=>T.every(t=>t.fl.at(-1)?.[0]==='vorbei'&&t.sim.tickCount>t.fl.at(-1)[1]+1200);w.run(20*60000,end);assert(end(),'keine Flut');
const S=T.map(t=>t.fl.map(e=>e[0]+'@'+e[1]).join(' '));let c=0;for(const[k,h]of T[0].hash)if(T.every(t=>t.hash.has(k))){c++;assert(T.every(t=>t.hash.get(k)===h),'ungleich '+k);}
console.log(n,'Spieler, Vergleiche gleich:',c,'Start Schritt',T[0].fl[0]);console.log(S.join('\n'));for(let i=0;i<T[0].fl.length;i++)console.log(T[0].fl[i][0],'Abstand in echter Zeit ms',Math.max(...T.map(t=>t.fl[i][2]))-Math.min(...T.map(t=>t.fl[i][2])));console.log('Tote durch Flut',T.map(t=>t.tot),T.map(t=>t.S.ended?.reason??'läuft'));
