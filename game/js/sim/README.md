# Simulation

Deterministisch, 20 Ticks je Sekunde, ohne DOM. Dieselben Startwerte und Befehle ergeben überall denselben `sim.hash()`.

## Kopflos starten
```js
// node, Datei im Ordner tests/sim
import { getData, createSim, roster } from './lib.mjs';
const data = await getData();
const sim = createSim({ data, seed: 7, teamSize: 3, bridge: true, players: roster(data, { size: 3, seed: 7, ai: 'normal' }) });
while (!sim.over) { sim.tick([]); for (const e of sim.events) if (e.type === 'barracksDown') console.log(sim.time, e); }
console.log(sim.winner, sim.hash());
```
Im Browser: `loadData()` ohne Argument lädt `game/data/` selbst; `loadData(name => Promise<string>)` für eigene Lader.
Spieler dürfen zusätzlich `persona` haben (`tech|weapons|hero|siege|balanced`, sonst zufällig).

## Dateien
`sim.js` Takt, Kampf, Bewegung, Befehle · `nav.js` Flussfelder, Sichtlinien, Karte · `abilities.js` Tabellen (Fähigkeiten, Volksfähigkeiten, Geschosse) · `effects.js` Wirkungsarten · `ai.js` Computergegner und automatischer Vormarsch · `data.js` Lader · `detmath.js`.

## Ergänzungen zum Vertrag
- Der Held wird im ersten Tick automatisch gekauft (2000 - 1900 = 100 Gold übrig). `costs.Hero` ist nur gesetzt, solange der Held tot ist: `buy Hero` belebt ihn dann sofort wieder.
- Befehl `{p, t:'ai', level:'easy'|'normal'|'hard'|null}` gibt einen Platz an den Computer (z. B. Verbindungsabbruch) oder zurück. Befehle für Computerplätze werden ignoriert.
- `rally` ohne x,z löscht den Sammelpunkt. `attack` darf auch eine Kaserne als `target` haben (Kasernen-ids kommen aus demselben Zähler wie Einheiten).
- `cast` außer Reichweite: der Held läuft hin und zaubert dann; danach nimmt er den alten Befehl wieder auf. Während der Vorwarnzeit gegebene Befehle werden danach ausgeführt.
- `denied.reason`: gold, max, dead, cooldown, mana, level, invulnerable, stunned, passive, alive, target (kein passendes Ziel, z. B. Fessel ohne Helden), flut (während der Flut gehorcht niemand).
- `gold.reason`: kill, heroKill, shutdown (Serie beendet), assist, barracks. Das laufende Einkommen erzeugt kein Ereignis.
- `hit` hat zusätzlich `spell`. Schaden vom Turm: `id` = Kaserne, Geschoss `towerbolt`, `type:'tower'`. `death` hat `clone`.
- `shoot.id` = Schütze (Einheit oder Kaserne). Geschosse leben nach dem Einschlag noch einen Tick (h = 1).
- Dreht die Brücke, bekommen alle, die darauf stehen, x/z und dx/dz mitgedreht. `bridge.angle` wächst immer weiter; `bridge.index` zählt 45-Grad-Schritte. Nur im Ruhezustand liegen die Arme auf einem Vielfachen von 45 Grad.
- `players[].stats` = { damage, hero (Schaden durch den Helden), heroDamage (Schaden an Helden), barracksDamage, heal }, dazu `streak`, `lost` (verlorene Soldaten), `spent`.
- Einheiten: `clone` (Trugbild, `type` ist der Heldenname), `raised` (wiederbelebt), `fixed` (Totem), `until` (Ablaufzeit), `target` (id), `melee`.

