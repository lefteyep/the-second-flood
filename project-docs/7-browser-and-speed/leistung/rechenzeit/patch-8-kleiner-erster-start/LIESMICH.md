# Patch 8: kleinerer erster Start

Grundlage: quellstand-18-zwischen; passt unverändert auch auf **quellstand-19-zwischen** (dort eingespielt und geprüft). Einspielen im Spielordner: `patch -p1 < start.patch`. Geändert werden sechs Dateien in `game/js`, dazu `tools/dist.mjs`; neu ist `tools/schlank.mjs`. Keine Figur und kein Bild in `game/assets` ändert sich. Gepackt wird erst beim Bauen mit `tools/dist.mjs`.

## Ergebnis: Übertragung bis zum Spielbeginn (ohne Musik, leerer Zwischenspeicher)
Sekunden sind gerechnet: Megabyte bei 50 Mbit/s, ohne Aufbau- und Rechenzeit.

| Partie | 0.7 (Stand 13) | Stand 17 | Stand 18 | Stand 18 mit Patch, schnelle Leitung | mit Patch, langsame Leitung |
|---|---|---|---|---|---|
| Menschen, Orcs | 79,7 MB, 12,8 s | 140,5 MB, 22,5 s | 161,6 MB, 25,8 s | 107,6 MB, 17,2 s | 75,4 MB, 12,1 s |
| Menschen, Orcs, Elfen, Untote | 108,7 MB, 17,4 s (*) | 245,0 MB, 39,2 s | 269,5 MB, 43,1 s | 172,0 MB, 27,5 s | 110,0 MB, 17,6 s |
| Menschen, Tideshell, Bronzehorn, Dunefang (Schalter an) | gab es nicht | 312,9 MB, 50,1 s | 322,6 MB, 51,6 s | 208,7 MB, 33,4 s | 122,6 MB, 19,6 s |

(*) In 0.7 fehlten die Untoten-Figuren, dort standen Ersatzfiguren. Der Vergleich ist also zugunsten von 0.7 verzerrt.

Stand 19 mit vier alten Völkern: 281,7 MB (45,1 s) ohne Patch, mit Patch 179,0 MB (28,6 s) oder auf langsamer Leitung 109,1 MB (17,5 s). Menschen gegen Orcs auf langsamer Leitung: 74,5 MB (11,9 s). Fassung zum Veröffentlichen: 456,1 auf 288,0 MB.

**Das Ziel von etwa 80 MB ist nur bei zwei Völkern erreicht**, bei vier Völkern nicht.

Größe der Fassung zum Veröffentlichen: Stand 18 von 445,5 auf 281,6 MB, mit neuen Völkern von 678,9 auf 434,0 MB (0.7: 168 MB).

## Was eingebaut ist
1. **Figuren dichter gepackt** (`schlank.mjs`): gemeinsame Eckpunktliste für alle Stufen, feineres Zahlenraster statt voller Kommazahlen, Bewegungen zusammengefasst, danach gzip. Dreiecke, Stufen, fehlerMm und Bewegungsnamen bleiben gleich. Fast schwarze Leuchtbilder ab 1536 Pixeln werden halbiert.
2. **Arenadaten dichter gepackt**, verlustfrei (`.json` wird `.bin`).
3. **Reservedateien entfallen**: `assets/world` und die alten Kasernen in `assets/buildings` für Menschen, Orcs, Elfen, Dunefang und Bronzehorn. Sie wurden nur geladen, wenn die Arena selbst nicht lud. In dem Fall fehlt nun die Ersatzansicht.
4. **Nicht wählbare Völker entfallen**: Figuren und Bauten von Völkern, die nicht in `PLAYABLE` stehen oder hinter `neueVoelker` liegen. `FW_ALLE=1 node tools/dist.mjs …` lässt die Prüfung von `PLAYABLE` weg.
5. **Späte Einheiten kommen nach**: Dauert das Laden voraussichtlich noch über 4 Sekunden, beginnt die Partie ohne die Einheiten ab Stufe 2. Sie werden danach einzeln geladen. Bei harten Computergegnern kam Stufe 2 in 24 Partien frühestens nach 120 Sekunden. `?nachladen=ja` und `?nachladen=nein` erzwingen beides.

## Was den Zuwachs von 0.7 auf Stand 17 verursacht
Alle Figurendateien zusammen: 52 auf 421 MiB, davon Netze 27 auf 225, Bilder 20 auf 137, Bewegungen 3 auf 38, Verwaltungsdaten 2 auf 22. **Die Netze sind also der größte Teil, nicht die Bilder.**

