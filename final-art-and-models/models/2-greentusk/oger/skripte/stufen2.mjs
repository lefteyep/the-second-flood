// node stufen.mjs in.glb out.glb 62000,46000,... shadowGoal : keeps LOD0, builds every lighter level from it (meshoptimizer, original points, normals, texture places and joints stay),
// writes fehlerMm (deviation in mm) and dreiecke on each level; the last one is for the shadow only (fehlerMm 1000)
import {createRequire} from 'module'; import {pathToFileURL} from 'url';
const r=createRequire(process.cwd()+'/'), im=n=>import(pathToFileURL(r.resolve(n)));
const {NodeIO}=await im('@gltf-transform/core'), {ALL_EXTENSIONS}=await im('@gltf-transform/extensions'), {MeshoptSimplifier:S,MeshoptDecoder:D}=await im('meshoptimizer'); await S.ready; await D.ready; S.useExperimentalFeatures=true;
const [,,inp,out,list,shadow]=process.argv, io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':D}), d=await io.read(inp), R=d.getRoot();
const nodes=R.listNodes().filter(n=>n.getMesh()), base=nodes.find(n=>n.getName()==='LOD0'), prim=base.getMesh().listPrimitives()[0], buf=R.listBuffers()[0]; for(const n of nodes) if(n!==base){ n.getMesh().dispose(); n.dispose(); }
const get=k=>{const a=prim.getAttribute(k),z=a.getElementSize(),o=new Float32Array(a.getCount()*z),e=[]; for(let i=0;i<a.getCount();i++){a.getElement(i,e); for(let j=0;j<z;j++) o[i*z+j]=e[j];} return o;};
const P=get('POSITION'),N=get('NORMAL'),U=get('TEXCOORD_0'),F=Uint32Array.from(prim.getIndices().getArray()),n=P.length/3,sc=S.getScale(P,3);
const A=new Float32Array(n*5); for(let i=0;i<n;i++){ A.set([N[i*3],N[i*3+1],N[i*3+2],U[i*2],U[i*2+1]],i*5); }
base.getMesh().setExtras({fehlerMm:0,dreiecke:F.length/3}); const info=[[F.length/3,0]]; let k=1;
function add(I,mm,all){ const map=new Map(),ids=[]; const J=new Uint32Array(I.length); I.forEach((v,i)=>{ let q=map.get(v); if(q===undefined){q=ids.length;map.set(v,q);ids.push(v);} J[i]=q; });
  const p=d.createPrimitive().setMaterial(prim.getMaterial()).setIndices(d.createAccessor().setType('SCALAR').setArray(ids.length<65536?Uint16Array.from(J):J).setBuffer(buf));
  for(const s of prim.listSemantics()){ const a=prim.getAttribute(s),z=a.getElementSize(),src=a.getArray(),q=new src.constructor(ids.length*z); ids.forEach((v,i)=>{for(let j=0;j<z;j++) q[i*z+j]=src[v*z+j];}); p.setAttribute(s,d.createAccessor().setType(a.getType()).setArray(q).setNormalized(a.getNormalized()).setBuffer(buf)); }
  const m=d.createMesh('LOD'+k).setExtras({fehlerMm:+mm.toFixed(3),dreiecke:I.length/3,...(all?{}:{nurSchatten:true})}).addPrimitive(p), node=d.createNode('LOD'+k).setMesh(m).setSkin(base.getSkin()); const pa=base.getParentNode(); pa?pa.addChild(node):R.listScenes()[0].addChild(node); info.push([I.length/3,+mm.toFixed(1),ids.length]); k++; }