- Neues Ereignis `burn{}` und Wert `sim.burning`: ab `match.burnStart` (18 min) verlieren alle Kasernen Leben, außer denen des Teams, das die Mitte hält. Die Oberfläche soll das ankündigen ("Die Kasernen brennen. Haltet die Mitte!"). `barracksDown.by` ist dann der letzte Angreifer oder -1.
- `upgradeCost`, `data.match`, `data.units` usw. enthalten schon die Feinwerte. Anzeigen deshalb immer aus `sim.data` lesen, nie aus der CSV.
- Neue Ereignisse: `dodge{target, id, miss}` (Schlag ging daneben: `miss` = Angreifer geblendet, sonst ausgewichen) und `rise{id}` (untoter Soldat steht wieder auf, folgt auf sein `spawn`; Einheit hat `returned`, ihr zweiter Tod gibt kein Gold).
- Unsichtbar: Einheit trägt den Buff `invis`. Zeigen nur für das eigene Team (durchscheinend), oder wenn sie auch `mark` trägt. Unsichtbare Helden greifen nicht von selbst an; ein eigener Angriff oder Zauber beendet es.
- Zauberziele: `abilitySpec(data, held, taste)` aus abilities.js liefert `aim` = self, dir, point, unit, ally oder passive; `heroOnly` = nur Helden.
- Bei Linien ist `radius` die halbe Breite (Erdspalter 3 m, Falkensturm 6 m, Totenzug 8 m).
- Gleiche Verstärkungen (gleiche id; Sammelruf und Kriegsschrei teilen sich den Schadensbonus) addieren sich nicht, je Wert zählt die stärkste. Schaden über Zeit addiert sich immer.
- Schaden durch Zauber ist immer `Magic`, Angriffe von Helden `Normal`. Volle Erfahrung für einen Heldenkill bekommt jeder im Team, auch wer gerade tot ist.
- `units` in den Feinwerten bleibt leer, `abilities` enthält nur Ausgleichswerte einzelner Helden. Sonst gelten die CSV-Werte, auch die abgeschalteten Zuwächse je Stufe von Sammelruf, Kriegsschrei, Heiliger Zuflucht und Trugbild.
- `sim.query(x,z,r)` liefert alle Einheiten im Umkreis (für Anzeigen und KI).

## Feinwerte (game/data/browser_tuning.json)
Wird beim Laden über die Dateien gelegt; fehlt die Datei, gelten CSV und match.json.
| Block | Wirkung |
| --- | --- |
| match | überschreibt match.json. Neu: `spawnPerWaveBySize`, `barracksHealthBySize` (je Teamgröße), `finalPhaseGrowth` (Zuwachs je Minute), `burnStart`, `burnPerSecond`, `burnGrowthPerMinute`, `burnSparesCenter` (Team in der Mitte bleibt verschont) |
| units / heroes / upgrades | je Name einzelne Spalten; `*` = alle. Einheiten kennen zusätzlich `Splash` (Radius des Rundumschlags) |
| heroes.Power | Heldenstärke: Wurzel davon auf Leben, Leben je Stufe und Schaden; Fähigkeiten skalieren mit |
| raceBySize | Volksausgleich je Teamgröße auf Leben und Schaden der Soldaten (Wurzel). Achtung: `sim.data` zeigt die Werte ohne diesen Ausgleich; die echten Werte ergeben sich mit `players[slot].scale` |
| abilities | Schlüssel `<Held>_<Taste>`, einzelne Spalten |
| racials | je Volk `{per:{}, trait:{}}`, siehe RACIALS in abilities.js |
| ai | wie ai.json: `levels`, `personas` |
| match.flut | die zweite Flut: `an` (Schalter), `chance` (0.11: etwa eine von 15 Schlachten), `von`/`bis` (Spielzeit in s), `teams` (so viele müssen noch stehen), `vorsprung` (führt ein Team klarer, kommt keine Flut), `sturm`. Erzwingen zum Ansehen: `index.html?flut=60` (nur gegen Computer) |
| sim | alle Werte aus `DEFAULTS` in sim.js: `heroItem`, `itemSetBonus` (alle sechs Plätze voll, je Teamgröße), `weaponCurve`/`armorCurve` (quadratischer Zuschlag je Stufe), `itemAura` (Schaden naher Soldaten je Gegenstand), `supportBySize` (Heilung und Auren je Teamgröße), `bounty`, `streakGold`, `aggro` ... |

Serie und Kopfgeld: jeder Heldenkill der Serie eines Helden erhöht das Gold für den, der ihn stoppt, um `streakGold` (höchstens `streakGoldMax` Stufen).