- Helden: 24 auf 171 MB. Größte: Hekka 15,1, Mourner 13,0, Nara 12,2, MothSeer 12,1, Gaoler und GraveKing je 10,3, Warlord 10,0.
- Ganz neu: Dunefang 60, Untote 54, Bronzehorn 47, Tideshell 44 MB. Größte: WolfBlade 11,8, OxRider 11,5, SaltCaller 11,3, HyenaWarrior und TuskThrower je 11,1, GraveGhoul 10,5.
- Menschen 13 auf 40 MB, vor allem Knight (1,0 auf 12,0).
- Arenadaten 50 auf 108 MB, vor allem die Kasernen-Netze (`bau_*.json`, je 6 bis 7 MB) und `lod.json` (2,3 auf 7,8).
- Musik und Klänge 26 auf 45 MB; sie sind in der Tabelle oben zum Teil nicht enthalten (Musik).

## Grafikspeicher und Ladeschritte, vier alte Völker, drei Spieler je Ecke
Gezählt in der Cloud bei 640x360, also ohne die großen Zielbilder für 4K.

| | 0.7 | Stand 17 |
|---|---|---|
| Summe | 780 MB | 1.203 MB |
| Bilder, gepackt | 551 | 789 |
| Bilder, ungepackt | 135 | 144 |
| Netze | 87 | 264 |
| gepackte Bilder | 141 | 171 |
| geladene Dateien (Figuren / Arena) | 42 / 75 | 56 / 85 |

Das passt gut in 8 GB. Stand 18 und die gepatchte Fassung sind beim Grafikspeicher nicht gezählt.

## Geprüft (Cloud, ohne Grafikkarte)
- Je vier feste Szenen vorher und nachher, Prüfsummen der Spielregeln überall gleich. Anteil Bildpunkte mit einem Unterschied über 12 von 255: Stand 18 und Stand 19 mit vier alten Völkern höchstens 0,10 %, Stand 17 Menschen gegen Orcs höchstens 0,13 %, Stand 17 mit neuen Völkern höchstens 0,37 %. Die Unterschiede sind einzelne verstreute Punkte in Fell und Stoff.
- Alle 47 Figuren von Stand 16 je Stufe aus 50 Grad verglichen; am stärksten HyenaWarrior mit 0,97 %, ebenfalls nur verstreute Punkte. Für die neuen Figuren von 17 und 18 gilt nur der Szenenvergleich.
- Stand 19: Bei allen 38 Figuren der Fassung sind Stufen, Dreieckszahlen, fehlerMm (auch doppelte Werte) und Bewegungsnamen vor und nach dem Packen gleich.
- Start auf 50 Mbit gebremst, vier Völker, Stand 18: Die Partie begann mit 15 ausstehenden Einheiten, alle kamen nach, die letzte bei Spielzeit 55 s. Keine Datei fehlte.
- Bilderpacker-Test an Stand 18 und Netzwerktest an Stand 17 bestanden. Die Regeltests habe ich nicht erneut laufen lassen, der Patch ändert keine Regeln.

## Nicht geprüft
- Kein einziger Zeitwert vom PC. Offen ist vor allem, ob es kurz ruckelt, wenn in der Partie eine Einheit nachkommt.
- Ob die Spielseite auf claude.ai die `.bin`- und `.glb`-Dateien unverändert ausliefert. Erwartet ja, bitte beim nächsten Hochladen einmal starten.

## Messauftrag für den PC
1. Vier Völker, geleerter Zwischenspeicher, `?nachladen=nein` und `?nachladen=ja`: Zeit bis zum Spielbeginn.
2. Mit `?nachladen=ja`: längste Bildzeit in den ersten 90 Sekunden, verglichen mit `?nachladen=nein`.

## Vorschläge für den nächsten Stand, nicht eingebaut
1. **Figuren-Netze an der Quelle prüfen.** Mehrere neue Figuren haben sieben Stufen. Eine Stufe weniger spart Daten, das Umschalten müsste man aber ansehen. Die vollen Modelle mit 300.000 Dreiecken bleiben davon unberührt.
2. **Farbbilder mit WebP-Güte 88** bringt wenig: in vier Stichproben 1 bis 24 % je Bild, bei Güte 92 kaum etwas oder sogar mehr Daten. Glanz- und Normalenbilder werden dabei größer. Ich rate davon ab.
3. **Arenabilder** sind schon knapp. Stärkere Kompression sähe man, weil sie aus 8 m Höhe drei- bis vierfach vergrößert erscheinen.

## Messwerkzeuge (`messen/`)
`uebertragung.mjs` zählt Bytes, `langsam.mjs` bremst die Leitung, `grafikspeicher.mjs` mit `speicher.js` zählt Grafikspeicher, `bild-dist.mjs` macht die Vergleichsszenen. Große Partien einzeln laufen lassen, zwei zugleich sprengen den Speicher der Cloud-Maschine.
