import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const dir='/root/w/site/', mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.webp':'image/webp'}; const s=http.createServer((q,r)=>{const f=dir+(q.url.split('?')[0].slice(1)||'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(8123);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const [w,h]=(process.argv[3]||'1280x720').split('x').map(Number); const p=await b.newPage({viewport:{width:w,height:h}}); p.setDefaultTimeout(200000);
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall/.test(m.text())&&console.log('['+m.type()+']',m.text().slice(0,900))); p.on('pageerror',e=>console.log('[pageerror]',e.stack));
await p.goto('http://localhost:8123/?still'); await p.waitForFunction('window.ready',null,{timeout:120000});

const r=await p.evaluate(()=>{ const o1={}; const L=[]; const sh=[]; probe.scene.traverse(o=>{ if(!o.isMesh)return; const c=o.onBeforeShadow; o.onBeforeShadow=function(...a){ sh.push([o.name||o.userData.name||'?', (o.geometry.index?.count||o.geometry.attributes.position.count)/3*(o.isInstancedMesh?o.count:1)|0]); c.apply(o,a);} });
 probe.look('kampf'); const i=probe.R.info; i.autoReset=false; probe.frame(.016); probe.arena.neu(); sh.length=0; i.reset(); probe.frame(.016); L.push(['summe',i.render.calls,i.render.triangles]);
 probe.scene.traverse(o=>{ if(o.name==='Werfer') L.push([o.parent.name||'-',o.userData.art,o.geometry.index.count/3,o.geometry.attributes.position.count,o.material.side]); });
 const g={}; for(const [n,t] of sh){ (g[n]??=[0,0])[0]++; g[n][1]+=t; } L.push(g); 
 // Hauptbild weit: Aufrufe je Stoff
 const M={}; probe.scene.traverse(o=>{ if(!o.isMesh)return; const b=o.onBeforeRender; o.onBeforeRender=function(...a){ const n=(o.geometry.userData.lod?.[1]?.name||o.name||'?')+'|'+(o.parent.name||'-'); M[n]=(M[n]||0)+1; b.apply(o,a);} }); probe.look('weit'); probe.frame(.016); for(const k in M) delete M[k]; i.reset(); probe.frame(0); L.push(['weit ruhig',i.render.calls]); L.push(Object.entries(M).sort((a,b)=>b[1]-a[1]).slice(0,45).join(' ')); return L; });
console.log(r.map(x=>JSON.stringify(x)).join('\n')); await b.close(); s.close(); process.exit();
