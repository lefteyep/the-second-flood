// Alle Spieltexte zu Völkern, Helden und Fähigkeiten. Zahlen kommen aus den Daten, hier steht nur die Sprache.
// Fehlt ein Eintrag (neues Volk), wird aus den Daten ein brauchbarer Text gebaut.
import { T } from '../texte/index.js';
import { dec } from './dom.js';
export const GAME = { name: 'The Second Flood' };
const WORDS = { Schildstoss: 'Schildstoß', Fusssoldat: 'Fußsoldat', groesste: 'größte', groesser: 'größer', gross: 'groß', Stoss: 'Stoß', stoss: 'stoß', heisst: 'heißt', heiss: 'heiß', schiesst: 'schießt', reisst: 'reißt', Fuss: 'Fuß', weiss: 'weiß', Strasse: 'Straße' };
/** Schlüssel eines Datentextes in de.js und en.js */
export function schluessel(s) {
  s = String(s ?? ''); for (const k in WORDS) s = s.split(k).join(WORDS[k]);
  return s.replace(/(^|[^aeoqAEOQ])ue(?!ll)/g, '$1ü').replace(/ae/g, 'ä').replace(/oe/g, 'ö').replace(/\bUe/g, 'Ü').replace(/\bAe/g, 'Ä').replace(/\bOe/g, 'Ö').replace(/(\d)\.(\d)/g, '$1,$2');
}
export const de = s => T(schluessel(s));
export const RACES = {
  Human: { name: T('Menschen'), short: T('schützt vor Fernkämpfern'), passive: T('Fußsoldaten halten den Schild hoch und nehmen 20 % weniger Fernkampfschaden.'), style: T('Standfest. Stark in geschlossener Front.'), tint: '#2a4f96' },
  Orc: { name: T('Orcs'), short: T('schneller, wenn verwundet'), passive: T('Unter halbem Leben schlagen Orcs 20 % schneller zu.'), style: T('Wild. Stark im Ansturm und in langen Kämpfen.'), tint: '#8f2a18' },
};
const RACE_NAMES = { Elf: T('Elfen'), Undead: T('Untote'), Dwarf: T('Zwerge'), Nightelf: T('Nachtelfen'), Naga: T('Naga'), Demon: T('Dämonen') };
export function raceInfo(data, r) {
  const t = RACES[r] || {}, up = data?.upgrades?.['Racial' + r];
  return { id: r, name: t.name || de(data?.race?.[r]?.DisplayDE || RACE_NAMES[r] || r), passiveName: up?.DisplayDE ? de(up.DisplayDE) : t.passiveName || T('Volksfähigkeit'), short: t.short || de(up?.Note || ''), passive: t.passive || de(up?.Note || ''), style: t.style || '', tint: t.tint || '#39505a' };
}
export const HEROES = {
  HE_Captain: { role: T('Front'), text: T('Führt von vorn. Stärkt alle Soldaten in ihrer Nähe.') },
  HE_StormMage: { role: T('Fläche'), text: T('Trifft ganze Gruppen aus der Entfernung. Selbst zerbrechlich.') },
  HE_WarPriest: { role: T('Hilfe'), text: T('Heilt und schützt die Truppen. Macht jede Armee zäher.') },
  HE_Warlord: { role: T('Front'), text: T('Geht mitten hinein. Je mehr Gegner um ihn stehen, desto besser.') },
  HE_BladeDancer: { role: T('Heldenjagd'), text: T('Springt Helden an und ist wieder weg, bevor Hilfe kommt.') },
  HE_Shaman: { role: T('Fläche'), text: T('Totems, Feuer und Blutrausch. Stark, wo lange gekämpft wird.') },
};
// {a} Wert der Stufe, {r} Radius, {w} Reichweite
const AB = {
  HE_Captain_Q: T('{a} Schaden vor dem Helden. Getroffene sind 0,8 Sekunden betäubt.'),
  HE_Captain_W: T('Verbündete im Umkreis von {r} m laufen 6 Sekunden lang 20 % schneller und machen 10 % mehr Schaden.'),
  HE_Captain_E: T('Verbündete im Umkreis von {r} m haben {a} mehr Rüstung.'),
  HE_Captain_R: T('Stürmt bis zu {w} m durch die Reihen. {a} Schaden an allen auf dem Weg.'),
  HE_StormMage_Q: T('{a} Schaden im Kreis. Getroffene sind 3 Sekunden lang 30 % langsamer.'),
  HE_StormMage_W: T('Ein Blitz springt auf bis zu 5 Ziele und macht je {a} Schaden.'),
  HE_StormMage_E: T('Helden deines Teams im Umkreis von {r} m erholen Mana {a} % schneller.'),
  HE_StormMage_R: T('5 Einschläge in 4 Sekunden im Umkreis von {r} m. Jeder macht {a} Schaden.'),
  HE_WarPriest_Q: T('Heilt alle Verbündeten im Kreis um {a} Leben.'),
  HE_WarPriest_W: T('Entfernt Zauber im Kreis und macht {a} Schaden an beschworenen Wesen.'),
  HE_WarPriest_E: T('Soldaten im Umkreis von {r} m heilen {a} Leben je Sekunde.'),
  HE_WarPriest_R: T('Soldaten im Kreis sind 4 Sekunden lang unverwundbar.'),
  HE_Warlord_Q: T('{a} Schaden an allen Gegnern rundum.'),
  HE_Warlord_W: T('6 Sekunden lang: Verbündete machen 15 % mehr, Gegner im Umkreis 10 % weniger Schaden.'),
  HE_Warlord_E: T('Der Held nimmt {a} % weniger Schaden.'),
  HE_Warlord_R: T('Reißt den Boden auf {w} m Länge auf. {a} Schaden und 1,2 Sekunden Betäubung.'),
  HE_BladeDancer_Q: T('Springt zum Ziel und macht {a} Schaden.'),
  HE_BladeDancer_W: T('2 Trugbilder kämpfen 10 Sekunden mit und machen 30 % des Schadens.'),
  HE_BladeDancer_E: T('{a} % Chance auf doppelten Schaden bei jedem Schlag.'),
  HE_BladeDancer_R: T('8 schnelle Treffer auf Gegner im Umkreis von {r} m, je {a} Schaden.'),
  HE_Shaman_Q: T('Stellt ein Totem auf, das 8 Sekunden lang schießt. {a} Schaden je Schuss.'),
  HE_Shaman_W: T('Verbündete im Kreis greifen 8 Sekunden lang {a} % schneller an.'),
  HE_Shaman_E: T('Gefallene Soldaten kämpfen mit {a} % Chance kurz weiter.'),
  HE_Shaman_R: T('Der Boden brennt 6 Sekunden lang. {a} Schaden je Sekunde.'),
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
  if (!tpl) { tpl = de(r.TextDE || r.Effect).replace(/^passiv:\s*/i, ''); tpl = tpl.charAt(0).toUpperCase() + tpl.slice(1); if (!/[.!]$/.test(tpl)) tpl += '.'; if (+r.Amount1 && !tpl.includes('{a}')) tpl += T(' Wert: {a}.'); }
  return { key, name: de(r.DisplayDE), passive, text: fill(tpl, level), next: +r.AmountPerLevel ? dec(val(level + 1)) : null, now: dec(val(level)), cooldown: +r.Cooldown, mana: +r.Mana, range: +r.Range, radius: +r.Radius, row: r };
}
export const unitName = (data, t) => de(data?.units?.[t]?.DisplayDE || data?.heroes?.[t]?.DisplayDE || ({ SU_FireTotem: T('Feuertotem') })[t] || String(t).replace(/^\w\w_/, ''));
export const ITEMS = [[T('Königsklinge'), 'item_1'], [T('Smaragdring'), 'item_2'], [T('Sturmstiefel'), 'item_3'], [T('Runenamulett'), 'item_4'], [T('Donnerhammer'), 'item_5'], [T('Kriegskrone'), 'item_6']];
/** Zeilen im Ausbaufeld: Name, Wirkung, Preis, Stand */
export function shopRow(data, p, what) {
  const u = data?.upgrades || {}, price = p.costs?.[what] ?? null, lvl = { Weapon: p.weapon, Armor: p.armor, Racial: p.racial, HeroItem: p.items, Tier: p.tier }[what];
  const n = Array.isArray(lvl) ? lvl.length : lvl || 0;
  if (what === 'Hero') return { name: T('Held rufen'), price, icon: 'up_Hero', text: heroName(data, p.hero) + T(' betritt das Schlachtfeld.'), more: T('Der Held bleibt für das ganze Spiel. Fällt er, kommt er nach kurzer Zeit wieder.'), level: 0 };
  if (what === 'Hero2') return { name: p.h2 ? price == null ? heroName(data, p.h2.hero) : T('Zweiten Helden zurückholen') : T('Zweiter Held'), price, icon: 'up_Hero', level: 0, text: p.h2 ? T`${heroName(data, p.h2.hero)} kämpft für dich.` : T('Ein weiterer Held deines Volkes. Du steuerst beide.'), more: p.h2 ? T('Fällt er, kommt er nach kurzer Zeit wieder.') : T('Er beginnt mit gut der halben Stufe deines ersten Helden. F1 und F3 wechseln zwischen beiden.') };
  if (what === 'Tier') { const next = p.nextTierUnit && unitName(data, p.nextTierUnit), siege = data?.units?.[p.nextTierUnit]?.Role === 'Siege';
    return { name: price == null ? T('Kaserne voll ausgebaut') : T`Stufe ${n + 1}: ${next || T('neue Einheit')}`, price, icon: 'up_Tier', level: n, max: 5, text: price == null ? T('Mehr geht nicht.') : siege ? T`Alle ${data.match?.siegeInterval ?? 36} Sekunden kommt zusätzlich: ${next}.` : T`Mit jeder Welle kommt jetzt auch: ${next || T('eine stärkere Einheit')}.`, more: T('Die Kaserne wird größer und hält mehr aus.') }; }
  if (what === 'Racial') { const r = raceInfo(data, p.race), row = u['Racial' + p.race]; return { name: price == null ? r.passiveName : `${r.passiveName} ${n + 1}`, price, icon: 'up_Racial' + p.race, level: n, max: row?.MaxLevel || 3, text: T('Je Stufe: ') + de(row?.EffectPerLevel || '') .replace(/(\d)%/g, '$1' + T(' %')) + '.', more: r.passive }; }
  if (what === 'HeroItem') { const it = ITEMS[Math.min(n, 5)]; return { name: price == null ? T('Alle Gegenstände') : it[0], price, icon: price == null ? 'up_HeroItem' : it[1], level: n, max: 6, text: T('Der Held wird um 20 % stärker, eigene Soldaten in seiner Nähe machen 8 % mehr Schaden.'), more: T('Ein Gegenstand für den Helden. Es gibt sechs Plätze.') }; }
  const w = what === 'Weapon'; return { name: price == null ? (w ? T('Waffen') : T('Rüstung')) : `${w ? T('Waffen') : T('Rüstung')} ${n + 1}`, price, icon: 'up_' + what, level: n, max: u[what]?.MaxLevel || 9, text: w ? T('Alle Soldaten machen 11 % mehr Schaden.') : T('Neue Soldaten haben 9 % mehr Leben.'), more: w ? T('Wirkt sofort, auch bei Soldaten, die schon kämpfen.') : T('Wirkt bei allen Soldaten, die ab jetzt kommen.') };
}
export const DENIED = { gold: T('Nicht genug Gold'), mana: T('Nicht genug Mana'), cooldown: T('Noch nicht bereit'), max: T('Schon voll ausgebaut'), dead: T('Dein Held ist gefallen'), range: T('Zu weit weg'), level: T('Noch nicht gelernt'), passive: T('Diese Fähigkeit wirkt von allein'), hero: T('Dir fehlt noch der Held'), invulnerable: T('Die Kaserne ist noch geschützt'), stunned: T('Dein Held ist betäubt'), target: T('Hier gibt es kein Ziel'), barracks: T('Deine Kaserne steht nicht mehr'), early: T('Der zweite Held kommt ab Minute 5'), alive: T('Beide Helden kämpfen schon'), flut: T('Erst wenn das Wasser fort ist') };
/** Meldungen der zweiten Flut je Abschnitt: Überschrift, Zeile darunter */
export const FLUTTEXT = { zeichen: [T('Die Vögel fliehen nach Süden'), T('Etwas kommt aus dem Norden')], horn: [T('Im Norden bricht das Eis'), T('Bald schweigen die Waffen. Nutzt die Zeit.')], horizont: [T('Eine weiße Linie am Horizont'), T('Die Flut holt jedes Heer. Nur die Kasernen bleiben stehen.')], vorbei: [T('Das Wasser ist fort'), T('Alle beginnen im selben Augenblick neu')] };
export const BUFFS = { haste: T('Eile'), warcry: T('Kriegsschrei'), weaken: T('Geschwächt'), stun: T('Betäubt'), slow: T('Verlangsamt'), bless: T('Segen'), sanctuary: T('Unverwundbar'), bloodlust: T('Blutrausch') };
export const STREAK = { 2: T('Doppelschlag'), 3: T('Blutspur'), 4: T('Heldenbrecher'), 5: T('Unaufhaltsam'), 6: T('Schrecken der Brücke'), 7: T('Legende') };
export const TIPS = [
  T('Die Mitte bringt jedem im Team 2,5 Gold pro Sekunde. Dafür braucht ihr dort mehr als die Hälfte der Truppen.'),
  T('Kasernen sind die ersten 5 Minuten unverwundbar. Nutze die Zeit für Gold und Erfahrung.'),
  T('Die Brücke dreht alle 3 Minuten. Wer darauf steht, fährt mit.'),
  T('Mit der Leertaste springt die Kamera zum letzten wichtigen Ereignis.'),
  T('Hellebardiere sind stark gegen Reiter. Achte darauf, was der Gegner schickt.'),
  T('Waffen wirken sofort, Rüstung nur bei neuen Soldaten.'),
  T('Ein besiegter Held bringt viel Gold. Zieh dich zurück, bevor es deiner ist.'),
  T('Ab Minute 10 heilen Kasernen nicht mehr. Dann fallen sie immer schneller.'),
  T('Ab Minute 5 kannst du einen zweiten Helden kaufen und beide steuern.'),
  T('Fällt deine Kaserne, kämpft dein Held weiter. Verloren ist erst, wenn alle Kasernen im Team gefallen sind.'),
  T('Soldaten ohne Befehl ziehen von selbst zur Mitte und dann zum nächsten Gegner.'),
];
// Namen der Computerspieler je Volk
const NAMEN = {
  Human: ['Hartwin', 'Isolde', 'Mechthild', 'Volkmar', 'Gerlind', 'Osric', 'Eckhart', 'Konrad', 'Runa', 'Aldric', 'Hedda', 'Walram'],
  Orc: ['Urgash', 'Morgra', 'Drazhul', 'Skarn', 'Yagga', 'Brokk', 'Ruzga', 'Tharg', 'Vashka', 'Gromul', 'Zugrat', 'Harka'],
  Elf: ['Ithriel', 'Saelis', 'Vaedrin', 'Nyssa', 'Orelen', 'Lirath', 'Caeron', 'Ysmere', 'Thalanor', 'Elowen', 'Merisel', 'Aurien'],
  Undead: ['Mordrec', 'Vesna', 'Ansgar', 'Sabine', 'Corvin', 'Ulrike', 'Nerasch', 'Oswin', 'Leichart', 'Irmgard', 'Veit', 'Radomir'],
};
export const aiNames = race => [...(NAMEN[race] || NAMEN.Human)];
export const LEVELS = { easy: T('Leicht'), normal: T('Mittel'), hard: T('Schwer') };
