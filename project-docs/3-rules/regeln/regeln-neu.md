# Regeln v0.3: Silentwing (Elfen), Nightsworn (Untote) und geänderte Werte (für die Bauteams)

**Namen der Völker seit 24.12.2026:** Steelcrown = Menschen (Human), Greentusk = Orcs (Orc), Silentwing = Elfen (Elf), Nightsworn = Untote (Undead). Sichtbar sind nur die neuen Namen, die Kennungen bleiben.
Ergänzt kernregeln.md. Maßgeblich für Zahlen sind die CSV-Dateien und match.json in diesem Ordner. Längen in Metern (Unreal x100), Zeiten in Sekunden.

## 1. Elfen: Sippen des Rostwalds (Race = Elf)
Beweglich und reichweitenstark, dafür weniger Leben. Sie laufen schneller als alle anderen und sollen den Kampf dort suchen, wo sie wollen.

| Stufe | Einheit | Aufgabe |
| --- | --- | --- |
| 0 | Rindenwache | schnelle Front, weicht Angriffen aus |
| 1 | Geweihschütze | größte Reichweite aller Schützen (10 m), wenig Leben |
| 2 | Klingenläufer | sehr schnelle, kleine Treffer; hält selbst wenig aus |
| 3 | Dornenwirker | Magie aus 8,5 m, stark gegen schwere Rüstung |
| 4 | Hirschreiter | schnellste Einheit im Spiel (5,5 m/s) |
| 5 | Wurzelwidder | läuft bis an die Kaserne und rammt sie |

### Volksfähigkeit Blättertanz (RacialElf)
- **Von Anfang an (Stufe 0 der Fähigkeit):** Rindenwachen weichen 12 % der normalen Angriffe aus.
- **Je Ausbaustufe (3 Stufen):** +3 % Ausweichen für alle Elfensoldaten. Auf Stufe 3: Rindenwache 21 %, alle anderen 9 %.
- Gewürfelt wird beim Treffer, je Angriff einmal. Ausgewichen heißt: gar kein Schaden und keine Treffereffekte.
- Ausweichen geht bei normalen Angriffen von Soldaten, Helden und Kasernentürmen, auch bei Fernkampf und magischen Angriffen.
- **Nicht** ausgewichen wird Heldenfähigkeiten und Belagerungsschaden (DamageType Siege).
- Helden haben kein Ausweichen.
- Anzeige: kurzer Schritt zur Seite, ein paar Kupferblätter. Kein Text über jeder Einheit.

## 2. Untote: Gruftheer von Aschengrund (Race = Undead)
Langsam, zäh, kommt wieder. Sie erreichen die Mitte später, bleiben aber länger stehen.

| Stufe | Einheit | Aufgabe |
| --- | --- | --- |
| 0 | Grabwächter | Front mit guter Rüstung, steht manchmal wieder auf |
| 1 | Rippenschütze | langsame, schwere Bolzen |
| 2 | Grabghul | langsame, wuchtige Hiebe |
| 3 | Totenbeschwörer | Magie aus 7 m |
| 4 | Gruftkoloss | Riese aus Gruftsteinen und Knochen |
| 5 | Sargschleuder | schießt aus 11 m auf Kasernen, sehr langsam |

### Volksfähigkeit Wiederkehr (RacialUndead)
- **Von Anfang an:** 18 % der gefallenen Grabwächter stehen einmal wieder auf, mit 30 % ihres vollen Lebens.
- **Je Ausbaustufe (3 Stufen):** +5 Prozentpunkte Chance und +3 % Leben für alle untoten Soldaten. Auf Stufe 3: 33 % Chance. Das Leben gilt für neu erscheinende Soldaten.
- Ablauf: Einheit fällt, liegt 2 s, steht an derselben Stelle auf. In den 2 s ist sie nicht angreifbar, greift nicht an und zählt nicht für die Mitte. Sie belegt aber weiter ihren Platz in der Truppenobergrenze.
- **Nur einmal:** Jede Einheit trägt ein Merkmal „schon wiedergekehrt“. Beim zweiten Tod bleibt sie liegen.
- **Gold und Erfahrung** gibt es nur beim ersten Tod. Der zweite Tod bringt nichts.
- Keine Wiederkehr, wenn die eigene Kaserne schon gefallen ist, und nicht für herbeigerufene Grabwächter (Hadrek, W).
- Anzeige: Knochen ziehen sich zusammen, blasser Kerzenschein, danach leicht dunklere Einheit.

## 3. Neue Helden
Q, W, R werden ausgelöst, E wirkt immer. Zahlen und Abklingzeiten stehen in abilities.csv. `Amount1` ist der Wert auf Stufe 1, `AmountPerLevel` kommt je weiterer Stufe dazu. `Telegraph` ist die sichtbare Vorwarnung in Sekunden.

