// node lodbau.mjs GAME LOD0.glb LOD1.glb LOD2.glb OUT.glb : one file with three detail levels, team mask in the colour alpha, small loose parts (rivets) bound like the surface beneath them
import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const [game,f0,f1,f2,out]=process.argv.slice(2), N=game+'/node_modules/';
const {NodeIO}=await import(N+'@gltf-transform/core/dist/index.js'),{ALL_EXTENSIONS}=await import(N+'@gltf-transform/extensions/dist/index.js');
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS), D=[]; for(const f of [f0,f1,f2]) D.push(await io.read(f));
const d=D[0], r=d.getRoot(), mat=r.listMaterials()[0], buf=r.listBuffers()[0], tmp=fs.mkdtempSync('/tmp/lod');
// mask: grey texture named by extras.teamMask in the raw file
const raw=fs.readFileSync(f0), n=raw.readUInt32LE(12), j=JSON.parse(raw.subarray(20,20+n)), img=i=>{const v=j.bufferViews[j.images[j.textures[i].source].bufferView],o=28+n+(v.byteOffset||0);return raw.subarray(o,o+v.byteLength)};
const mm=j.materials[0]; fs.writeFileSync(tmp+'/b',img(mm.pbrMetallicRoughness.baseColorTexture.index)); fs.writeFileSync(tmp+'/m',img(mm.extras.teamMask));
process.stdout.write(execFileSync('python3',[import.meta.dirname+'/lodbau.py',tmp+'/b',tmp+'/m',tmp+'/o.webp']));
const {EXTTextureWebP}=await import(N+'@gltf-transform/extensions/dist/index.js'); d.createExtension(EXTTextureWebP).setRequired(true);
mat.getBaseColorTexture().setImage(new Uint8Array(fs.readFileSync(tmp+'/o.webp'))).setMimeType('image/webp').setName('base'); mat.setExtras({baseColorAlpha:'teamMask'}).setName('HU_Footman');
const node=r.listNodes().find(x=>x.getMesh()), skin=node.getSkin(), names=skin.listJoints().map(x=>x.getName()).join();
function loose(p,tag){ const P=p.getAttribute('POSITION').getArray(),J=p.getAttribute('JOINTS_0').getArray(),W=p.getAttribute('WEIGHTS_0').getArray(),I=p.getIndices().getArray(),nv=P.length/3,U=Array.from({length:nv},(_,i)=>i),f=i=>{while(U[i]!==i)i=U[i]=U[U[i]];return i},key=new Map();
 for(let i=0;i<nv;i++){const k=[0,1,2].map(c=>Math.round(P[i*3+c]*1e4)).join();key.has(k)?U[f(i)]=f(key.get(k)):key.set(k,i)} for(let i=0;i<I.length;i+=3){U[f(I[i])]=f(I[i+1]);U[f(I[i+1])]=f(I[i+2])}
 const G=new Map();for(let i=0;i<nv;i++){const k=f(i);G.has(k)?G.get(k).push(i):G.set(k,[i])}
 const small=[],big=[];for(const g of G.values()){const e=[0,1,2].map(c=>{let a=1e9,b=-1e9;for(const i of g){a=Math.min(a,P[i*3+c]);b=Math.max(b,P[i*3+c])}return b-a});(Math.max(...e)<.03?small:big).push(g)}
 const B=big.flat();let ch=0;for(const g of small){const m=[0,1,2].map(c=>g.reduce((s,i)=>s+P[i*3+c],0)/g.length);let bd=1e9,bi=0;for(const i of B){const q=(P[i*3]-m[0])**2+(P[i*3+1]-m[1])**2+(P[i*3+2]-m[2])**2;if(q<bd){bd=q;bi=i}} if(bd>.03**2)continue; const s=x=>{const o={};for(let c=0;c<4;c++)if(W[x*4+c])o[J[x*4+c]]=W[x*4+c];return JSON.stringify(o)}; if(s(g[0])!==s(bi))ch++; for(const i of g)for(let c=0;c<4;c++){J[i*4+c]=J[bi*4+c];W[i*4+c]=W[bi*4+c]}}
 p.getAttribute('JOINTS_0').setArray(J);p.getAttribute('WEIGHTS_0').setArray(W);console.log(tag,I.length/3,'triangles, small parts',small.length,'rebound',ch)}
const P0=node.getMesh().listPrimitives()[0]; node.setName('LOD0'); node.getMesh().setName('LOD0'); loose(P0,'LOD0');
for(const k of [1,2]){const s=D[k].getRoot(),sn=s.listNodes().find(x=>x.getMesh()); if(sn.getSkin().listJoints().map(x=>x.getName()).join()!==names)throw 'joints differ'; const q=sn.getMesh().listPrimitives()[0],p=d.createPrimitive().setMaterial(mat);
 for(const a of q.listSemantics()){const x=q.getAttribute(a);p.setAttribute(a,d.createAccessor().setType(x.getType()).setNormalized(x.getNormalized()).setArray(x.getArray().slice()).setBuffer(buf))} const x=q.getIndices();p.setIndices(d.createAccessor().setType('SCALAR').setArray(x.getArray().slice()).setBuffer(buf)); loose(p,'LOD'+k);
 const m=d.createMesh('LOD'+k).addPrimitive(p),nn=d.createNode('LOD'+k).setMesh(m).setSkin(skin); const par=node.getParentNode(); par?par.addChild(nn):r.listScenes()[0].addChild(nn)}
await io.write(out,d); console.log(out,(fs.statSync(out).size/1024|0)+' KB');
