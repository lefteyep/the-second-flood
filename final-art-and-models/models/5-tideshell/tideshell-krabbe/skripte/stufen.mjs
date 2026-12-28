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
let last=0; for(const t of list.split(',').map(Number)){ const [I]=S.simplifyWithAttributes(F,P,3,A,5,[.25,.25,.25,.6,.6],null,t*3,1,['Permissive','Prune']); const e=S.simplify(F,P,3,t*3,1,['Permissive','Prune'])[1]*sc*1000; last=Math.max(e,last+.01); add(I,last,true); }
if(+shadow){ const [I]=S.simplify(F,P,3,shadow*3,1,['Permissive','Prune']); add(I,1000,false); }
if(process.env.OHNE0){ base.getMesh().dispose(); base.dispose(); R.listNodes().filter(n=>/^LOD\d/.test(n.getName())).forEach((n,i)=>{ n.setName('LOD'+i); n.getMesh().setName('LOD'+i); if(!i) n.getMesh().setExtras({...n.getMesh().getExtras(),fehlerMm:0}); }); info.shift(); }
await io.write(out,d); console.log(JSON.stringify(info));