**Thessar Rindenherz (Hüter, Front)**
- Q Wurzelgriff: Gegner im Kreis können 1,5 s nicht laufen, aber weiter angreifen.
- W Dornenhaut: Nahkämpfer bekommen einen Teil ihres Schadens zurück. Der zurückgegebene Schaden löst nie wieder Dornen aus.
- E Harzpanzer: nach 6 s ohne Treffer ein Schild. Er stapelt sich nicht.
- R Herz des Waldes: Gegner im Umkreis müssen ihn 5 s angreifen. Er kann in der Zeit nicht laufen.

**Sunnive Kupferlaub (Jägerin, Fernkampf)**
- Q Fernschuss: trifft nur den ersten Helden auf der Linie, Soldaten halten den Pfeil nicht auf.
- W Laubschritt: 6 m Schritt weg vom Mauszeiger, danach kurz unsichtbar.
- E Fährte: mehr Schaden gegen Helden unter 50 % Leben, für Angriffe und Fähigkeiten.
- R Dämmermal: Ziel nimmt 8 s mehr Schaden vom ganzen Team. Stirbt es in der Zeit, halbiert sich die restliche Abklingzeit.

**Maelis Abendlicht (Seherin)**
- Q Dämmersturm: Schaden über 6 s. Stirbt das Ziel, springt der Sturm mit der Restzeit weiter.
- W Rindenschlaf: Verbündeter 2 s unverwundbar und handlungsunfähig, danach geheilt. Geht auch auf sie selbst.
- E Mondblende: gegnerische normale Angriffe gehen teils daneben. Erst Mondblende würfeln, dann Ausweichen.
- R Herbstschlaf: Schaden weckt auf; der weckende Treffer macht zusätzlich `Amount1` Schaden.

**Hadrek Aschenkron (Grabkönig, Front)**
- Q Grabsteinwurf: Schaden, stößt Gegner 3 m weg. Niemand wird in die Schlucht gestoßen: am Rand stoppen.
- W Erhebt euch: ruft Grabwächter für 20 s (Beschwörung). Anzahl abrunden (2, 2, 3, 3 …). Sie zählen nicht zur Obergrenze.
- E Seelenzoll: heilt ihn, wenn ein verbündeter Soldat in der Nähe fällt. Eine Wiederkehr zählt nur beim ersten Tod.
- R Totenzug: zieht 22 m geradeaus (Linie), schadet Gegnern und heilt Verbündete halb so stark. Jeder wird höchstens einmal getroffen.

**Morrin Gruftkette (Executioner, Heldenjagd)**
- Q Kettenwurf: zieht den ersten getroffenen Gegner heran, auch Soldaten. Belagerungseinheiten bekommen nur Schaden.
- W Fessel: Held kommt 4 s nicht weiter als 5 m vom Kettenpunkt weg. Schaden höchstens einmal je Sekunde.
- E Grabfäule: getroffene Ziele werden 3 s schlechter geheilt. Stapelt nicht.
- R Lebendig begraben: beide 1,5 s nicht angreifbar, tauchen bis 8 m weiter wieder auf. Zielpunkt muss begehbar sein.

**Selka Klagelied (Klagefrau, Fläche und Kontrolle)**
- Q Klagelied: Schaden im Kreis, getroffene Helden können 2 s nicht zaubern.
- W Grabnebel: Fernkämpfer im Nebel treffen nur bis 3 m, Gegner darin sind langsamer.
- E Totengeläut: jede vierte Fähigkeit kostet nichts und wirkt stärker. Zähler sichtbar am Helden.
- R Ruf der Gruft: Gegner laufen auf sie zu, ohne anzugreifen. Am Ende Schaden.

**Gemeinsame Regel:** Festhalten, Schlaf, Stille, Fessel und Ruf der Gruft wirken nicht länger, wenn man sie doppelt auslöst; es zählt die längere Restzeit.

## 4. Geänderte alte Werte
| Wert | alt | neu | Grund |
| --- | --- | --- | --- |
| Fußsoldat, Leben | 420 | 456 | Menschen waren allein zu schwach |
| Hellebardier, Leben / Schaden | 560 / 40 | 580 / 42 | ebenso |
| Runenwächter, Leben / Schaden | 680 / 46 | 720 / 52 | ebenso |
| Ritter, Leben | 980 | 1000 | ebenso |
| Axtwerfer, Schaden | 30 | 33 | Orcs in Dreierteams |
| Eberreiter, Schaden | 48 | 46 | zu stark auf Stufe 3 |
| Kasernenstufe 3 / 4 / 5, Preis | 2000 / 4000 / 7000 | 1800 / 3500 / 6000 | Kasernenausbau stützen |
| Waffen, Preisanstieg und Wirkung | 1,35 und +10 % | 1,22 und +11 % | Spezialisierung lohnt sich eher |
| Rüstung, Preisanstieg und Wirkung | 1,35 und +8 % | 1,22 und +9 % | ebenso |
| Heldengegenstand, erster Preis | 700 | 500 | reiner Heldenausbau war chancenlos |
| Heldengegenstand, Wirkung | +14 % Heldenkraft | +20 % Heldenkraft und +8 % Schaden für eigene Soldaten im Umkreis von 12 m | ebenso |
| Kasernenleben Stufe 0 / 1 / 2 | 5000 / 6000 / 7000 | 7000 / 7250 / 7500 | frühes Ausscheiden bremsen |
| Ziele des Kasernenturms | 2 | 2 allein, 3 in Zweierteams, 4 in Dreierteams | ebenso |
| Schlussphase ab Minute 20 | nur mehr Schaden | zusätzlich zerfallen alle Kasernen | vorher endete etwa 1 % der Spiele nie |

