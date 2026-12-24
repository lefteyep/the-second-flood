// Baut die veröffentlichte Fassung: node tools/dist.mjs [ziel]. Ein lesbares game.js (nicht verkleinert), Geräusche in einer Datei, sonst dieselben Pfade.
import * as esbuild from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import os from 'node:os'; import zlib from 'node:zlib';
const G = path.resolve(import.meta.dirname, '../game'), D = path.resolve(process.argv[2] || '/home/claude/g'); fs.mkdirSync(D, { recursive: true });
const vendor = { name: 'v', setup(b) {
  b.onResolve({ filter: /^three$/ }, () => ({ path: G + '/vendor/three.module.js' })); b.onResolve({ filter: /^three\/addons\// }, a => ({ path: G + '/vendor/jsm/' + a.path.slice(13) }));
  b.onLoad({ filter: /game\/js\/.*\.js$/ }, a => ({ loader: 'js', contents: fs.readFileSync(a.path, 'utf8').replaceAll('import.meta.url', `new URL('${path.relative(G, a.path)}', document.baseURI).href`) }));
} };
await esbuild.build({ entryPoints: [G + '/js/main.js'], bundle: true, format: 'esm', outfile: D + '/game.js', plugins: [vendor], charset: 'utf8', legalComments: 'inline', logLevel: 'warning' });
const files = new Map(), put = (as, buf) => files.set(as, buf);
put('index.html', fs.readFileSync(G + '/index.html', 'utf8').replace(/<script type="importmap">.*?<\/script>\n/s, '').replace('./js/main.js', './game.js')); put('game.js', fs.readFileSync(D + '/game.js'));
const walk = d => fs.readdirSync(path.join(G, d), { withFileTypes: true }).forEach(e => { const p = d + '/' + e.name; if (e.isDirectory()) return p === 'assets/audio/sfx' || p === 'assets/audio/voice' ? 0 : walk(p); if (/\.md$/.test(p) || p === 'assets/audio/manifest.json') return; put(p, fs.readFileSync(path.join(G, p))); });
['css', 'data', 'assets'].forEach(walk);
// Solange der Schalter neueVoelker aus ist, bleiben die Dateien der drei neuen Völker (rund 95 MB) draußen; auch ?voelker=neu geht dann in der veröffentlichten Fassung nicht.
if (!process.env.FW_ALLE && !JSON.parse(files.get('data/browser_tuning.json')).neueVoelker) { const neu = /^assets\/(units\/(BH|DF|TS)_|(units(\/voll)?|ui\/art)\/(\w+_)?HE_(Iva|Anchor|Haldor|Tarek|Nara|Batur|Rauk|Hekka|Varga)\b|buildings\/(Bronzehorn|Tideshell|Dunefang)_|arena\/(bau_bronzehorn|bronzehorn_|land_(see|bronzehorn|duene)_)|ui\/art\/volk_(Bronzehorn|Tideshell|Dunefang)|ui\/karte-(tideshell|bronzehorn|dunefang)\.)/; for (const f of [...files.keys()]) if (neu.test(f)) files.delete(f); }
// Völker, die noch niemand wählen kann (PLAYABLE in main.js, Schalter neueVoelker): ihre Figuren und Bauten bleiben draußen. FW_ALLE=1 nimmt zum Testen alles mit
if (!process.env.FW_ALLE) { const an = JSON.parse(files.get('data/browser_tuning.json')).neueVoelker, spielbar = new Set([.../const PLAYABLE = \[(.*?)\]/.exec(fs.readFileSync(G + '/js/main.js', 'utf8'))[1].matchAll(/'(\w+)'/g)].map(m => m[1]).filter(r => an || !['Tideshell', 'Bronzehorn', 'Dunefang'].includes(r)));
  const zeilen = f => { const [k, ...z] = String(files.get(f)).replace(/^\uFEFF/, '').split(/\r?\n/).filter(Boolean).map(l => l.split(',')); return z.map(x => ({ name: x[k.indexOf('Name')], race: x[k.indexOf('Race')] })); }, weg = new Set([...zeilen('data/units.csv'), ...zeilen('data/heroes.csv')].filter(x => x.race && !spielbar.has(x.race)).map(x => x.name)), land = { Human: 'menschen', Orc: 'orcs', Elf: 'elfen', Undead: 'untote', Tideshell: 'see', Bronzehorn: 'bronzehorn', Dunefang: 'duene' };
  for (const f of [...files.keys()]) { const u = /^assets\/units\/(?:voll\/)?(\w+)\./.exec(f)?.[1], b = /^assets\/arena\/(?:bau|land)_([a-z]+)/.exec(f)?.[1]; if (weg.has(u) || (b && Object.entries(land).some(([r, n]) => n === b && !spielbar.has(r)))) files.delete(f); } }
// Figuren ohne fehlerMm entgehen der gemeinsamen Obergrenze für Dreiecke (render/crowd.js): node tools/fehlermm.mjs <datei>
for (const [as, b] of files) if (/^assets\/units\/\w+\.glb$/.test(as) && (j => j.nodes.some(n => /^LOD\d/.test(n.name) && n.mesh !== undefined && (n.extras ?? j.meshes[n.mesh].extras)?.fehlerMm === undefined))(JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))))) console.warn('WARNUNG', as, 'ohne fehlerMm, bitte tools/fehlermm.mjs laufen lassen');
// Reserve, die im normalen Spiel niemand lädt: die alte Arena und die alten Kasernen der Völker, deren Hallen in der neuen Arena stehen. Fehlt die neue Arena, zeigt das Spiel einfache Ersatzformen
for (const f of [...files.keys()]) if (/^assets\/(world\/|buildings\/(Human|Orc|Elf|Dunefang|Bronzehorn)_)/.test(f)) files.delete(f);
// Figuren und Arenadaten dicht packen (schlank.mjs). Das Ergebnis wird gemerkt, nur geänderte Dateien kosten wieder Zeit
{ const { schlank, dicht } = await import('./schlank.mjs'), M = path.join(os.tmpdir(), 'schlank-merker'), h = b => crypto.createHash('sha1').update(b).digest('hex'), wer = h(fs.readFileSync(import.meta.dirname + '/schlank.mjs')); fs.mkdirSync(M, { recursive: true });
  const merk = async (b, f) => { const p = path.join(M, h(wer + h(b))); if (!fs.existsSync(p)) { fs.writeFileSync(p + '.neu', await f(b)); fs.renameSync(p + '.neu', p); } return fs.readFileSync(p); };
  for (const [as, b] of [...files]) if (/^assets\/units\/.*\.glb$/.test(as)) { try { const s = await merk(b, schlank); if (s.length < b.length) files.set(as, s); } catch (e) { console.warn('WARNUNG', as, 'bleibt unverändert:', e.message); } }
    else if (/^assets\/arena\/form\/\w+\.bin$/.test(as)) files.set(as, zlib.gzipSync(b, { level: 9 }));
    else if (/^assets\/(arena\/(bau_\w+|lod|netze)|amboss\/(netze|magma))\.json$/.test(as)) { files.delete(as); files.set(as.replace('.json', '.bin'), await merk(b, dicht)); }
  files.set('game.js', Buffer.concat([Buffer.from('globalThis.FW_DICHT = true;\n'), files.get('game.js')])); }