// three groups with a budget of their own: face (KOPF joints), small loose pieces (hair, links, claws), everything else. Fine levels keep the texture seams, otherwise dark shards appear in the face
const par=new Uint32Array(n).map((_,i)=>i),fi=a=>{while(par[a]!==a)a=par[a]=par[par[a]];return a;}, key=new Map(); for(let i=0;i<n;i++){ const q=P[i*3].toFixed(5)+','+P[i*3+1].toFixed(5)+','+P[i*3+2].toFixed(5),o=key.get(q); o===undefined?key.set(q,i):(par[fi(i)]=fi(o)); }
for(let i=0;i<F.length;i+=3){ par[fi(F[i])]=fi(F[i+1]); par[fi(F[i+1])]=fi(F[i+2]); }
const cnt=new Map(),kop=new Map(),JA=prim.getAttribute('JOINTS_0'),ji=[],kj=(process.env.KOPF||'4,5,24').split(',').map(Number); for(let i=0;i<F.length;i+=3){ const c=fi(F[i]); cnt.set(c,(cnt.get(c)||0)+1); JA.getElement(F[i],ji); if(kj.includes(ji[0])) kop.set(c,(kop.get(c)||0)+1); }
// RINGE=file with [x,y,z,radius] : ear rings stay whole on every level above 20,000 triangles
const ganz=new Set(); if(process.env.RINGE){ const RR=JSON.parse((await import('fs')).readFileSync(process.env.RINGE,'utf8')); const tr=new Map(); for(let i=0;i<F.length;i++){ const c=fi(F[i]); if(cnt.get(c)>150) continue; (tr.get(c)||tr.set(c,[]).get(c)).push(F[i]); }
  for(const [c,v] of tr) if(RR.some(r=>v.every(i=>Math.abs(Math.hypot(P[i*3]-r[0],P[i*3+1]-r[1],P[i*3+2]-r[2])-r[3])<.009))) ganz.add(c); console.log('whole rings',ganz.size); } const RI=[];
const G=[[],[],[]]; for(let i=0;i<F.length;i+=3){ const c=fi(F[i]); if(ganz.has(c)){ RI.push(F[i],F[i+1],F[i+2]); continue; } const z=cnt.get(c),g=z<150?1:kop.get(c)>z*.6?0:2; G[g].push(F[i],F[i+1],F[i+2]); } const GI=G.map(a=>Uint32Array.from(a)); console.log('face/small/rest',GI.map(a=>a.length/3).join(' '));
const SH=(process.env.ANTEIL||'.15,.33,.52').split(',').map(Number);
let last=0; for(const t of list.split(',').map(Number)){ const out=[]; let mm=0,rest=t; const fl=t>=50000?['Prune']:['Permissive','Prune'];
  GI.forEach((g,k)=>{ const goal=Math.min(g.length,Math.round(t*SH[k])*3); let [I]=S.simplifyWithAttributes(g,P,3,A,5,[.25,.25,.25,.6,.6],null,goal,1,k===1?['Permissive','Prune']:fl); if(I.length>goal*1.12) [I]=S.simplifyWithAttributes(g,P,3,A,5,[.25,.25,.25,.6,.6],null,goal,1,['Permissive','Prune']); if(k!==1) mm=Math.max(mm,S.simplify(g,P,3,I.length,1,['Permissive','Prune'])[1]*S.getScale(P,3)*1000); process.stdout.write(I.length/3+' '); for(let i=0;i<I.length;i++) out.push(I[i]); });
  if(t>20000) for(const i of RI) out.push(i); last=Math.max(mm,last+.01); add(Uint32Array.from(out),last,true); }
if(+shadow){ const [I]=S.simplify(F,P,3,shadow*3,1,['Permissive','Prune']); add(I,1000,false); }
if(process.env.OHNE0){ base.getMesh().dispose(); base.dispose(); R.listNodes().filter(n=>/^LOD\d/.test(n.getName())).forEach((n,i)=>{ n.setName('LOD'+i); n.getMesh().setName('LOD'+i); if(!i) n.getMesh().setExtras({...n.getMesh().getExtras(),fehlerMm:0}); }); info.shift(); }
await io.write(out,d); console.log(JSON.stringify(info));