**Zerfall:** Ab Minute 20 verliert jede Kaserne Leben pro Sekunde: 2 x Minuten seit Beginn der Schlussphase (Minute 25: 10 pro Sekunde). Fällt eine Kaserne dadurch, bekommt niemand die Belohnung. Fallen die letzten Kasernen mehrerer Teams im selben Moment, gewinnt das Team mit mehr Kills.

**Heldengegenstand:** Die +8 % gelten je Gegenstand, nur für Soldaten desselben Spielers und nur solange der Held lebt.

**Blutrausch der Orcs, Klarstellung:** Die +5 % Angriffstempo je Ausbaustufe gelten immer. Die 20 % extra gelten nur unter 50 % Leben.

## 5. Dateien
- units.csv, heroes.csv, abilities.csv, upgrades.csv: gleiche Spalten wie bisher, neue Zeilen für Elf und Undead.
- damage_table.csv: unverändert.
- match.json: Version 0.3. **Achtung beim Einlesen:** `barracksTowerTargets` ist jetzt nach Teamgröße aufgeteilt wie `unitCapPerPlayer`. Neu sind `finalPhaseDecayPerSecondPerMinute`, `heroItemAuraRadius` und `undeadReturnDelay`.
- `Role` nutzt nur schon vorhandene Begriffe.

## 6. Ecken, Völker und Helden (Paulo, 24.12.2026; geht vor kernregeln.md)
- **Ein Volk je Ecke.** Alle Kasernen, Soldaten und Helden einer Ecke gehören zum selben Volk, auch die der Mitspieler. In Paulos Ecke gilt seine Wahl vor der Partie.
- **Ein Held je Ecke**, solange nur ein Mensch darin spielt. Ihn steuert der Mensch. Ecken nur mit Computern haben ebenfalls genau einen Helden.
- **Online** behält jeder Mensch seinen Helden. Jede Ecke bekommt so viele Helden wie die Ecke mit den meisten Menschen.
- Plätze ohne Helden schicken weiter Soldaten und bauen aus. Sie beginnen mit 100 statt 2000 Gold, weil die 1900 Gold für den Helden wegfallen. „Held“ und „Heldengegenstand“ können sie nicht kaufen.
- Kein Held darf erscheinen, der zur Ecke des Spielers gehört und von keinem Menschen gesteuert wird.

### Zweiter Held (kommt nach 0.7)
- Kaufbar ab 5:00 für 2500 Gold (gemessen: lohnt sich, entscheidet aber nicht allein), einmal je Spieler mit Held, aus demselben Volk, ein anderer als der erste.
- Voll steuerbar wie der erste, mit eigener Stufe, eigener Erfahrung und eigenem Zurückholen. Er beginnt mit 60 % der Stufe des ersten.
- Computergegner auf Normal und Schwer kaufen ihn auch, auf Leicht nicht.

### Endphase (24.12.2026, geht vor match.json)
- Ab 10:00 heilen Kasernen nicht mehr. Schaden an ihnen steigt um 110 % je Minute.
- Das Feuer beginnt erst bei 20:00 und soll die Ausnahme bleiben.

## Warum die Regeln so sind: Der stehende Tag (nur Begründung, keine Zahl ändert sich)
Früher zog ein schwarzer Stein an acht Ketten den Tag weiter. Vier Völker schlugen die Kette ihrer Lieblingsstunde ab, der Stein klemmt, und der Tag steht still. Unter jeder Kaserne liegt ein Glied ihrer Kette. Wer die meisten Ketten hat, dreht den Boden, und wohin der Boden zeigt, läuft die Flut. Ganze Fassung: welt/geschichte.md.
- Drehbrücke: Der Stein ruckt im Schacht, seine Ketten ziehen die Scheibe eine Stunde weiter, und das Wasser drückt sie zurück.
- Kasernen anfangs unverwundbar: Das Kettenglied ist noch voll Licht.
- Mitte bringt Gold und Mana: Dort sammelt sich das übrige Tageslicht.
- Ein ganzes Team scheidet aus: Seine Kette kehrt zum Stein zurück, eine der vier Mulden am Rand leuchtet. Eine einzelne gefallene Kaserne löst das nicht aus.
- Schlussphase ab Minute 20: Der Stein zieht an den letzten Ketten, und das Salzwasser frisst die Mauern, darum zerfallen die Kasernen.
- Wiederkehr der Untoten: Es ist noch immer dieselbe Nacht, ihre Wache ist nicht vorbei.
- Blättertanz der Elfen: Im stehenden Abend kommt nichts ganz am Boden an.
- Sieg: Die letzte Stunde sitzt, der Tag läuft wieder an.
