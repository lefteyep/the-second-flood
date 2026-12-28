// node einbau.mjs GAME IN.glb OUT.glb : movements into a Footman (all detail levels), packed, plus OUT.json for the game
import fs from 'node:fs'; import { execFileSync as x } from 'node:child_process';
const [game, src, out] = process.argv.slice(2), here = import.meta.dirname, env = { ...process.env, FW: game }, run = (...a) => x('node', a, { env, cwd: game, stdio: 'inherit' });
run(here + '/write.mjs', src, out, (process.env.BANK || here + '/out/footman.json')); run(game + '/tools/blender/kit/pack.mjs', out);
const B = JSON.parse(fs.readFileSync((process.env.BANK || here + '/out/footman.json'))), jp = src.replace(/glb$/, 'json'), J = fs.existsSync(jp) ? JSON.parse(fs.readFileSync(jp)) : {}, pick = k => Object.fromEntries(B.clips.filter(c => c[k]).map(c => [c.name, c[k]]));
Object.assign(J, { walkSpeed: pick('speed').walk, maxRate: 1.8, hitFrac: .41, speed: pick('speed'), hit: pick('hit'), deathLand: pick('land'), clips: Object.fromEntries(B.clips.map(c => [c.name, +((c.frames - 1) / B.fps).toFixed(4)])) }); fs.writeFileSync(out.replace(/glb$/, 'json'), JSON.stringify(J, null, 1)); console.log(out.replace(/glb$/, 'json'));
