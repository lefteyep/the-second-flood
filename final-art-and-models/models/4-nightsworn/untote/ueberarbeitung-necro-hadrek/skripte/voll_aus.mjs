// node voll_aus.mjs lies <kampf.glb> <ordner>          : LOD0 als Rohdaten ablegen
// node voll_aus.mjs schreib <kampf.glb> <ordner> <voll.glb> : LOD0 durch die verfeinerten Rohdaten ersetzen, andere Stufen weg (danach szenen/skripte/voll-bau.mjs)
import fs from 'fs'; import {createRequire} from 'module'; import {pathToFileURL} from 'url';
const r=createRequire(process.cwd()+'/'), im=n=>import(pathToFileURL(r.resolve(n)));
const {NodeIO}=await im('@gltf-transform/core'), {ALL_EXTENSIONS}=await im('@gltf-transform/extensions'), {MeshoptDecoder:D,MeshoptEncoder:E}=await im('meshoptimizer'); await D.ready; await E.ready;
const [,,was,inp,dir,out]=process.argv, io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':D,'meshopt.encoder':E}), d=await io.read(inp), R=d.getRoot(), base=R.listNodes().find(n=>n.getName()==='LOD0'), p=base.getMesh().listPrimitives()[0];
const K={P:'POSITION',N:'NORMAL',U:'TEXCOORD_0',J:'JOINTS_0',W:'WEIGHTS_0'};
if(was==='lies'){ for(const [k,s] of Object.entries(K)){ const a=p.getAttribute(s),z=a.getElementSize(),o=new Float32Array(a.getCount()*z),e=[]; for(let i=0;i<a.getCount();i++){a.getElement(i,e);o.set(e,i*z);} fs.writeFileSync(`${dir}/${k}.bin`,Buffer.from(o.buffer)); } fs.writeFileSync(`${dir}/F.bin`,Buffer.from(Uint32Array.from(p.getIndices().getArray()).buffer)); }
else { const lade=(k,T)=>{const b=fs.readFileSync(`${dir}/${k}n.bin`);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));}, buf=R.listBuffers()[0];
  for(const n of R.listNodes()) if(n!==base&&n.getMesh()){n.getMesh().dispose();n.dispose();} for(const a of R.listAnimations()) a.dispose();
  p.setIndices(d.createAccessor().setType('SCALAR').setArray(lade('F',Uint32Array)).setBuffer(buf)); for(const [k,s] of Object.entries(K)) p.setAttribute(s,d.createAccessor().setType({P:'VEC3',N:'VEC3',U:'VEC2',J:'VEC4',W:'VEC4'}[k]).setArray(k==='J'?Uint16Array.from(lade(k,Float32Array)):lade(k,Float32Array)).setBuffer(buf));
  R.listExtensionsUsed().filter(e=>/meshopt|quantization/i.test(e.extensionName)).forEach(e=>e.dispose()); await io.write(out,d); }
