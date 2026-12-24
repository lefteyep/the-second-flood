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
  Elf: { short: T('weicht Angriffen aus'), passive: T('12 % der normalen Angriffe gehen an einfachen Soldaten vorbei.'), style: T('Flink. Stark aus der Entfernung und mit Hinterhalten.'), tint: '#24505a' },
  Undead: { short: T('manche Gefallene stehen wieder auf'), passive: T('18 % der gefallenen einfachen Soldaten stehen noch einmal mit 30 % Leben auf.'), style: T('Zäh. Stark, wo viele fallen.'), tint: '#4a3566' },
  Tideshell: { short: T('zäh gegen Fernkämpfer'), passive: T('Schildsoldaten nehmen 15 % weniger Fernkampfschaden.'), style: T('Zäh und langsam. Bei Flut schieben sie Gegner weg, bei Ebbe ziehen sie sie heran.'), tint: '#1f5a63', ersatz: true },
  Bronzehorn: { short: T('mehr Leben, mehr Schaden'), passive: T('Maskenkrieger nehmen 10 % weniger Fernkampfschaden.'), style: T('Immer unterwegs. Ihr Zeltochse zieht mit, und neue Truppen kommen aus seinem Lager.'), tint: '#5b4a2c', ersatz: true },
  Dunefang: { short: T('schneller, wenn verwundet'), passive: T('Unter halbem Leben greifen Dunefang 15 % schneller an.'), style: T('Ein Rudel auf der Jagd. Umzingelte Beute nimmt mehr Schaden.'), tint: '#7a4520' },
};
const RACE_NAMES = { Elf: T('Elfen'), Undead: T('Untote'), Dwarf: T('Zwerge'), Nightelf: T('Nachtelfen'), Naga: T('Naga'), Demon: T('Dämonen') };
export function raceInfo(data, r) {
  const t = RACES[r] || {}, up = data?.upgrades?.['Racial' + r];
  return { id: r, name: t.name || de(data?.race?.[r]?.DisplayDE || RACE_NAMES[r] || r), passiveName: up?.DisplayDE ? de(up.DisplayDE) : t.passiveName || T('Volksfähigkeit'), short: t.short || de(up?.Note || ''), passive: t.passive || de(up?.Note || ''), style: t.style || '', tint: t.tint || '#39505a', ersatz: !!t.ersatz };
}
export const HEROES = {
  HE_Captain: { role: T('Front'), text: T('Führt von vorn. Stärkt alle Soldaten in ihrer Nähe.') },
  HE_StormMage: { role: T('Fläche'), text: T('Trifft ganze Gruppen aus der Entfernung. Selbst zerbrechlich.') },
  HE_WarPriest: { role: T('Hilfe'), text: T('Heilt und schützt die Truppen. Macht jede Armee zäher.') },
  HE_Warlord: { role: T('Front'), text: T('Geht mitten hinein. Je mehr Gegner um ihn stehen, desto besser.') },
  HE_BladeDancer: { role: T('Heldenjagd'), text: T('Springt Helden an und ist wieder weg, bevor Hilfe kommt.') },
  HE_Shaman: { role: T('Fläche'), text: T('Totems, Feuer und Blutrausch. Stark, wo lange gekämpft wird.') },
  HE_Warden: { role: T('Front'), text: T('Hält Gegner mit Wurzeln fest und zieht ihre Schläge auf sich.') },
  HE_Huntress: { role: T('Heldenjagd'), text: T('Jagt Helden aus großer Entfernung und verschwindet wieder.') },
  HE_MothSeer: { role: T('Magie und Heilung'), text: T('Heilt mehrere Verbündete zugleich und schläfert Gegner ein.') },
  HE_GraveKing: { role: T('Front'), text: T('Ruft Grabwächter und heilt sich an den Gefallenen.') },
  HE_Gaoler: { role: T('Heldenjagd'), text: T('Zieht Helden heran und hält sie fest.') },
  HE_Mourner: { role: T('Fläche und Kontrolle'), text: T('Verwirrt ganze Gruppen mit Nebel und Klage.') },
  HE_Iva: { role: T('Heldenjagd'), text: T('Zieht einzelne Gegner mit der Harpune aus der Reihe.') },
  HE_Anchor: { role: T('Front und Schutz'), text: T('Hält Gegner fest und schützt alle, die hinter ihm stehen.') },
  HE_Tarek: { role: T('Front'), text: T('Der Häuptling geht voran und gibt seinen Leuten Schilde aus Bernstein.') },
  HE_Nara: { role: T('Sturm'), text: T('Reitet mit gesenkter Lanze durch die Reihen.') },
  HE_Rauk: { role: T('Front'), text: T('Treibt das Rudel an und springt mitten in die Gegner.') },
  HE_Hekka: { role: T('Fläche'), text: T('Schwingt eine schwere Kugel an der Kette. Stark gegen dichte Gruppen.') },
  HE_Batur: { role: T('Hilfe und Kontrolle'), text: T('Schlägt ein Lager auf, in dem alle heilen, und nagelt Gegner am Boden fest.') },
  HE_Haldor: { role: T('Fläche und Kontrolle'), text: T('Sein Horn stößt bei Flut alle weg und zieht sie bei Ebbe heran.') },
  HE_Varga: { role: T('Heldenjagd'), text: T('Hält einen Gegner im Netz, bis das Rudel da ist.') },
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
  HE_Warden_Q: T('{a} Schaden im Kreis. Wurzeln halten Gegner 1,5 Sekunden fest.'),
  HE_Warden_W: T('Wer den Hüter im Nahkampf trifft, bekommt 6 Sekunden lang {a} % des Schadens zurück.'),
  HE_Warden_E: T('Nach 6 Sekunden ohne Treffer schützt eine Harzschicht vor {a} Schaden.'),
  HE_Warden_R: T('Der Hüter wurzelt 5 Sekunden und nimmt {a} % weniger Schaden. Alle Gegner in der Nähe müssen ihn angreifen.'),
  HE_Huntress_Q: T('Der Pfeil fliegt über Soldaten hinweg und trifft den ersten Helden: {a} Schaden, ab 10 m die Hälfte mehr.'),
  HE_Huntress_W: T('Weicht zurück und ist {a} Sekunden unsichtbar. Ein Angriff oder Zauber beendet das.'),
  HE_Huntress_E: T('{a} % mehr Schaden gegen Helden unter halbem Leben.'),
  HE_Huntress_R: T('Markiert einen Helden 8 Sekunden lang. Er bleibt sichtbar und nimmt von allen {a} % mehr Schaden.'),
  HE_MothSeer_Q: T('Ein Wirbel aus Dämmerlicht haftet 6 Sekunden am Ziel, {a} Schaden je Sekunde. Stirbt es, zieht er weiter.'),
  HE_MothSeer_W: T('Ein Band aus Mondlicht springt zu bis zu 5 verletzten Verbündeten und heilt jeden um {a} Leben.'),
  HE_MothSeer_E: T('Angriffe von Gegnern in der Nähe gehen zu {a} % daneben.'),
  HE_MothSeer_R: T('Gegner im Kreis schlafen ein: Soldaten 4, Helden 2 Sekunden. Wer geweckt wird, nimmt {a} Schaden.'),
  HE_GraveKing_Q: T('Ein Grabstein schlägt ein: {a} Schaden. Gegner werden 3 m weggestoßen.'),
  HE_GraveKing_W: T('Ruft {a} Grabwächter für 20 Sekunden aus dem Boden.'),
  HE_GraveKing_E: T('Fällt ein verbündeter Soldat in der Nähe, heilt der Held {a} Leben.'),
  HE_GraveKing_R: T('Ein Trauerzug zieht geradeaus: {a} Schaden an Gegnern. Verbündete heilen die Hälfte davon.'),
  HE_Gaoler_Q: T('Ein Haken trifft den ersten Gegner auf der Linie, macht {a} Schaden und zieht ihn heran.'),
  HE_Gaoler_W: T('Kettet einen Helden 4 Sekunden an die Stelle. {a} Schaden, wenn er sich losreißen will.'),
  HE_Gaoler_E: T('Getroffene Gegner werden 3 Sekunden lang {a} % schlechter geheilt.'),
  HE_Gaoler_R: T('Zieht einen Helden 1,5 Sekunden unter die Erde und taucht weiter weg mit ihm auf. {a} Schaden.'),
  HE_Mourner_Q: T('{a} Schaden im Kreis. Getroffene Helden können 2 Sekunden nicht zaubern.'),
  HE_Mourner_W: T('6 Sekunden Nebel: Fernkämpfer darin treffen nur noch nah, Gegner sind {a} % langsamer.'),
  HE_Mourner_E: T('Jede vierte Fähigkeit kostet kein Mana und wirkt {a} % stärker.'),
  HE_Mourner_R: T('Gegner im Kreis gehen auf Selka zu, ohne anzugreifen. Am Ende nehmen sie {a} Schaden.'),
  HE_Iva_Q: T('Die Harpune trifft den ersten Gegner bis {w} m weit, macht {a} Schaden und zieht ihn heran.'),
  HE_Iva_W: T('{a} Schaden an allen Gegnern im Umkreis von {r} m. Stößt sie 1,5 m weg.'),
  HE_Iva_E: T('Nach 6 Sekunden ohne Treffer wächst eine Schale. Sie fängt {a} Schaden ab.'),
  HE_Iva_R: T('Eine Welle läuft {w} m geradeaus. {a} Schaden an Gegnern, Verbündete auf dem Weg werden etwas geheilt.'),
  HE_Anchor_Q: T('Wirft den Anker {w} m weit. {a} Schaden, Getroffene sind 2,5 Sekunden lang 40 % langsamer.'),
  HE_Anchor_W: T('Verbündete im Umkreis von {r} m nehmen 6 Sekunden lang {a} % weniger Schaden.'),
  HE_Anchor_E: T('Verbündete im Umkreis von {r} m haben {a} mehr Rüstung.'),
  HE_Anchor_R: T('Zieht alle Gegner im Umkreis von {r} m heran. {a} Schaden und 1 Sekunde Betäubung.'),
  HE_Tarek_Q: T('{a} Schaden in einem breiten Bogen vor dem Helden. Getroffene sind 1,5 Sekunden langsamer.'),
  HE_Tarek_W: T('Verbündete im Umkreis von {r} m tragen 6 Sekunden lang einen Schild aus Bernstein. Er fängt {a} Schaden ab.'),
  HE_Tarek_E: T('Der Held nimmt {a} % weniger Schaden.'),
  HE_Tarek_R: T('Die Axt spaltet den Boden auf {w} m Länge. {a} Schaden und 1,2 Sekunden Betäubung.'),
  HE_Nara_Q: T('Stürmt bis zu {w} m durch die Reihen. {a} Schaden an allen auf dem Weg.'),
  HE_Nara_W: T('Stößt mit der Lanze zu. {a} Schaden an allen Gegnern in einer Linie von {w} m.'),
  HE_Nara_E: T('Verbündete Soldaten im Umkreis von {r} m laufen {a} % schneller.'),
  HE_Nara_R: T('Der Ochse stampft dreimal. Jedes Mal {a} Schaden und 0,5 Sekunden Betäubung im Umkreis von {r} m.'),
  HE_Rauk_Q: T('Verbündete im Umkreis von {r} m laufen 6 Sekunden lang 15 % schneller und machen {a} % mehr Schaden.'),
  HE_Rauk_W: T('Rammt sich bis zu {w} m durch die Reihen. {a} Schaden, Gegner werden 2 m weggestoßen.'),
  HE_Rauk_E: T('{a} % mehr Schaden gegen Helden unter halbem Leben.'),
  HE_Rauk_R: T('Springt bis zu {w} m weit. Bei der Landung {a} Schaden und 1,2 Sekunden Betäubung im Umkreis von {r} m.'),
  HE_Hekka_Q: T('Die Kugel fliegt an der Kette {w} m weit. {a} Schaden und 0,5 Sekunden Betäubung.'),
  HE_Hekka_W: T('{a} Schaden an allen Gegnern im Umkreis von {r} m. Stößt sie 1 m weg.'),
  HE_Hekka_E: T('Wen Hekka trifft, der wird 3 Sekunden lang {a} % schlechter geheilt.'),
  HE_Hekka_R: T('Drei Drehungen mit je 30 % des Schadens, dann ein Sprung bis {w} m. Die Landung macht {a} Schaden.'),
  HE_Batur_Q: T('Trifft den ersten Gegner bis {w} m weit. {a} Schaden und 1,5 Sekunden festgenagelt. Gegner daneben nehmen die Hälfte.'),
  HE_Batur_W: T('Vier Pflöcke stecken ein Viereck ab. Verbündete darin heilen in 6 Sekunden {a} Leben.'),
  HE_Batur_E: T('Verbündete im Umkreis von {r} m nehmen {a} % weniger Schaden aus der Ferne.'),
  HE_Batur_R: T('Moschusochsen rennen {w} m weit durch die Reihen. {a} Schaden und 0,6 Sekunden Betäubung.'),
  HE_Haldor_Q: T('{a} Schaden vor dem Helden. Flut stößt Getroffene 3 m weg, Ebbe zieht sie heran.'),
  HE_Haldor_W: T('Wasser steigt 5 Sekunden lang im Kreis. {a} Schaden je Sekunde, Gegner darin sind 40 % langsamer.'),
  HE_Haldor_E: T('Nach jedem Wechsel von Ebbe und Flut macht der Held 8 Sekunden lang {a} % mehr Schaden.'),
  HE_Haldor_R: T('Drei Wellen im Umkreis von {r} m, jede macht {a} Schaden. Flut stößt weg, Ebbe zieht heran.'),
  HE_Varga_Q: T('{a} Schaden. Das Netz hält einen Gegner 1,2 Sekunden fest, markierte Beute 2 Sekunden.'),
  HE_Varga_W: T('Springt bis zu {w} m hinter einen Gegner und stößt zu. {a} Schaden, Gegner daneben nehmen 75 % davon.'),
  HE_Varga_E: T('Läuft {a} % schneller auf Helden zu, die unter halbem Leben sind.'),
  HE_Varga_R: T('Fünf Stöße auf einen Helden, jeder macht {a} Schaden. Fällt er dabei, ist die Fähigkeit sofort wieder bereit.'),
};
export const heroName = (data, id) => de(data?.heroes?.[id]?.DisplayDE || id);
export function heroInfo(data, id) {
  const r = data?.heroes?.[id] || {}, t = HEROES[id] || {}, m = /^(.*?)\s*\((.*)\)\s*$/.exec(de(r.Role || ''));
  return { id, name: heroName(data, id), title: m ? m[1] : de(r.Role || ''), role: t.role || (m ? m[2] : ''), text: t.text || de(r.TextDE || ''), race: r.Race, row: r };
}
export function ability(data, hero, key, level = 1) {
  const r = data?.abilities?.[hero]?.[key]; if (!r) return null;
  const passive = !(+r.Cooldown), roh = l => +r.Amount1 + (+r.AmountPerLevel || 0) * (Math.max(1, l) - 1), val = hero === 'HE_GraveKing' && key === 'W' ? l => Math.floor(roh(l)) : roh; // ganze Grabwächter
  const fill = (s, l) => s.replace('{a}', dec(val(l))).replace('{r}', dec(+r.Radius)).replace('{w}', dec(+r.Range));
  let tpl = AB[hero + '_' + key];
  if (!tpl) { tpl = de(r.TextDE || r.Effect).replace(/^passiv:\s*/i, ''); tpl = tpl.charAt(0).toUpperCase() + tpl.slice(1); if (!/[.!]$/.test(tpl)) tpl += '.'; if (+r.Amount1 && !tpl.includes('{a}')) tpl += T(' Wert: {a}.'); }
  return { key, name: de(r.DisplayDE), passive, text: fill(tpl, level), next: +r.AmountPerLevel ? dec(val(level + 1)) : null, now: dec(val(level)), cooldown: +r.Cooldown, mana: +r.Mana, range: +r.Range, radius: +r.Radius, row: r };
}
export const unitName = (data, t) => de(data?.units?.[t]?.DisplayDE || data?.heroes?.[t]?.DisplayDE || ({ SU_FireTotem: T('Feuertotem'), SU_Zeltochse: T('Zeltochse') })[t] || String(t).replace(/^\w\w_/, ''));
export const ITEMS = [[T('Königsklinge'), 'item_1'], [T('Smaragdring'), 'item_2'], [T('Sturmstiefel'), 'item_3'], [T('Runenamulett'), 'item_4'], [T('Donnerhammer'), 'item_5'], [T('Kriegskrone'), 'item_6']];
/** Zeilen im Ausbaufeld: Name, Wirkung, Preis, Stand */
export function shopRow(data, p, what) {
  const u = data?.upgrades || {}, price = p.costs?.[what] ?? null, lvl = { Weapon: p.weapon, Armor: p.armor, Racial: p.racial, HeroItem: p.items, Tier: p.tier }[what];
  const n = Array.isArray(lvl) ? lvl.length : lvl || 0;
  if (what === 'Hero') return { name: T('Held rufen'), price, icon: 'up_Hero', text: heroName(data, p.hero) + T(' betritt das Schlachtfeld.'), more: T('Der Held bleibt für das ganze Spiel. Fällt er, kommt er nach kurzer Zeit wieder.'), level: 0 };
  if (what === 'Hero2') return { name: p.h2 ? price == null ? heroName(data, p.h2.hero) : T('Zweiten Helden zurückholen') : T('Zweiter Held'), price, icon: 'up_Hero', level: 0, text: p.h2 ? T`${heroName(data, p.h2.hero)} kämpft für dich.` : T('Ein weiterer Held deines Volkes. Du steuerst beide.'), more: p.h2 ? T('Fällt er, kommt er nach kurzer Zeit wieder.') : T('Er beginnt mit gut der halben Stufe deines ersten Helden. F1 und F3 wechseln zwischen beiden.') };
  if (what === 'Tier') { const next = p.nextTierUnit && unitName(data, p.nextTierUnit), siege = data?.units?.[p.nextTierUnit]?.Role === 'Siege';
    return { name: price == null ? T('Kaserne voll ausgebaut') : T`Stufe ${n + 1}: ${next || T('neue Einheit')}`, price, icon: 'up_Tier' + p.race, level: n, max: 5, text: price == null ? T('Mehr geht nicht.') : siege ? T`Alle ${data.match?.siegeInterval ?? 36} Sekunden kommt zusätzlich: ${next}.` : T`Mit jeder Welle kommt jetzt auch: ${next || T('eine stärkere Einheit')}.`, more: T('Die Kaserne wird größer und hält mehr aus.') }; }
  if (what === 'Racial') { const r = raceInfo(data, p.race), row = u['Racial' + p.race]; return { name: price == null ? r.passiveName : `${r.passiveName} ${n + 1}`, price, icon: 'up_Racial' + p.race, level: n, max: row?.MaxLevel || 3, text: T('Je Stufe: ') + de(row?.EffectPerLevel || '') .replace(/(\d)%/g, '$1' + T(' %')) + '.', more: r.passive }; }
  if (what === 'HeroItem') { const it = ITEMS[Math.min(n, 5)]; return { name: price == null ? T('Alle Gegenstände') : it[0], price, icon: price == null ? 'up_HeroItem' : it[1], level: n, max: 6, text: T('Der Held wird um 20 % stärker, eigene Soldaten in seiner Nähe machen 8 % mehr Schaden.'), more: T('Ein Gegenstand für den Helden. Es gibt sechs Plätze.') }; }
  const w = what === 'Weapon'; return { name: price == null ? (w ? T('Waffen') : T('Rüstung')) : `${w ? T('Waffen') : T('Rüstung')} ${n + 1}`, price, icon: 'up_' + what, level: n, max: u[what]?.MaxLevel || 9, text: w ? T('Alle Soldaten machen 11 % mehr Schaden.') : T('Neue Soldaten haben 9 % mehr Leben.'), more: w ? T('Wirkt sofort, auch bei Soldaten, die schon kämpfen.') : T('Wirkt bei allen Soldaten, die ab jetzt kommen.') };
}
export const DENIED = { gold: T('Nicht genug Gold'), mana: T('Nicht genug Mana'), cooldown: T('Noch nicht bereit'), max: T('Schon voll ausgebaut'), dead: T('Dein Held ist gefallen'), range: T('Zu weit weg'), level: T('Noch nicht gelernt'), passive: T('Diese Fähigkeit wirkt von allein'), hero: T('Dir fehlt noch der Held'), invulnerable: T('Die Kaserne ist noch geschützt'), stunned: T('Dein Held ist betäubt'), target: T('Hier gibt es kein Ziel'), barracks: T('Deine Kaserne steht nicht mehr'), early: T('Der zweite Held kommt ab Minute 5'), alive: T('Beide Helden kämpfen schon'), flut: T('Erst wenn das Wasser fort ist'), cd: T('Noch nicht bereit') };
/** Volksbefehle der Tasten T und C. zahl(P) liefert die Werte aus den Regeln; sagen = Meldung bei Ablehnung; ziel = danach einen Gegner anklicken */
export const SONDERTEXT = {
  lager: [
    { id: 'lager', key: 'T', name: T('Lager aufschlagen'), kurz: T('Lager'), text: P => T`Der Zeltochse bleibt stehen. Neue Truppen kommen dann aus dem Lager statt aus der Kaserne. Verbündete im Umkreis von ${dec(P.lager.healRadius)} m heilen dort schneller.`, mehr: T('Der Ochse muss nah beim Helden sein, nicht in der Mitte, nicht an der Schlucht und nicht vor einer Kaserne der Gegner.'), pause: P => P.lager.cooldown, sagen: { target: T('Hier ist kein Platz für das Lager'), weit: T('Der Zeltochse ist zu weit weg'), mitte: T('In der Mitte geht das nicht'), dead: T('Der Zeltochse ist nicht da') } },
    { id: 'stampede', key: 'C', name: T('Ochsensturm'), kurz: T('Sturm'), text: P => T`Nahkämpfer im Umkreis von ${dec(P.sturm.radius)} m stürmen ${dec(P.sturm.dur)} Sekunden lang los, ${Math.round((P.sturm.speed - 1) * 100)} % schneller. Ihr erster Schlag trifft doppelt und stößt weg.`, mehr: '', pause: P => P.sturm.cooldown, sagen: {} },
  ],
  flut: [
    { id: 'flut', key: 'T', name: T('Gezeiten wenden'), kurz: T('Gezeiten'), text: P => T`Bei Flut schieben Schützen und Helden die Gegner weg. Bei Ebbe zieht jeder Treffer sie heran. Alle ${dec(P.flut.period)} Sekunden wechselt es von selbst.`, mehr: T('Die Taste wendet die Gezeiten sofort.'), pause: P => P.flut.callCd, sagen: {} },
    { id: 'wall', key: 'C', name: T('Schildwall'), kurz: T('Schilde'), text: P => T`Nahkämpfer im Umkreis von ${dec(P.wand.radius)} m heben ${dec(P.wand.dur)} Sekunden lang die Schilde. Sie nehmen ${Math.round((1 - P.wand.take) * 100)} % weniger Schaden und gehen langsamer.`, mehr: '', pause: P => P.wand.cooldown, sagen: {} },
  ],
  beute: [
    { id: 'beute', key: 'T', name: T('Beute markieren'), kurz: T('Beute'), ziel: true, text: P => T`Danach einen Gegner anklicken. Dein Team macht ${dec(P.beute.time)} Sekunden lang bis zu ${Math.round(P.beute.bonus * 100)} % mehr Schaden an ihm, je mehr ihr ihn umzingelt.`, mehr: P => T`Fällt die Beute, heilt das Rudel. Entkommt sie, wird es ${dec(P.beute.slowDur)} Sekunden lang langsamer.`, pause: P => P.beute.cooldown, sagen: { target: T('Klicke einen Gegner in der Nähe deiner Truppen an') } },
  ],
};
/** Meldungen der zweiten Flut je Abschnitt: Überschrift, Zeile darunter */
export const FLUTTEXT = { zeichen: [T('Die Vögel fliehen nach Süden'), T('Etwas kommt aus dem Norden')], horn: [T('Im Norden bricht das Eis'), T('Bald schweigen die Waffen. Nutzt die Zeit.')], horizont: [T('Eine weiße Linie am Horizont'), T('Die Flut holt jedes Heer. Nur die Kasernen bleiben stehen.')], vorbei: [T('Das Wasser ist fort'), T('Alle beginnen im selben Augenblick neu')] };
export const BUFFS = { haste: T('Eile'), warcry: T('Kriegsschrei'), weaken: T('Geschwächt'), stun: T('Betäubt'), slow: T('Verlangsamt'), bless: T('Segen'), sanctuary: T('Unverwundbar'), bloodlust: T('Blutrausch'), rudel: T('Ruf des Rudels'), leitochse: T('Leitochse'), schweresee: T('Schwere See'), stampede: T('Ochsensturm'), shieldwall: T('Schildwall'), zelt: T('Dickes Zelt'), flutkraft: T('Alte Seebeine'), witterung: T('Witterung') };
export const STREAK = { 2: T('Doppelschlag'), 3: T('Blutspur'), 4: T('Heldenbrecher'), 5: T('Unaufhaltsam'), 6: T('Schrecken der Brücke'), 7: T('Legende') };
/** Die ersten Ladebilder eines neuen Spielers: das Wichtigste zuerst */
export const TIPS_ANFANG = [
  T('Du gewinnst, wenn alle Kasernen der anderen Teams gefallen sind. Soldaten kommen von allein, du führst sie.'),
  T('Rechtsklick bewegt deinen Helden. F2 wählt dein ganzes Heer, A und ein Klick lässt es angreifen.'),
  T('Dein Held lernt seine Fähigkeiten von allein. Du setzt sie mit Q, W und R ein, E wirkt immer.'),
];
export const TIPS = [
  T('Nahe an der eigenen Kaserne heilt dein Held schnell und bekommt Mana zurück.'),
  T('Taste 5 holt einen gefallenen Helden sofort zurück, wenn dein Gold reicht.'),
  T('Greife Kasernen mit dem ganzen Heer an. Ihr Turm ist stark gegen einzelne Angreifer.'),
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
  Tideshell: ['Runar', 'Marit', 'Joris', 'Sigrun', 'Tjark', 'Hallveig', 'Enno', 'Ragna', 'Skeggi', 'Wiebke', 'Eyvind', 'Dagny'],
  Bronzehorn: ['Batu', 'Saran', 'Temur', 'Oyuna', 'Jorek', 'Altan', 'Mirka', 'Dorji', 'Tuya', 'Boran', 'Ildiko', 'Kesh'],
  Dunefang: ['Zakkar', 'Sahiri', 'Morrak', 'Tiruk', 'Yezra', 'Karrash', 'Nimra', 'Dhuul', 'Razeen', 'Okkat', 'Shurra', 'Harrak'],
  Undead: ['Mordrec', 'Vesna', 'Ansgar', 'Sabine', 'Corvin', 'Ulrike', 'Nerasch', 'Oswin', 'Leichart', 'Irmgard', 'Veit', 'Radomir'],
};
export const aiNames = race => [...(NAMEN[race] || NAMEN.Human)];
export const LEVELS = { easy: T('Leicht'), normal: T('Mittel'), hard: T('Schwer') };

