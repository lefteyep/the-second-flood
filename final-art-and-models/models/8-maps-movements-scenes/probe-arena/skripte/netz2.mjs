import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const dir='/root/w/site/', mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.webp':'image/webp'}; const s=http.createServer((q,r)=>{const f=dir+(q.url.split('?')[0].slice(1)||'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(8123);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const [w,h]=(process.argv[3]||'1280x720').split('x').map(Number); const p=await b.newPage({viewport:{width:w,height:h}}); p.setDefaultTimeout(200000);
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall/.test(m.text())&&console.log('['+m.type()+']',m.text().slice(0,900))); p.on('pageerror',e=>console.log('[pageerror]',e.stack));
await p.goto('http://localhost:8123/?still'); await p.waitForFunction('window.ready',null,{timeout:120000});


const r=await p.evaluate(()=>{ const N={}; probe.look('kampf'); probe.frame(.016); const w=[]; probe.scene.traverse(o=>{ if(o.name==='Werfer'&&o.userData.art==='dreh') w.push(o); }); const dreh=w[0].parent; const nm=new Map(Object.entries(probe.arena.GEO).map(([k,g])=>[g,k]));
 dreh.traverse(o=>{ if(!o.isMesh||!o.userData.wirft)return; const L=o.geometry.userData.lod,q=L?L[1]:o.geometry,t=(q.index?.count||q.attributes.position.count)/3*(o.isInstancedMesh?o.count:1); const k=(L?.[1]?.name||o.name||nm.get(o.geometry)||'?')+'|'+o.material.side; (N[k]??=[0,0])[0]+=t; N[k][1]++; }); return Object.entries(N).sort((a,b)=>b[1][0]-a[1][0]).slice(0,20); });
console.log(r.join('\n')); await b.close(); s.close(); process.exit();
