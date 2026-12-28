import fs from 'node:fs'; import { createRequire } from 'node:module'; import { pathToFileURL } from 'node:url';
const root='/root/src3', rq=createRequire(root+'/package.json'), im=async n=>import(pathToFileURL(rq.resolve(n)).href);
const {NodeIO}=await im('@gltf-transform/core'),{ALL_EXTENSIONS}=await im('@gltf-transform/extensions'),{MeshoptDecoder}=await im('meshoptimizer'); await MeshoptDecoder.ready;
const d=await new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder}).read(root+'/game/assets/units/HU_Footman.glb');
const out=[]; for(const n of d.getRoot().listNodes()){ if(n.getName()!=='LOD2')continue; for(const p of n.getMesh().listPrimitives()){const P=p.getAttribute('POSITION'),J=p.getAttribute('JOINTS_0'),W=p.getAttribute('WEIGHTS_0');const e=[],s=n.getScale(),t=n.getTranslation();for(let i=0;i<P.getCount();i++){const a=P.getElement(i,e).map((x,k)=>x),j=J.getElement(i,[]),w=W.getElement(i,[]);out.push([...a,...j,...w]);}}}
const sk=d.getRoot().listSkins()[0]; fs.writeFileSync('/root/anim/mesh.json',JSON.stringify({v:out,ib:Array.from(sk.getInverseBindMatrices().getArray())}));
const xs=out.map(v=>v[1]);console.log(out.length,out[0],Math.min(...xs),Math.max(...xs),Array.from(sk.getInverseBindMatrices().getArray()).slice(0,16));