/** Schlachtfelder der Auswahl. id wie in main.js und ?karte=, '' = Sonnenuhr; offen = freier Boden ohne Schlucht und Drehbrücke. Zeiten aus sim/hammer.js, hafen.js, nacht.js, ochse.js, glocke.js, kiefer.js, schwinge.js */
export const FELDER = [
  { id: '', name: T('Die Sonnenuhr'), heim: T('Gehört keinem Volk'), ort: T('Der alte Tempel, über dem der Tag stehen geblieben ist. Vier Arme führen über die Schlucht in die Mitte.'), was: T('Die Brücke dreht sich'), regel: T('Alle 3 Minuten dreht sich die Brücke und verbindet andere Wege.'), wege: T('Schlucht mit Brücken und Randwegen. Gut für die erste Schlacht.') },
  { id: 'falke', name: T('Die Schwingen von Falkenmark'), heim: T`Heimat: ${'Steelcrown'}`, ort: T('Das Feld liegt auf dem Rücken eines riesigen Falken aus Stahl.'), was: T('Der Falke breitet die Schwingen aus'), regel: T('Zuerst nach 1:30, dann alle 3 Minuten: Zwei Wege aus Federn liegen 40 Sekunden über dem Abgrund. Rasseln die Federn, lauf herunter, sonst wirst du abgeworfen.'), wege: T('Schlucht mit Brücken, zeitweise zwei schnelle Wege im Westen und Osten.') },
  { id: 'amboss', name: T('Der Amboss des Mittags'), heim: T`Heimat: ${'Greentusk'}`, ort: T('Eine Schmiede über flüssigem Gestein. In der Mitte liegt der Amboss.'), was: T('Der Hammer fällt'), regel: T('Alle 3 Minuten schlägt der Hammer in die Mitte. 12 Sekunden vorher warnt er. Wer dann noch dort steht, wird getroffen.'), wege: T('Schlucht mit Brücken, die sich weiter drehen.') },
  { id: 'hirsch', name: T('Der schlaflose Hirsch'), heim: T`Heimat: ${'Silentwing'}`, ort: T('Ein heller Hof mit stillen Teichen unter einem riesigen Hirsch.'), was: T('Es wird Nacht'), regel: T('Etwa alle 3 Minuten schließt der Hirsch die Augen. 20 Sekunden lang siehst du Gegner nur aus der Nähe oder im Mondlicht.'), wege: T('Offener Boden, keine Schlucht und keine Brücke.'), offen: true },
  { id: 'glocke', name: T('Der erste König'), heim: T`Heimat: ${'Nightsworn'}`, ort: T('Der Deckel eines Königsgrabs. Darüber hängt die Mitternachtsglocke.'), was: T('Die Glocke schlägt zwölf'), regel: T('Alle 3 Minuten läutet sie. Mit dem zwölften Schlag stehen bis zu 12 Gefallene auf und kämpfen für das Team, das die meisten Kämpfer in der Mitte hat.'), wege: T('Schlucht mit Brücken, die sich weiter drehen.') },
  { id: 'hafen', name: T('Der Hafen des Gezeitenkönigs'), heim: T`Heimat: ${'Tideshell'}`, ort: T('Ein trockener Hafen hinter der Seemauer, an der ein riesiger Krebs reißt.'), was: T('Das Meer bricht durch'), regel: T('Etwa alle 2 Minuten schießt ein Strom quer über das Feld und reißt alle mit bis zur Ecke gegenüber.'), wege: T('Offener Boden, keine Schlucht und keine Brücke.'), offen: true },
  { id: 'ochse', name: T('Der wandernde Berg'), heim: T`Heimat: ${'Bronzehorn'}`, ort: T('Ein Lager aus Bohlen auf dem Rücken eines riesigen Moschusochsen.'), was: T('Der Ochse strauchelt'), regel: T('Etwa alle 3 Minuten neigt sich das Deck 10 Sekunden lang zu einer Ecke. Alle rutschen bergab.'), wege: T('Offener Boden, keine Schlucht und keine Brücke.'), offen: true },
  { id: 'kiefer', name: T('Der heulende Kiefer'), heim: T`Heimat: ${'Dunefang'}`, ort: T('Wüstensand im Unterkiefer eines riesigen Wolfs.'), was: T('Die Zähne schließen sich'), regel: T('Alle 2,5 Minuten sperren Fangzähne die Mitte für 15 Sekunden ein. Beute im Maul bringt doppelt Gold, und das Team mit der meisten Beute wird danach stärker und schneller.'), wege: T('Offener Boden, keine Schlucht und keine Brücke.'), offen: true },
];
