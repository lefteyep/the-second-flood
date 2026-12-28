# Untote: Bewegungen für die fertigen Körper
Gerechnet für die .fig-Dateien in `modelle/untote/spiel/` vom 24. Dezember, 2:45 bis 2:47 UTC, und auf genau diesen Netzen in Standbildern angesehen, noch nicht im laufenden Spiel.

| Datei | Figur | Clips | Gelenke |
|---|---|---|---|
| GraveGuard | Grabwächter | 31 | 25 |
| GraveGhoul | Ghul | 31 | 28 |
| Necromancer | Totenbeschwörer | 31 | 27 |
| GraveKing | Hadrek, neu | 34 | 25 |
| Gaoler | Henker | 34 | 30 |

Je Figur `.json` (Clips mit Anfang, Länge, `hit`, `speed`, `land`), `.bin` (Matrizen) und `fig_<Name>.json` (Gelenklagen).

**Hadrek:** rechte Faust am Ende des Stiels, linke gleitet auf dem Stiel zum Grabstein und vor dem Schlag zurück. Schläge: von oben, flach von links, zurück von rechts, von unten hoch, Stein als Rammbock, Stein senkrecht herunter. `cast` = Q Grabsteinwurf (Stein aus dem Boden gerissen), `castw` = W Erhebt euch (linke Hand zieht die Toten hoch), `ult` = R Totenzug (Hammer hoch, Schlag, linker Arm weist den Weg). Neue Dateien: `../skripte/hadrek.py`, in `umotion.py` hält die zweite Hand jetzt genau den Stiel (`on2`, `s2`).

**Ghul, Gelenk fore:** In `skelett.py` überschreibt der Kettenname `ketteL/R` über ALIAS die Lage von `foreL/R` (0,18/0,53/0,83 statt Ellbogen 0,055/0,366/1,16). Hier wird der wahre Ellbogen benutzt. Die Bewegungsdaten sind Matrizen und hängen nicht vom Drehpunkt der Datei ab.

**Henker (Gaoler):** gerechnet für `Gaoler.fig` von 4:24 UTC, auf genau diesem Netz in Standbildern angesehen, noch nicht im laufenden Spiel. `cast` = Q, Hakenwurf: Haken trifft bei `hit`, danach zieht er mit dem ganzen Gewicht zurück (Bild 30 bis 45 von 62), so lange sollte der gezogene Held unterwegs sein. `castw` = W Fessel, `ult` = R. `attack4` ist ein Schlag mit der Kette. Die Kette am Körper ist kurz, die lange fliegende Kette zeichnet das Spiel. In jedem Axthieb rollt der Stiel in der Faust, sodass die Schneide vorangeht. Umhang und Schurz sinken beim Toten auf den Boden. Skript: `../skripte/gao.py`.

## Gruftkoloss (24.12.2026)

`CryptColossus.json/.bin`, `fig_CryptColossus.json`, Skript `koloss.py`: 31 Bewegungen, 2231 Bilder, 25 Knochen in der Reihenfolge von `skelett.normal('CryptColossus')`. Angesehen auf dem fertigen Körper in Standbildern (`../bilder/koloss-fertiger-koerper.jpg`, `koloss-tode.jpg`), noch nicht im laufenden Spiel.

- Er wiegt sich von einem Fuß auf den anderen, jeder Tritt erschüttert ihn. walk und walk2 1,3 m/s, run und run2 3,4 m/s, panic 4,0 m/s.
- attack Säule von oben, attack2 Mähhieb von rechts, attack3 Rückhand, attack4 nackte Steinfaust von oben, attack5 Fußtritt auf den Boden, attack6 Säule und Faust zugleich. `hit` ist der Augenblick, in dem der Stein auftrifft (Staub, Bodenrisse, kurzes Kamerabeben passen dort).
- death (Knie, dann aufs Gesicht), death2 (nach hinten), death3 (dreht sich um die Säule und fällt auf die Schulter). `land` in Sekunden.
- Umhang und Schurz sind eingerechnet; beim Toten sinkt der Umhang auf Rücken und Beine.

