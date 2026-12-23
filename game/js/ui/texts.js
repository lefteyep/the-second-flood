// Alle Spieltexte zu Völkern, Helden und Fähigkeiten. Zahlen kommen aus den Daten, hier steht nur die Sprache.
// Fehlt ein Eintrag (neues Volk), wird aus den Daten ein brauchbarer Text gebaut.
import { dec } from './dom.js';
export const GAME = { name: 'Footmen', sub: 'Die Schlacht um die Drehbrücke' };
const WORDS = { Schildstoss: 'Schildstoß', Fusssoldat: 'Fußsoldat', groesste: 'größte', groesser: 'größer', gross: 'groß', Stoss: 'Stoß', stoss: 'stoß', heisst: 'heißt', heiss: 'heiß', schiesst: 'schießt', reisst: 'reißt', Fuss: 'Fuß', weiss: 'weiß', Strasse: 'Straße' };
export function de(s) {
  s = String(s ?? ''); for (const k in WORDS) s = s.split(k).join(WORDS[k]);
  return s.replace(/(^|[^aeoqAEOQ])ue(?!ll)/g, '$1ü').replace(/ae/g, 'ä').replace(/oe/g, 'ö').replace(/\bUe/g, 'Ü').replace(/\bAe/g, 'Ä').replace(/\bOe/g, 'Ö').replace(/(\d)\.(\d)/g, '$1,$2');
}
export const RACES = {
  Human: { name: 'Menschen', short: 'schützt vor Fernkämpfern', passive: 'Fußsoldaten halten den Schild hoch und nehmen 20 % weniger Fernkampfschaden.', style: 'Standfest. Stark in geschlossener Front.', tint: '#2a4f96' },
  Orc: { name: 'Orcs', short: 'schneller, wenn verwundet', passive: 'Unter halbem Leben schlagen Orcs 20 % schneller zu.', style: 'Wild. Stark im Ansturm und in langen Kämpfen.', tint: '#8f2a18' },
};
const RACE_NAMES = { Elf: 'Elfen', Undead: 'Untote', Dwarf: 'Zwerge', Nightelf: 'Nachtelfen', Naga: 'Naga', Demon: 'Dämonen' };
export function raceInfo(data, r) {
  const t = RACES[r] || {}, up = data?.upgrades?.['Racial' + r];
  return { id: r, name: t.name || de(data?.race?.[r]?.DisplayDE || RACE_NAMES[r] || r), passiveName: de(up?.DisplayDE || t.passiveName || 'Volksfähigkeit'), short: t.short || de(up?.Note || ''), passive: t.passive || de(up?.Note || ''), style: t.style || '', tint: t.tint || '#39505a' };
}
export const HEROES = {
  HE_Captain: { role: 'Front', text: 'Führt von vorn. Stärkt alle Soldaten in ihrer Nähe.' },
  HE_StormMage: { role: 'Fläche', text: 'Trifft ganze Gruppen aus der Entfernung. Selbst zerbrechlich.' },
  HE_WarPriest: { role: 'Hilfe', text: 'Heilt und schützt die Truppen. Macht jede Armee zäher.' },
  HE_Warlord: { role: 'Front', text: 'Geht mitten hinein. Je mehr Gegner um ihn stehen, desto besser.' },
  HE_BladeDancer: { role: 'Heldenjagd', text: 'Springt Helden an und ist wieder weg, bevor Hilfe kommt.' },
  HE_Shaman: { role: 'Fläche', text: 'Totems, Feuer und Blutrausch. Stark, wo lange gekämpft wird.' },
};
// {a} Wert der Stufe, {r} Radius, {w} Reichweite
const AB = {
  HE_Captain_Q: '{a} Schaden vor dem Helden. Getroffene sind 0,8 Sekunden betäubt.',
  HE_Captain_W: 'Verbündete im Umkreis von {r} m laufen 6 Sekunden lang 20 % schneller und machen 11 % mehr Schaden.',
  HE_Captain_E: 'Verbündete im Umkreis von {r} m haben {a} mehr Rüstung.',
  HE_Captain_R: 'Stürmt bis zu {w} m durch die Reihen. {a} Schaden an allen auf dem Weg.',
  HE_StormMage_Q: '{a} Schaden im Kreis. Getroffene sind 3 Sekunden lang 30 % langsamer.',
  HE_StormMage_W: 'Ein Blitz springt auf bis zu 5 Ziele und macht je {a} Schaden.',
  HE_StormMage_E: 'Helden deines Teams im Umkreis von {r} m erholen Mana {a} % schneller.',
  HE_StormMage_R: '5 Einschläge in 4 Sekunden im Umkreis von {r} m. Jeder macht {a} Schaden.',
  HE_WarPriest_Q: 'Heilt alle Verbündeten im Kreis um {a} Leben.',
  HE_WarPriest_W: 'Entfernt Zauber im Kreis und macht {a} Schaden an beschworenen Wesen.',
  HE_WarPriest_E: 'Soldaten im Umkreis von {r} m heilen {a} Leben je Sekunde.',
  HE_WarPriest_R: 'Soldaten im Kreis sind 4 Sekunden lang unverwundbar.',
  HE_Warlord_Q: '{a} Schaden an allen Gegnern rundum.',
  HE_Warlord_W: '6 Sekunden lang: Verbündete machen 15 % mehr, Gegner im Umkreis 10 % weniger Schaden.',
  HE_Warlord_E: 'Der Held nimmt {a} % weniger Schaden.',
  HE_Warlord_R: 'Reißt den Boden auf {w} m Länge auf. {a} Schaden und 1,2 Sekunden Betäubung.',
  HE_BladeDancer_Q: 'Springt zum Ziel und macht {a} Schaden.',
  HE_BladeDancer_W: '2 Trugbilder kämpfen 10 Sekunden mit und machen 30 % des Schadens.',
  HE_BladeDancer_E: '{a} % Chance auf doppelten Schaden bei jedem Schlag.',
  HE_BladeDancer_R: '8 schnelle Treffer auf Gegner im Umkreis von {r} m, je {a} Schaden.',
  HE_Shaman_Q: 'Stellt ein Totem auf, das 8 Sekunden lang schießt. {a} Schaden je Schuss.',
  HE_Shaman_W: 'Verbündete im Kreis greifen 8 Sekunden lang {a} % schneller an.',
  HE_Shaman_E: 'Gefallene Soldaten kämpfen mit {a} % Chance kurz weiter.',
  HE_Shaman_R: 'Der Boden brennt 6 Sekunden lang. {a} Schaden je Sekunde.',
};
export const heroName = (data, id) => de(data?.heroes?.[id]?.DisplayDE || id);
export function heroInfo(data, id) {
  const r = data?.heroes?.[id] || {}, t = HEROES[id] || {}, m = /^(.*?)\s*\((.*)\)\s*$/.exec(de(r.Role || ''));
  return { id, name: heroName(data, id), title: m ? m[1] : de(r.Role || ''), role: t.role || (m ? m[2] : ''), text: t.text || de(r.TextDE || ''), race: r.Race, row: r };
}
export function ability(data, hero, key, level = 1) {
  const r = data?.abilities?.[hero]?.[key]; if (!r) return null;
  const passive = !(+r.Cooldown), val = l => +r.Amount1 + (+r.AmountPerLevel || 0) * (Math.max(1, l) - 1);
  const fill = (s, l) => s.replace('{a}', dec(val(l))).replace('{r}', dec(+r.Radius)).replace('{w}', dec(+r.Range));
  let tpl = AB[hero + '_' + key];
  if (!tpl) { tpl = de(r.TextDE || r.Effect).replace(/^passiv:\s*/i, ''); tpl = tpl.charAt(0).toUpperCase() + tpl.slice(1); if (!/[.!]$/.test(tpl)) tpl += '.'; if (+r.Amount1 && !tpl.includes('{a}')) tpl += ' Wert: {a}.'; }
  return { key, name: de(r.DisplayDE), passive, text: fill(tpl, level), next: +r.AmountPerLevel ? dec(val(level + 1)) : null, now: dec(val(level)), cooldown: +r.Cooldown, mana: +r.Mana, range: +r.Range, radius: +r.Radius, row: r };
}
export const unitName = (data, t) => de(data?.units?.[t]?.DisplayDE || data?.heroes?.[t]?.DisplayDE || ({ SU_FireTotem: 'Feuertotem' })[t] || String(t).replace(/^\w\w_/, ''));
export const ITEMS = [['Königsklinge', 'item_1'], ['Smaragdring', 'item_2'], ['Sturmstiefel', 'item_3'], ['Runenamulett', 'item_4'], ['Donnerhammer', 'item_5'], ['Kriegskrone', 'item_6']];
/** Zeilen im Ausbaufeld: Name, Wirkung, Preis, Stand */
export function shopRow(data, p, what) {
  const u = data?.upgrades || {}, price = p.costs?.[what] ?? null, lvl = { Weapon: p.weapon, Armor: p.armor, Racial: p.racial, HeroItem: p.items, Tier: p.tier }[what];
  const n = Array.isArray(lvl) ? lvl.length : lvl || 0;
  if (what === 'Hero') return { name: 'Held rufen', price, icon: 'up_Hero', text: heroName(data, p.hero) + ' betritt das Schlachtfeld.', more: 'Der Held bleibt für das ganze Spiel. Fällt er, kommt er nach kurzer Zeit wieder.', level: 0 };
  if (what === 'Tier') { const next = p.nextTierUnit && unitName(data, p.nextTierUnit), siege = data?.units?.[p.nextTierUnit]?.Role === 'Siege';
    return { name: price == null ? 'Kaserne voll ausgebaut' : `Stufe ${n + 1}: ${next || 'neue Einheit'}`, price, icon: 'up_Tier', level: n, max: 5, text: price == null ? 'Mehr geht nicht.' : siege ? `Alle ${data.match?.siegeInterval ?? 36} Sekunden kommt zusätzlich: ${next}.` : `Mit jeder Welle kommt jetzt auch: ${next || 'eine stärkere Einheit'}.`, more: 'Die Kaserne wird größer und hält mehr aus.' }; }
  if (what === 'Racial') { const r = raceInfo(data, p.race), row = u['Racial' + p.race]; return { name: price == null ? r.passiveName : `${r.passiveName} ${n + 1}`, price, icon: 'up_Racial' + p.race, level: n, max: row?.MaxLevel || 3, text: 'Je Stufe: ' + de(row?.EffectPerLevel || '') .replace(/(\d)%/g, '$1 %') + '.', more: r.passive }; }
  if (what === 'HeroItem') { const it = ITEMS[Math.min(n, 5)]; return { name: price == null ? 'Alle Gegenstände' : it[0], price, icon: price == null ? 'up_HeroItem' : it[1], level: n, max: 6, text: 'Der Held wird um 20 % stärker.', more: 'Ein Gegenstand für den Helden. Es gibt sechs Plätze.' }; }
  const w = what === 'Weapon'; return { name: price == null ? (w ? 'Waffen' : 'Rüstung') : `${w ? 'Waffen' : 'Rüstung'} ${n + 1}`, price, icon: 'up_' + what, level: n, max: u[what]?.MaxLevel || 9, text: w ? 'Alle Soldaten machen 11 % mehr Schaden.' : 'Neue Soldaten haben 9 % mehr Leben.', more: w ? 'Wirkt sofort, auch bei Soldaten, die schon kämpfen.' : 'Wirkt bei allen Soldaten, die ab jetzt kommen.' };
}
export const DENIED = { gold: 'Nicht genug Gold', mana: 'Nicht genug Mana', cooldown: 'Noch nicht bereit', max: 'Schon voll ausgebaut', dead: 'Dein Held ist gefallen', range: 'Zu weit weg', level: 'Noch nicht gelernt', passive: 'Diese Fähigkeit wirkt von allein', hero: 'Dir fehlt noch der Held', invulnerable: 'Die Kaserne ist noch geschützt', stunned: 'Dein Held ist betäubt', target: 'Hier gibt es kein Ziel', barracks: 'Deine Kaserne steht nicht mehr' };
export const BUFFS = { haste: 'Eile', warcry: 'Kriegsschrei', weaken: 'Geschwächt', stun: 'Betäubt', slow: 'Verlangsamt', bless: 'Segen', sanctuary: 'Unverwundbar', bloodlust: 'Blutrausch' };
export const STREAK = { 2: 'Doppelschlag', 3: 'Blutspur', 4: 'Heldenbrecher', 5: 'Unaufhaltsam', 6: 'Schrecken der Brücke', 7: 'Legende' };
export const TIPS = [
  'Die Mitte bringt jedem im Team 2,5 Gold pro Sekunde. Dafür braucht ihr dort mehr als die Hälfte der Truppen.',
  'Kasernen sind die ersten 5 Minuten unverwundbar. Nutze die Zeit für Gold und Erfahrung.',
  'Die Brücke dreht alle 3 Minuten. Wer darauf steht, fährt mit.',
  'Mit der Leertaste springt die Kamera zum letzten wichtigen Ereignis.',
  'Hellebardiere sind stark gegen Reiter. Achte darauf, was der Gegner schickt.',
  'Waffen wirken sofort, Rüstung nur bei neuen Soldaten.',
  'Ein besiegter Held bringt viel Gold. Zieh dich zurück, bevor es deiner ist.',
  'Ab Minute 14 heilen Kasernen nicht mehr. Dann entscheidet der letzte Angriff.',
  'Fällt deine Kaserne, kämpft dein Held weiter. Verloren ist erst, wenn alle Kasernen im Team gefallen sind.',
  'Soldaten ohne Befehl ziehen von selbst zur Mitte und dann zum nächsten Gegner.',
];
export const AI_NAMES = ['Hartwin', 'Isolde', 'Ragnar', 'Mechthild', 'Volkmar', 'Gerlind', 'Osric', 'Thyra', 'Baldur', 'Sigrun', 'Eckhart', 'Wulfhild', 'Dragan', 'Freya', 'Konrad', 'Runa'];
export const LEVELS = { easy: 'Leicht', normal: 'Mittel', hard: 'Schwer' };
