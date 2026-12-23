// PNG der Lage: node tools/sim/map.mjs <seed> <size> <t1,t2,...> <out.png> [halbeBreite]   (mehrere Zeitpunkte nebeneinander)
import sharp from 'sharp'; import { getData, createSim, roster } from '../../tests/sim/lib.mjs'; import { OBSTACLES, TEAM_COLORS, walkable } from '../../game/js/shared/map.js';
export async function dump(frames, out, half = 80, px = 640) {
  const parts = frames.map((f, i) => `<g transform="translate(${(i % 3) * px},${Math.floor(i / 3) * px}) scale(${px / 2 / half}) translate(${half},${half})">${f}</g>`).join('');
  await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${px * Math.min(3, frames.length)}" height="${px * Math.ceil(frames.length / 3)}"><rect width="100%" height="100%" fill="#222"/>${parts}</svg>`)).png().toFile(out);
}
export function frame(sim, half = 80) {
  let g = `<g><clipPath id="c${sim.tickCount}"><rect x="${-half}" y="${-half}" width="${2 * half}" height="${2 * half}"/></clipPath><g clip-path="url(#c${sim.tickCount})"><rect x="-80" y="-80" width="160" height="160" fill="#5a5648"/><circle r="45" fill="#15202b"/><g transform="rotate(${sim.bridge.angle * 57.29578})"><rect x="-46" y="-6" width="92" height="12" fill="#7a7058"/><rect y="-46" x="-6" height="92" width="12" fill="#7a7058"/></g><circle r="16" fill="#7a7058"/><circle r="3.4" fill="#38a"/>`;
  for (const o of OBSTACLES) g += `<circle cx="${o.x}" cy="${o.z}" r="${o.r}" fill="#2e4a2c"/>`;
  for (const b of sim.barracks) g += `<circle cx="${b.x}" cy="${b.z}" r="5.5" fill="${b.alive ? TEAM_COLORS[b.team] : '#333'}" stroke="#000" stroke-width=".4"/><text x="${b.x - 3}" y="${b.z + 1}" font-size="3" fill="#fff">${Math.round(b.hp)}</text>`;
  for (const z of sim.zones) g += `<circle cx="${z.x}" cy="${z.z}" r="${z.radius}" fill="#f80" opacity=".3"/>`;
  for (const u of sim.units.values()) g += `<circle cx="${u.x}" cy="${u.z}" r="${u.radius}" fill="${TEAM_COLORS[u.team]}" stroke="${u.kind === 'hero' ? '#fff' : u.state === 'attack' ? '#000' : u.state === 'idle' ? '#aaa' : 'none'}" stroke-width=".22"/><line x1="${u.x}" y1="${u.z}" x2="${u.x + u.dx * 1.1}" y2="${u.z + u.dz * 1.1}" stroke="${u.melee ? '#fff' : '#f0f'}" stroke-width=".18"/>`;
  return g + `<text x="${-half + 2}" y="${-half + 6}" font-size="${half / 16}" fill="#fff">${sim.time.toFixed(1)} s ${sim.bridge.state} n=${sim.units.size}</text></g></g>`;
}
if (process.argv[1].endsWith('map.mjs')) {
  const [, , seed = 1, size = 3, ts = '30,120,240', out = 'shots/sim/map.png', half = 80] = process.argv, d = await getData(), s = createSim({ data: d, seed: +seed, teamSize: +size, players: roster(d, { size: +size, seed: +seed }) }), F = [];
  for (const t of ts.split(',')) { while (s.time < +t && !s.over) s.tick([]); F.push(frame(s, +half)); } await dump(F, out, +half);
}
