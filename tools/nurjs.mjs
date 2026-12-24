// Nur game.js bauen, gleiche Einstellungen wie dist.mjs: node tools/nurjs.mjs <game-Ordner> <Zieldatei>
import * as esbuild from 'esbuild'; import fs from 'node:fs'; import path from 'node:path';
const G = path.resolve(process.argv[2]), Z = path.resolve(process.argv[3]);
const vendor = { name: 'v', setup(b) {
  b.onResolve({ filter: /^three$/ }, () => ({ path: G + '/vendor/three.module.js' })); b.onResolve({ filter: /^three\/addons\// }, a => ({ path: G + '/vendor/jsm/' + a.path.slice(13) }));
  b.onLoad({ filter: /game\/js\/.*\.js$/ }, a => ({ loader: 'js', contents: fs.readFileSync(a.path, 'utf8').replaceAll('import.meta.url', `new URL('${path.relative(G, a.path)}', document.baseURI).href`) }));
} };
await esbuild.build({ entryPoints: [G + '/js/main.js'], bundle: true, format: 'esm', outfile: Z, plugins: [vendor], charset: 'utf8', legalComments: 'inline', logLevel: 'warning', absWorkingDir: path.dirname(G) });
fs.writeFileSync(Z, 'globalThis.FW_DICHT = true;\n' + fs.readFileSync(Z, 'utf8'));