## Computergegner: Schalter je Stufe (`AI_DEFAULTS.levels`, überschreibbar unter `ai.levels`)
| Schalter | Wirkung |
| --- | --- |
| stand | verletzter Held bleibt stehen, wenn die eigene Kaserne unter 70 % fällt |
| mobile | Sprünge und Blinzeln auch zur Flucht |
| sharp | Flächenzauber auf die dichteste Gruppe, mit Vorhalt; Linien und Kegel in die beste Richtung |
| dodge | Wahrscheinlichkeit, aus angekündigten Flächen herauszulaufen |
| plans | Vorhaben des Teams, zufällig gezogen: `mitte`, `flanke`, `jagd` (Mitte auslassen; verliert fast immer, daher nicht verwendet) |
| openings | Eröffnung je Spieler, zufällig gezogen: `held`, `kaserne`, `waffen`, `sparen`; jeder andere Name = keine feste Eröffnung |
| measured, near | nur so viele Verteidiger wie nötig, Ziele nach Weglänge. Brachten in Messungen nichts, daher aus |

Ein Spieler kann `plan` und `opening` fest vorgeben.

## Abschaltbare Regeln (Standard: aus)
| Wert | Wirkung |
| --- | --- |
| regeln.mitte, regeln.schlaege, regeln.warnung | je ein Schalter für „Mitte hilft“, „schnellere Schläge“ und „Brücke warnt 20 s“. false schaltet nur diese Regel aus. Die Werte stehen in data.js (REGELN) |
| match.centerHealPct | Heilung je Sekunde als Anteil des Höchstlebens für alle Einheiten in der Mitte (0,0075 = 0,75 %) |
| match.centerCooldownRate | Faktor auf die Abklingzeiten der Helden in der Mitte (1,2 = 20 % schneller) |
| match.bigWaveEvery, match.bigWaveExtra | alle so viele Sekunden kommt eine Welle mit so vielen Soldaten mehr |
| sim.windupShare, windupMin, windupMax | Ausholzeit als Anteil des Angriffstakts, mit Grenzen in Sekunden |
| sim.flightMin, flightMax | Grenzen der Flugzeit von Geschossen |
| abilities `HE_Huntress_Q.Group`, `HE_Gaoler_Q.Group` = 1 | Fernschuss trifft auch Soldaten auf der Linie; Kettenwurf auch Soldaten im Umkreis von 4 m um Morrin |

`sim.route(slot)` liefert den Weg neuer Soldaten von der Kaserne zum Sammelpunkt oder zur Mitte als Punktliste, `sim.route(slot, true)` den Weg nach der nächsten Brückendrehung. Der Spielstand ändert sich dadurch nicht.

## Prüfen
`node tools/sim/lab.mjs <plan.json> <blöcke> <größe> <start> <ausgabe.json>` vergleicht Regeln oder Computergegner bei gleichen Aufstellungen, jede Aufstellung läuft durch alle vier Ecken.
`node tools/sim/tune.mjs` gleicht Völker und Helden aus, Anleitung am Dateianfang.
`node tests/sim/feel.mjs` spielt die echte Seite wie ein Anfänger (Reaktionszeit, Klickziele, Tastenpuffer, Rückkehr des Helden).
`node --test tests/sim/sim.test.mjs` · `node tools/sim/mass.mjs 60 3` (auch `persona`, `ai`, `'hard>normal'`) · `node tools/sim/duel.mjs 40` · `node tools/sim/newbie.mjs 20 1 easy` · `node tools/sim/map.mjs 1 3 60,180,420 shots/sim/a.png`

`node tools/sim/balance.mjs <runden> <n 3 gegen 3> <n einzeln> [stärke]` spielt und ändert dann `raceBySize` und `heroes.*.Power` in browser_tuning.json. Danach immer mit neuen Startwerten nachmessen: `FW_SEED=5000 node tools/sim/mass.mjs 300 3`.
`FW_DATA=/pfad/zu/regeln` lässt Tests und Werkzeuge CSV und match.json von dort lesen (Feinwerte bleiben aus game/data).