const man = JSON.parse(fs.readFileSync(G + '/assets/audio/manifest.json')), parts = []; let off = 0; man.pack = {};
for (const f of fs.readdirSync(G + '/assets/audio/sfx').sort()) { const b = fs.readFileSync(G + '/assets/audio/sfx/' + f); man.pack['sfx/' + f] = [off, b.length]; parts.push(b); off += b.length; }
put('assets/audio/sfx.bin', Buffer.concat(parts));
const stimmen = new Map(), VD = G + '/assets/audio/voice'; // Stimmen: ein Paket je Volk und je Held, damit nur geladen wird, wer mitspielt
if (fs.existsSync(VD)) for (const f of fs.readdirSync(VD).sort()) { const n = 'stimmen_' + (/_de_\d+\.mp3$/.test(f) ? 'de_' : '') + (/^HE_[A-Za-z]+/.exec(f)?.[0] || f.split('_')[1]) + '.bin', b = fs.readFileSync(VD + '/' + f), q = stimmen.get(n) || stimmen.set(n, { off: 0, parts: [] }).get(n); man.pack['voice/' + f] = [q.off, b.length, n]; q.off += b.length; q.parts.push(b); }
for (const [n, q] of stimmen) put('assets/audio/' + n, Buffer.concat(q.parts));
 put('assets/audio/manifest.json', JSON.stringify(man));
const hf = path.resolve(import.meta.dirname, '../docs/published.json'), old = fs.existsSync(hf) ? JSON.parse(fs.readFileSync(hf)) : {}, now = {}, changed = []; let mb = 0;
for (const [as, b] of files) { const p = path.join(D, as); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, b); mb += Buffer.byteLength(b) / 1e6; now[as] = crypto.createHash('sha1').update(b).digest('hex'); if (old[as] !== now[as]) changed.push(as); }
fs.writeFileSync('/tmp/published-next.json', JSON.stringify(now)); const gone = Object.keys(old).filter(f => !now[f]);
console.log(files.size, 'Dateien', mb.toFixed(1), 'MB; geändert', changed.length, gone.length ? 'entfernen: ' + gone.join(' ') : ''); console.log(changed.join(' '));
// nach erfolgreichem Veröffentlichen: cp /tmp/published-next.json docs/published.json
