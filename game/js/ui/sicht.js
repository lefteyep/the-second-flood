// Was darf der Spieler sehen? Unsichtbare Gegner tragen den Buff `invis`; mit `mark` (Dämmermal) sind sie trotzdem sichtbar.
const has = (u, id) => { for (const b of u.buffs || []) if (b.id === id) return true; return false; };
export const hiddenFrom = (u, team) => !!u && u.team !== team && !!u.buffs?.length && has(u, 'invis') && !has(u, 'mark');
