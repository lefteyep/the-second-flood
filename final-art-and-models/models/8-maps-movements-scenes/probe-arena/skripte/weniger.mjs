// node weniger.mjs <ein.json> <aus.json> <Dreiecke>: Netz mit Normalen und uv verkleinern
import fs from 'node:fs'; import { MeshoptSimplifier as S } from '/root/w/npm/node_modules/meshoptimizer/index.js'; await S.ready;
const [,,a,b,z]=process.argv, d=JSON.parse(fs.readFileSync(a)), F=(k,C)=>{const x=Buffer.from(d[k],'base64');return new C(x.buffer.slice(x.byteOffset,x.byteOffset+x.length));};
const p=F('p',Float32Array),n=F('n',Float32Array),uv=F('uv',Float32Array),i=F('i',Uint32Array),at=new Float32Array(p.length/3*5); for(let k=0;k<p.length/3;k++){at.set(n.subarray(k*3,k*3+3),k*5);at.set(uv.subarray(k*2,k*2+2),k*5+3);}
const [q,e]=S.simplifyWithAttributes(i,p,3,at,5,[.12,.12,.12,1.2,1.2],null,z*3,.05,[]); console.log(i.length/3,'->',q.length/3,'Punkte',new Set(q).size,'Fehler',e.toFixed(4)); fs.writeFileSync(b,JSON.stringify([...q]));