## Neues Volk, neuer Held
Zeilen in units.csv (Stufe 0 bis 5), heroes.csv, abilities.csv, upgrades.csv (`Racial<Volk>`) genügen zum Spielen. Für genaues Verhalten: Eintrag in `ABILITIES`, `RACIALS` und bei Fernkämpfern in `PROJECTILES`. Danach Massentest und Werte in browser_tuning.json angleichen.

## Buff-ids
Zeitlich: `stun`, `slow`, `root`, `silence`, `poison`, `haste` (Sammelruf), `warcry`, `weaken`, `bloodlust`, `sanctuary` (unverwundbar), `shield`, `regen`, `undying` (Ahnengeist: 5 s mit 35 % Leben; läuft er ab, bekommt niemand Gold), `dance` (Tanz der tausend Schnitte), `raised`.
Elfen: `thorns` (Dornenhaut), `taunt` (muss den Hüter angreifen), `heartwood` (Herz des Waldes), `resin` (Harzschicht), `invis`, `mark` (Dämmermal), `swarm`, `cocoon`, `blind`, `sleep` (Schaden weckt).
Untote: `leash` (Fessel; der Buff trägt `ax`,`az`,`r` für Anker und Radius), `buried` (unter der Erde, Figur ausblenden), `lure` (wird angelockt), `graverot`, `fog`, `command`.
Auren (ohne Ereignis, laufen 0,8 s nach): `steadfast`, `manaflow`, `bless`, `ancestor`; unbekannte Helden: `aura_<Held>`.

## Geschossarten
`bolt`, `axe`, `arrow`, `magic`, `fire`, `cannonball` (Bogen, Flächenschaden), `towerbolt`.

## Zonenarten
`<Held>_<Taste>`: `HE_WarPriest_R`, `HE_Shaman_R`; `HE_GraveKing_R` (wandert: x/z jeden Tick lesen), `HE_Mourner_W` (Nebel); allgemein jede Fähigkeit mit Wirkung `zone`.

## Wirkungsarten (`fx[].k` in abilities.js)
| Art | Felder |
| --- | --- |
| circle | at:'self' oder Ziel, radius?, leech |
| cone | cos (Öffnung) |
| line | width? |
| dash | speed; trifft jeden im Radius einmal |
| chain | jumps, hop, falloff |
| heal | hot (Nachheilung in s) |
| shield | dur; Amount = Menge |
| dispel | Schaden nur gegen Beschworene |
| buff | who:'allies'/'enemies'/'self'/'soldiers'/'heroes', id, dur, m |
| blink | springt hinter das Ziel, höchstens Reichweite |
| clones | n, dur, dmg, hp |
| summon | type, n, dur, hp, interval, range, speed, splash, fixed |
| raise | n, dur, frac, min |
| zone | dur, every, dps, dtype, slow, root, heal, buff |
| multi | n, every, strike (Radius je Einschlag) |
| flurry | n, every, targets |
| first | erster Getroffener auf der Linie; heroes (fliegt über Soldaten), hook (zieht heran), farFrom + far (Fernbonus) |
| step | dist, speed, id: Sprung zurück und unsichtbar |
| mark | id, dur, m; stirbt das Ziel, halbiert sich die Abklingzeit von R |
| cocoon | hüllt einen Verbündeten ein und heilt ihn |
| sleep | schläft bis zum nächsten Schaden |
| muster | dur: ruft Soldaten |
| wave | wandernde Welle (Zone mit Richtung) |
| leash | dur; radius = Kettenlänge |
| bury | dur, dist: beide unter der Erde, tauchen weiter weg auf |
| lure | dur, heroDur: läuft zum Zauberer, danach Schaden |

Alle Schadensarten kennen: `dtype`, `amt`, `stun`, `slow`+`slowDur`, `root`, `silence`, `poison`+`poisonDur`, `knock`, `pull`, `debuff:{id,dur,m}`.
Passiv: `aura:{id, who, global, m}` und `self:{...}`. Felder in `m`: spd, dmg, as, take, mreg (Faktoren), arm, regen, ls, evade, crit, undying, shield, dot, invul, stun, root, silence, nostun.
Ein Held ohne Tabelleneintrag bekommt über `genericSpec()` ein Verhalten aus Text und Zahlen der CSV.
