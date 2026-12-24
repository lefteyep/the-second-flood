// Texte der neuen Oberfläche. Zahlen kommen aus den Daten; {a} Wert der Stufe, {r} Radius, {w} Reichweite.
import { dec, num } from '../ui/dom.js';
import { ability, de, heroInfo, heroName, unitName, raceInfo } from '../ui/texts.js';
import { ABILITIES } from '../sim/abilities.js';
export { heroName, unitName };
export const RACES = {
  Human: { name: 'Menschen', art: 'Standhaft. Ihr Schildwall hält Pfeile und Bolzen ab.', light: '#2f5f9e', crest: 'Menschen', buy: 'Schildwall' },
  Orc: { name: 'Orcs', art: 'Wild. Verwundet schlagen sie schneller zu.', light: '#a8401a', crest: 'Orcs', buy: 'Blutrausch' },
  Elf: { name: 'Elfen', art: 'Flink. Sie weichen Angriffen aus.', light: '#9a5a22', crest: 'Elfen', buy: 'Blaettertanz' },
  Undead: { name: 'Untote', art: 'Zäh. Manche Gefallene stehen wieder auf.', light: '#5d5a78', crest: 'Untote', buy: 'Wiederkehr' },
};
export const raceOf = (data, r) => RACES[r] || { name: raceInfo(data, r).name, art: '', light: '#39505a', crest: 'Menschen', buy: 'Schildwall' };
export const FACE = { HE_Captain: 'yrsa', HE_StormMage: 'orvell', HE_WarPriest: 'tamrin', HE_Warlord: 'gorrak', HE_BladeDancer: 'shezra', HE_Shaman: 'urmok', HE_Warden: 'thessar', HE_Huntress: 'sunnive', HE_MothSeer: 'maelis', HE_GraveKing: 'hadrek', HE_Gaoler: 'morrin', HE_Mourner: 'selka' };
const HERO = {
  HE_Captain: 'Führt von vorn und stärkt alle Soldaten in ihrer Nähe.', HE_StormMage: 'Trifft ganze Gruppen aus der Ferne. Selbst zerbrechlich.', HE_WarPriest: 'Heilt und schützt die Truppen.',
  HE_Warlord: 'Geht mitten hinein. Je mehr Gegner, desto besser.', HE_BladeDancer: 'Springt Helden an und ist schnell wieder weg.', HE_Shaman: 'Totems, Feuer und Blutrausch für lange Kämpfe.',
  HE_Warden: 'Hält Gegner fest und zieht ihre Schläge auf sich.', HE_Huntress: 'Jagt Helden aus großer Entfernung.', HE_MothSeer: 'Heilt mehrere Verbündete zugleich und schläfert Gegner ein.',
  HE_GraveKing: 'Ruft Grabwächter und heilt sich an den Gefallenen.', HE_Gaoler: 'Zieht Helden heran und hält sie fest.', HE_Mourner: 'Verwirrt ganze Gruppen mit Nebel und Klage.',
};
export function heroText(data, id) { const i = heroInfo(data, id); return { name: i.name, title: i.title, text: HERO[id] || i.text }; }
const AB = {
  HE_Captain_Q: '{a} Schaden vor der Heldin. Getroffene sind 0,8 Sekunden betäubt.',
  HE_Captain_W: 'Verbündete in der Nähe laufen 6 Sekunden lang 20 % schneller und machen {a} % mehr Schaden.',
  HE_Captain_E: 'Verbündete in der Nähe haben {a} mehr Rüstung.',
  HE_Captain_R: 'Stürmt durch die Reihen. {a} Schaden an allen auf dem Weg.',
  HE_StormMage_Q: '{a} Schaden im Kreis. Getroffene sind 3 Sekunden lang 30 % langsamer.',
  HE_StormMage_W: 'Ein Blitz springt auf bis zu 5 Ziele. Das erste nimmt {a} Schaden, jedes weitere etwas weniger.',
  HE_StormMage_E: 'Die Helden deines Teams erholen Mana {a} % schneller.',
  HE_StormMage_R: 'Fünf Blitze schlagen nacheinander ein. Jeder macht {a} Schaden.',
  HE_WarPriest_Q: 'Heilt alle Verbündeten im Kreis um {a} Leben.',
  HE_WarPriest_W: 'Entfernt Zauber im Kreis und macht {a} Schaden an beschworenen Wesen.',
  HE_WarPriest_E: 'Soldaten in der Nähe heilen {a} Leben je Sekunde.',
  HE_WarPriest_R: 'Verbündete im Kreis sind {a} Sekunden lang unverwundbar.',
  HE_Warlord_Q: '{a} Schaden an allen Gegnern rundum.',
  HE_Warlord_W: 'Verbündete in der Nähe machen 6 Sekunden lang {a} % mehr Schaden. Gegner machen weniger.',
  HE_Warlord_E: 'Der Held nimmt {a} % weniger Schaden.',
  HE_Warlord_R: 'Reißt den Boden in einer Linie auf. {a} Schaden und 1,2 Sekunden Betäubung.',
  HE_BladeDancer_Q: 'Springt zum Ziel und macht {a} Schaden.',
  HE_BladeDancer_W: 'Zwei Trugbilder kämpfen 10 Sekunden mit und machen {a} % des Schadens.',
  HE_BladeDancer_E: '{a} % Chance auf doppelten Schaden bei jedem Schlag.',
  HE_BladeDancer_R: 'Acht schnelle Treffer auf Gegner rundum, je {a} Schaden.',
  HE_Shaman_Q: 'Stellt ein Totem auf, das 8 Sekunden lang schießt. {a} Schaden je Schuss.',
  HE_Shaman_W: 'Verbündete im Kreis greifen 8 Sekunden lang {a} % schneller an.',
  HE_Shaman_E: 'Gefallene Soldaten kämpfen mit {a} % Chance kurz weiter.',
  HE_Shaman_R: 'Der Boden brennt 6 Sekunden lang. {a} Schaden je Sekunde.',
  HE_Warden_Q: '{a} Schaden im Kreis. Wurzeln halten Gegner 1,5 Sekunden fest.',
  HE_Warden_W: 'Wer den Hüter im Nahkampf trifft, bekommt 6 Sekunden lang {a} % des Schadens zurück.',
  HE_Warden_E: 'Nach 6 Sekunden ohne Treffer schützt eine Harzschicht vor {a} Schaden.',
  HE_Warden_R: 'Der Hüter wurzelt 5 Sekunden und nimmt {a} % weniger Schaden. Alle Gegner in der Nähe müssen ihn angreifen.',
  HE_Huntress_Q: 'Der Pfeil fliegt über Soldaten hinweg und trifft den ersten Helden: {a} Schaden, ab 10 m die Hälfte mehr.',
  HE_Huntress_W: 'Weicht zurück und ist {a} Sekunden unsichtbar. Ein Angriff oder Zauber beendet das.',
  HE_Huntress_E: '{a} % mehr Schaden gegen Helden unter halbem Leben.',
  HE_Huntress_R: 'Markiert einen Helden 8 Sekunden lang. Er bleibt sichtbar und nimmt von allen {a} % mehr Schaden.',
  HE_MothSeer_Q: 'Ein Wirbel aus Dämmerlicht haftet 6 Sekunden am Ziel, {a} Schaden je Sekunde. Stirbt es, zieht er weiter.',
  HE_MothSeer_W: 'Ein Band aus Mondlicht springt zu bis zu 5 verletzten Verbündeten und heilt jeden um {a} Leben.',
  HE_MothSeer_E: 'Angriffe von Gegnern in der Nähe gehen zu {a} % daneben.',
  HE_MothSeer_R: 'Gegner im Kreis schlafen ein: Soldaten 4, Helden 2 Sekunden. Wer geweckt wird, nimmt {a} Schaden.',
  HE_GraveKing_Q: 'Ein Grabstein schlägt ein: {a} Schaden. Gegner werden 3 m weggestoßen.',
  HE_GraveKing_W: 'Ruft {a} Grabwächter für 20 Sekunden aus dem Boden.',
  HE_GraveKing_E: 'Fällt ein verbündeter Soldat in der Nähe, heilt der Held {a} Leben.',
  HE_GraveKing_R: 'Ein Trauerzug zieht geradeaus: {a} Schaden an Gegnern. Verbündete heilen die Hälfte davon.',
  HE_Gaoler_Q: 'Ein Haken trifft den ersten Gegner auf der Linie, macht {a} Schaden und zieht ihn heran.',
  HE_Gaoler_W: 'Kettet einen Helden 4 Sekunden an die Stelle. {a} Schaden, wenn er sich losreißen will.',
  HE_Gaoler_E: 'Getroffene Gegner werden 3 Sekunden lang {a} % schlechter geheilt.',
  HE_Gaoler_R: 'Zieht einen Helden 1,5 Sekunden unter die Erde und taucht weiter weg mit ihm auf. {a} Schaden.',
  HE_Mourner_Q: '{a} Schaden im Kreis. Getroffene Helden können 2 Sekunden nicht zaubern.',
  HE_Mourner_W: '6 Sekunden Nebel: Fernkämpfer darin treffen nur noch nah, Gegner sind {a} % langsamer.',
  HE_Mourner_E: 'Jede vierte Fähigkeit kostet kein Mana und wirkt {a} % stärker.',
  HE_Mourner_R: 'Gegner im Kreis gehen auf Selka zu, ohne anzugreifen. Am Ende nehmen sie {a} Schaden.',
};
/** Wie ability() der alten Oberfläche, mit den Texten von hier */
export function skill(data, hero, key, level = 1) {
  const a = ability(data, hero, key, level); if (!a) return null; const t = AB[hero + '_' + key]; let now = a.now, next = a.next;
  if (hero === 'HE_GraveKing' && key === 'W') { const v = l => String(Math.floor(+a.row.Amount1 + +a.row.AmountPerLevel * (l - 1))); now = v(level); next = v(level + 1); }
  a.passive = ABILITIES[hero]?.[key]?.aim === 'passive' || a.passive; if (t) a.text = t.replace('{a}', now).replace('{r}', dec(a.radius)).replace('{w}', dec(a.range)); a.now = now; a.next = next; return a;
}
const pct = (row, re, d) => { const m = re.exec(row?.EffectPerLevel || ''); return m ? dec(+m[1].replace(',', '.')) : d; };
/** Ein Kauf: Name, Wirkung, Preis, Stand. `soll` = was gekauft wird */
export function ware(data, p, what) {
  const U = data.upgrades || {}, price = p.costs?.[what] ?? null, level = { Weapon: p.weapon, Armor: p.armor, Racial: p.racial, HeroItem: p.items, Tier: p.tier }[what] || 0;
  if (what === 'Hero') return { name: 'Held zurückrufen', price, level: 0, max: 1, full: false, text: `${heroName(data, p.hero)} steht sofort wieder an deiner Kaserne.` };
  const row = what === 'Racial' ? U['Racial' + p.race] : U[what], max = what === 'Tier' ? 5 : row?.MaxLevel || 9, full = level >= max, r = { price, level, max, full };
  if (what === 'Tier') { const n = p.nextTierUnit && unitName(data, p.nextTierUnit), siege = data.units?.[p.nextTierUnit]?.Role === 'Siege';
    return { ...r, name: full ? 'Kaserne' : 'Kasernenstufe ' + (level + 1), text: full ? 'Deine Kaserne ist voll ausgebaut.' : siege ? `Alle ${data.match.siegeInterval} Sekunden kommt zusätzlich: ${n}.` : `Mit jeder Welle kommt jetzt auch: ${n || 'eine stärkere Einheit'}. Die Kaserne hält mehr aus.` }; }
  if (what === 'Weapon') return { ...r, name: 'Waffen', text: `Alle Soldaten machen ${pct(row, /([\d.,]+)\s*%/, '10')} % mehr Schaden. Wirkt sofort.` };
  if (what === 'Armor') return { ...r, name: 'Rüstung', text: `Neue Soldaten haben ${pct(row, /([\d.,]+)\s*%/, '8')} % mehr Leben.` };
  if (what === 'HeroItem') return { ...r, name: 'Heldengegenstand', text: `Dein Held wird ${pct(row, /([\d.,]+)\s*%\s*Heldenkraft/, '14')} % stärker` + (/Schaden/.test(row?.EffectPerLevel) ? ` und eigene Soldaten in seiner Nähe machen ${pct(row, /([\d.,]+)\s*%\s*Schaden/, '8')} % mehr Schaden.` : '.') };
  const e = de(row?.EffectPerLevel || ''), P = re => pct(row, re, '5');
  const T = { Human: `Neue Soldaten haben ${P(/([\d.,]+)\s*%/)} % mehr Leben.`, Orc: `Soldaten greifen ${P(/([\d.,]+)\s*%\s*Angr/)} % schneller an und machen ${pct(row, /([\d.,]+)\s*%\s*Schaden/, '3')} % mehr Schaden.`, Elf: `Alle Soldaten weichen ${P(/([\d.,]+)\s*%/)} % mehr Angriffen aus.`, Undead: `Gefallene stehen öfter wieder auf (${P(/([\d.,]+)\s*%/)} % mehr Chance).` };
  return { ...r, name: de(row?.DisplayDE || 'Volksfähigkeit'), text: T[p.race] || `Je Stufe: ${e}.` };
}
const minutes = s => (s % 60 ? num(Math.floor(s / 60)) + ' Minuten' : num(s / 60) === '1' ? '1 Minute' : num(s / 60) + ' Minuten');
export function tips(data) {
  const m = data?.match || {}, t = [`Die Mitte bringt jedem im Team ${dec(m.centerHoldBonusGoldPerSecond ?? 2.5)} Gold pro Sekunde.`, `Kasernen sind die ersten ${minutes(m.barracksInvulnerableUntil ?? 300)} unverwundbar. Nutze die Zeit für Gold und Erfahrung.`,
    'Wer auf der Brücke steht, wenn sie dreht, fährt mit.', 'Mit der Leertaste springt die Kamera zum letzten wichtigen Ereignis.', 'Waffen wirken sofort, Rüstung nur bei neuen Soldaten.',
    'Ein besiegter Held bringt viel Gold. Zieh dich zurück, bevor es deiner ist.', 'Fällt deine Kaserne, kämpft dein Held weiter.', 'Soldaten ohne Befehl ziehen von selbst zur Mitte und dann zum nächsten Gegner.'];
  if (m.burnStart) t.push(`Ab Minute ${Math.floor(m.burnStart / 60)} brennen die Kasernen${m.burnSparesCenter ? '. Nur wer die Mitte hält, bleibt verschont' : ''}.`); return t;
}
