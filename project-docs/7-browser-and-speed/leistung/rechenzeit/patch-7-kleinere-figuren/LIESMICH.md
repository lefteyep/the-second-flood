# Patch 7: kleinere Figurendateien und keine falschen Farbstreifen

Stand 24.12.2026, Grundlage quellstand-15-zwischen. Es ändern sich nur 19 Figurendateien, kein Spielcode. Alles ist in der Cloud geprüft, auf dem PC ist noch nichts gemessen.

## Ergebnis
- Alle 42 Figurendateien zusammen: 196 MB vorher, 162 MB nachher. Die veröffentlichte Fassung ohne die drei neuen Völker: 240,5 MB vorher, 220,2 MB nachher.
- Die Formdaten aller Figuren brauchen auf der Grafikkarte 179 statt 207 MB.
- Bei neun Figuren waren in den leichteren Stufen falsche Farbstreifen. Sie sind weg oder fast weg. Bilder: `bilder/` (oben alt, unten neu, Kamera 50 Grad).
- Die feinste Stufe bleibt überall erhalten.

## Einspielen
1. `node einspielen.mjs <Spielordner>` ersetzt nur Dateien, die noch genau die aus quellstand-15-zwischen sind. Alles, was jemand inzwischen geändert hat, bleibt liegen und wird mit dem passenden Befehl genannt.
2. `tools/flicken.mjs` und `tools/kleiner.mjs` nach `tools/` legen. Für jede neue Figur einmal `node tools/kleiner.mjs Name.glb` laufen lassen, bei Farbstreifen vorher `node tools/flicken.mjs Name.glb`. Reihenfolge: erst flicken, dann kleiner.
3. Die alten Dateien liegen unverändert in quellstand-15-zwischen.tar.gz.

## Was die beiden Werkzeuge tun
- `kleiner.mjs`: Punkte auf 1/32768 m gerundet, Normalen, Gewichte und Bildkoordinaten mit 16 Bit, Bilder ohne Verwendung entfernt, danach wieder gepackt. Die Bilder selbst werden nicht neu komprimiert.
- `flicken.mjs`: Jedes Dreieck, dessen Ecken in verschiedenen Bildstücken liegen, bekommt ein einziges. Lage, Dreieckszahl und fehlerMm bleiben gleich.

## Farbstreifen: Befund
Die Meldung des Dunefang-Threads stimmt. Von 21 geprüften großen Figuren sind 9 betroffen: HE_Warlord, TS_CrabRider, TS_ShieldSoldier, HU_Knight, OR_Warrior, OR_AxeThrower, DF_HyenaWarrior, leicht HU_Crossbow und HU_Footman.

Anteil der Fläche mit falscher Farbe gegenüber der feinsten Stufe:

| Figur | Stufe | vorher | nachher |
|---|---|---|---|
| HE_Warlord | 12.000 | 8,5 % | 0,6 % |
| TS_CrabRider | 30.000 | 6,1 % | 1,7 % |
| TS_ShieldSoldier | 8.000 | 4,0 % | 0,2 % |
| HU_Knight | 20.000 | 3,0 % | 1,5 % |
| DF_HyenaWarrior | leichteste | 8,7 % | 6,3 % |
| OR_AxeThrower | leichteste | 7,3 % | 6,8 % |
| OR_Warrior | leichteste | 6,0 % | 5,7 % |

- Ich habe die Stufen geflickt und nicht mit dem reparierten Skript neu gebaut. So bleiben Form und fehlerMm genau gleich. Beim Warlord liefern beide Wege denselben Wert.
- Bei den letzten drei Figuren kommt der Rest von Mähne und Fell, nicht von den Streifen. Bei OR_Warrior bringt ein Neubau etwas mehr (4,2 statt 5,7 %).
- TS_CrabRider hat in der Stufe mit 17.000 Dreiecken noch sichtbare Streifen an Beinen und Decke. Ihr Fehler ist 88 mm, sie kommt also nur weit weg oder bei sehr vielen Figuren dran. Hier lohnt ein Neubau der Stufe.
- Andere Ursache, nicht behoben: leichte Farbabweichung in den leichten Stufen von TS_HarpoonCrab (5 bis 10 %), DF_WarMastodon (3 %), BH_Ox und BH_OxRider (2 bis 4 %).
- Das reparierte Skript des Dunefang-Threads kann gepackte Dateien nicht schreiben, weil der Packer nicht angemeldet ist. `messen/stufen-neu.mjs` ist dieselbe Fassung mit dieser Korrektur.

