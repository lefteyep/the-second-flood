import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const dir='/root/w/site/', mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.webp':'image/webp'}; const s=http.createServer((q,r)=>{const f=dir+(q.url.split('?')[0].slice(1)||'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(8124);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const [w,h]=(process.argv[3]||'1280x720').split('x').map(Number); const p=await b.newPage({viewport:{width:w,height:h}}); p.setDefaultTimeout(200000);
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall/.test(m.text())&&console.log('['+m.type()+']',m.text().slice(0,900))); p.on('pageerror',e=>console.log('[pageerror]',e.stack));
await p.goto('http://localhost:8124/_weg.html'); await p.waitForFunction('window.ERG',null,{timeout:120000});
console.log(JSON.stringify(await p.evaluate(()=>window.ERG),null,1));
await b.close(); s.close();
