// node tools/serve.mjs [port] -> liefert game/ aus
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(process.env.FW_ROOT || import.meta.dirname + '/../game'), port = +process.argv[2] || 8080;
const T = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', csv: 'text/csv', glb: 'model/gltf-binary', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', mp3: 'audio/mpeg', woff2: 'font/woff2' };
http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(root)) return r.writeHead(403).end(); if (f.endsWith('/')) f += 'index.html';
  fs.readFile(f, (e, d) => e ? r.writeHead(404).end() : r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' }).end(d)); }).listen(port, () => console.log('http://localhost:' + port));
