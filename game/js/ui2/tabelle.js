// Tabelle aller Spieler: Übersicht (Tab) und Spielende
import { h, num } from '../ui/dom.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
import { face } from './teile.js';
import { heroName } from './texte.js';
export function table(sim, data, me) {
  let team = -1; const rows = [];
  for (const p of [...sim.players].filter(Boolean).sort((a, b) => a.slot - b.slot)) {
    const b = sim.barracks.find(x => x.slot === p.slot), u = sim.units.get(p.heroId), first = p.team !== team; team = p.team;
    rows.push(h('tr' + (p.slot === me ? '.ich' : '') + (first ? '.neu' : '') + (b?.alive ? '' : '.weg'), { style: { '--c': TEAM_COLORS[p.team] } },
      h('td', h('i', { title: 'Team ' + TEAM_NAMES[p.team] }), p.hero ? face(p.hero) : h('span.nurheer'), h('span', p.name, h('small', p.hero ? heroName(data, p.hero) : 'Nur Heer'))),
      h('td', u?.level ?? p.heroLevel ?? '–'), h('td', num(p.kills || 0)), h('td', num(p.heroKills || 0)), h('td', num(p.deaths || 0)), h('td', num(p.goldEarned || 0)), h('td', b?.alive ? `${Math.ceil(b.hp / b.maxHp * 100)} %` : 'gefallen')));
  }
  return h('table.stand', h('thead', h('tr', ['Spieler', 'Stufe', 'Truppen besiegt', 'Helden besiegt', 'Tode', 'Gold', 'Kaserne'].map(t => h('th', t)))), h('tbody', rows));
}
