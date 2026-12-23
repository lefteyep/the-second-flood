// node tools/world/round2.mjs <ordner> [qualität] [nur,namen] [breite höhe]: feste Standorte im echten Spiel über tools/play.mjs, dazu Zeichenaufrufe und Dreiecke
import { spawnSync } from 'node:child_process'; import fs from 'node:fs';
const [dir = 'env/x', q = 'high', only = '', w = '1600', h = '900'] = process.argv.slice(2);
const V = [['mitte', 0, 2, 34], ['weit', 0, 6, 48], ['feld', -30, -34, 26], ['wiese', -58, 6, 36], ['rot', 58, 6, 36], ['schlucht', 34, 14, 40], ['rand', -66, 60, 44], ['arm', 27, 0, 27], ['kaserne', -56, -58, 40], ['orc', 56, -58, 40], ['mensch1', -68, 71, 23], ['mensch3', -68, -64, 27], ['orc3', 68, -64, 27]].filter(v => !only || only.split(',').includes(v[0]));
const js = `const V=${JSON.stringify(V)}; const i=window.__i=(window.__i??-1)+1, [n,x,z,h]=V[i], s=f.sim;
 document.getElementById('ui').style.display='none'; f.view.post.dynamic=false; if(!i){ f.view.setQuality('${q}'); s.barracks[0].tier=5; s.barracks[1].tier=3; s.barracks[2].tier=5; s.barracks[3].tier=3; }
 const c=f.view.cam; c.th=c.height=h; c.focus(x,z,true); setTimeout(()=>console.warn('WERTE '+n+' '+JSON.stringify({calls:f.view.stats.calls,tris:f.view.stats.tris,units:f.view.stats.drawn})),50);`;
const races = { 0: 'Human', 1: 'Human', 3: 'Orc', 4: 'Orc', 6: 'Orc', 7: 'Orc', 9: 'Human', 10: 'Human' }, t = V.map((v, i) => (75 + i * .6 + (v[0].match(/kas|orc|men/) ? 4 : 0)).toFixed(1));
const r = spawnSync('node', ['tools/play.mjs', dir, JSON.stringify({ races, race: 'Human', teamSize: 2, team: 0, quality: q }), t.join(','), w, h, js], { encoding: 'utf8', cwd: '/root/fw' }); console.log((r.stdout + r.stderr).split('\n').filter(l => !/^shots|^$/.test(l)).join('\n'));
V.forEach(([n], i) => { const p = `/root/fw/shots/${dir}/${+t[i]}.jpg`; if (fs.existsSync(p)) fs.renameSync(p, `/root/fw/shots/${dir}/${n}.jpg`); });