## Sargwerfer (CoffinThrower)
30 Bewegungen, 2363 Bilder, 30 je Sekunde. Zwei Fassungen: `CoffinThrower` (25 Knochen wie der Körper) und `CoffinThrower_26` (Knochen 25 `coffin`, Elter itemR, Lage im Modell x -1.03, z 2.88 m). In der zweiten fliegt der brennende Sarg bei `release` fort, liegt danach unter dem Boden und ist ab `draw` wieder da; das Spiel zeichnet den fliegenden Sarg selbst.
- Der Wurfarm dreht um x 1.58, z 2.44 m vorn am Käfig, nicht um seine Mitte. Bei `hit` verlässt der Sarg den Arm: dort das Geschoss starten.
- Fünf Würfe: gerade, mit Schwungholen, tief, nach links und nach rechts gestampft. Geschwindigkeit: gehen 1,05, laufen 2,6 m/s.
- Tode: `death` vorne zuerst, `death2` kippt zur Seite, `death3` hinten zuerst; bei `land` (Sekunden) schlägt das Gerüst auf.
- Gerechnet mit `skripte/sargwerfer.py`. Angesehen auf dem fertigen Körper in Standbildern, nicht im laufenden Spiel.

## Selka (Mourner), 24.12.2026
32 Bewegungen, 2385 Bilder, **27 Knochen**: die 25 des Körpers, dazu 25 `sleeveL` und 26 `sleeveR` (Eltern foreL/foreR, Lage am Ellbogen). Ohne diese beiden drehen sich die weiten Ärmel mit dem Unterarm und stehen waagrecht ab. `Mourner_27.fig` ist euer Körper von 05:46 UTC mit neu verteilten Gewichten nur an den Ärmeln (Form, Texturen und alles andere unverändert). Nach einem neuen Bau: `python ../skripte/sleeves.py Mourner.fig Mourner_27.fig`.
- Sie schwebt, keine Schritte. Gewand, Schürze und Schleier hängen von ihr herab und kommen ihr nach; der Saum bleibt im Stehen und Gleiten über dem Boden. walk, walk2 1,4 m/s, run, run2 4,5 m/s, panic 5,4 m/s.
- Schläge: attack Glocke von hinten nach vorn, attack2 Rückhand quer, attack3 linke Klaue, attack4 ein tiefer Schlag von oben, attack5 kurzer Schrei nach vorn. `hit` = `release`: dort den Klang losschicken (attack3 aus der linken Hand, `left`).
- `cast` = Q Klagelied (zieht sich zusammen, wirft den Kopf zurück und schreit), `castw` = W Grabnebel (tief gebeugt, die Glocke pendelt, die Klaue zieht den Nebel aus dem Boden), `ult` = R Ruf der Gruft (steigt auf, drei Glockenschläge, die Klaue ruft heran).
- Tode: `death` letzter Schrei, sinkt auf den Rücken; `death2` wird bis zu den Schultern in den Boden gezogen (Körper steckt dort mit Absicht im Boden); `death3` bricht nach vorn, der Schleier deckt sie zu. `land` in Sekunden.
- Gerechnet mit `../skripte/selka.py`, Bild `../bilder/selka.jpg`. Angesehen auf dem fertigen Körper in Standbildern, nicht im laufenden Spiel.

## Rippenschütze (RibArcher), 24.12.2026
30 Bewegungen, 1812 Bilder, 25 Knochen in der Reihenfolge von `skelett.normal('RibArcher')` (Körper von 05:46 UTC, unverändert). Ersetzt die einfachen Bewegungen, deren Füße im Boden steckten.
- Er steht wie angenagelt und ruckt in die nächste Haltung. walk, walk2 1,25 m/s, run, run2 3,6 m/s, panic 4,6 m/s.
- Fünf Schüsse: attack im Stehen, attack2 aus der Hüfte, attack3 auf einem Knie, attack4 hoch über die vordere Reihe, attack5 tief geduckt. Bei `hit` = `release` verlässt der Bolzen die Rinne: dort das Geschoss starten. Der Bolzen (Knochen 13, itemL) liegt danach 6 m unter dem Boden und ist ab `draw` wieder da, dann in der linken Hand, die ihn über die rechte Schulter aus dem Sargköcher zieht, danach in der Rinne.
- Die Sehne bleibt gespannt gezeichnet, weil sie fest an der Armbrust sitzt.
- Tode: `death` sackt in sich zusammen, `death2` fällt steif nach hinten (der Bolzen geht in die Luft), `death3` auf die Knie und dann aufs Gesicht. `land` in Sekunden. Er liegt auf Köcher oder Armbrust, darum liegt der Rumpf etwas über dem Boden.
- Gerechnet mit `../skripte/rib.py` (`umotion.py` kennt jetzt `o2`: Höhe der zweiten Hand über der Waffe), Bild `../bilder/rippenschuetze.jpg`. Angesehen auf dem fertigen Körper in Standbildern, nicht im laufenden Spiel.