## 1. Was der Start lädt
- Schon in Stand 15 laden nur Völker und Helden, die mitspielen. Die zweiten Helden kommen erst nach 40 Sekunden, einer alle 8 Sekunden. Die Musik wird beim Abspielen geladen.
- Später laden ließe sich nur noch die feinste Stufe. Das ist nicht gebaut: Sie wird schon in der Starthöhe gebraucht, weil die nächste Stufe oft mehrere Millimeter abweicht. Man sähe also ein Umspringen.

## 2. Texturgrößen bei 8 m und 4K
Die Kamera zeigt dort etwa 390 bis 480 Bildpunkte je Meter.
- Die Farbbilder sind fast nirgends zu groß, die meisten sind sogar gröber als das Bild (Warlord 92, Knight 103, CrabRider 127, Rauk 155 Punkte je Meter). Kleinere Farbbilder würde man sehen.
- Zu groß sind die fast schwarzen Leuchtbilder mit 2048 bei HE_StormMage, HE_Shaman, HE_WarPriest und HU_Cannon sowie mit 1536 bei OR_BoarRider. Halbieren spart je etwa 4 MB Grafikspeicher. Nicht gebaut, weil der Gewinn klein ist.
- Unbenutzte Teambilder mit 2048 steckten in Rauk, Warlord, AxeThrower, Warrior, CrabRider und ShieldSoldier. Sie sind jetzt entfernt.
- Normalenbilder nicht von JPEG nach WebP umwandeln: Das verfälscht sie deutlich (PSNR 25 bis 36).

## 3. Grafikspeicher
Gezählt in der Cloud, Partie mit vier Völkern, ohne die Zielbilder für 4K:

| Partie | Speicher |
|---|---|
| Menschen, Orcs, Elfen, Untote | 879 MB |
| Menschen, Tideshell, Bronzehorn, Dunefang | 1190 MB gezählt, geschätzt rund 1000 MB auf dem PC |

Bei der zweiten Partie blieben in der Cloud 29 Bilder ungepackt, weil das Packen ohne Grafikkarte länger als die erlaubten 60 Sekunden dauert. Ob das auf dem PC nie passiert, zeigt die Messung unten.

Schätzung für alle sieben Völker in fertiger Qualität (in einer Partie sind immer nur vier): Arena, Gebäude und Effekte rund 0,6 GB, 28 Figuren zu je etwa 30 MB rund 0,8 GB, Zielbilder für 4K auf hoch rund 0,7 GB. Zusammen etwa 2,1 GB von 8 GB. Selbst wenn jede Figur drei Bilder mit 4096 bekäme, wären es etwa 3,5 GB. Der Grafikspeicher ist also nicht der Engpass, die Dateigröße beim Laden schon eher.

## Geprüft
- Vier Szenen derselben Partie: Regeln Punkt für Punkt gleich (gleiche Prüfsummen).
- Bilder: In Szene 2 bis 4 weichen höchstens 0,06 % der Bildpunkte sichtbar ab. In Szene 1 waren es 2,5 %, weil ein Nebelfetzen woanders lag; mit festgehaltenem Zufall bleiben 0,004 %.
- Alle 19 geänderten Figuren einzeln in jeder Stufe gegen die alten gestellt, alle laden.
- Bei allen 42 Dateien sind Namen, Stufen, Dreieckszahlen, fehlerMm und Bewegungen gleich.
- Je eine Partie mit den alten und den neuen Völkern bis ins Spiel geladen.
- Nicht erneut gelaufen: Netztests und packen.mjs, weil kein Code geändert ist.

## Messung auf dem PC (offen)
1. Start mit sofortigem Klick, je dreimal mit Stand 15 und mit Patch 7: Zeit bis zum Spiel.
2. Partie mit Tideshell, Bronzehorn und Dunefang (`?voelker=neu`): In der Konsole darf „Bilder: kein Platz wurde frei“ nicht stehen.
3. Dieselbe Partie in 4K auf hoch: Grafikspeicher im Taskmanager ablesen und mit der Schätzung vergleichen.
