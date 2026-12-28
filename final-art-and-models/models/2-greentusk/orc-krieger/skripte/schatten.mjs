// node schatten.mjs in.bin(points f32, index u32) nPoints goal out.bin : welded shape reduced for the shadow only
import fs from 'fs'; import {MeshoptSimplifier as S} from '/root/w/q5/node_modules/meshoptimizer/meshopt_simplifier.js'; await S.ready;
const [,,i,n,goal,o]=process.argv, b=fs.readFileSync(i), a=b.buffer.slice(b.byteOffset,b.byteOffset+b.length), P=new Float32Array(a,0,n*3), F=new Uint32Array(a,n*12);
let lo=1,hi=0,best=null; // coarsest grid that stays under the goal
let e=.0; for(const t of [1,.95,.9,.85,.8]){ const q=S.simplifySloppy(F,P,3,null,Math.floor(goal*3*t),1); if(!best||q[0].length>best[0].length&&q[0].length<=goal*3) best=q; }
let r=best; console.log('simplify',F.length/3,r[0].length/3,'error',r[1]);
fs.writeFileSync(o,Buffer.from(r[0].buffer,r[0].byteOffset,r[0].byteLength));
