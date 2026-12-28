# Yrsa (Heldin der Menschen), fertige Figur

Vorbild: bilder/v3/menschen-yrsa-modellblatt.png. Kopf, Haar und Zopf: modelle/probe-gesicht/spiel/. Bewegungen: modelle/bewegungen/yrsa/.

## Dateien
| Datei | Inhalt |
|---|---|
| spiel/HE_Captain.glb + .json | Spieldatei: fünf Stufen mit fehlerMm, 34 Bewegungen (mit den fünf Flutbewegungen), 14 MB. Ersetzt game/assets/units/HE_Captain.* |
| voll/yrsa-voll.glb | 489.133 Dreiecke, Texturen 4096 x 5120, ohne Bewegungen, für Porträt und "Ultra" |
| voll/texturen/ | Körper-Texturen 4096 (C mit Teammaske im Alpha, O = Schatten/Rauheit/Metall, N), Farben seit Runde 5 mit Anpassung an das Spiellicht |
| szene/HE_Captain.glb | volles Netz für die Szenen (assets/units/voll/), mit voll-bau.mjs zu genau dieser Spieldatei gebaut; immer zusammen austauschen |
| roh/ | erste grobe Fassung, nur noch für die Bewegungen |
| spiel-patch/held-lesbar.patch | Änderung am Spiel (Stand 7): breites weiches Randlicht statt weißer Punkte, Helden 1,26 statt 1,14 groß |
| spiel-patch/held-nah-fern.patch | für Stand 9-zwischen: Wolle spiegelt den Himmel nicht mehr (graue Streifen weg); mit der Entfernung wird der Umhang blauer und Schultern und Brust heller |
| bilder/, skripte/ | Bilder und alle Skripte |

## Spieldatei
- Dreiecke mit Kopf: LOD0 279.253, LOD1 94.938, LOD2 61.286, LOD3 29.911, LOD4 17.405 (Runde 7). Abweichung (fehlerMm) 0,9 / 2,0 / 5,3 / 8,0 / 15, gemessen mit dev.py und am Fußsoldaten geeicht. Je Stufe EIN Netz, EIN Material, wie crowd.js es braucht.
- EIN Textursatz 2048 x 2560: oben der Körper, unten der Kopf (1024 x 1024, in zwei Hälften nebeneinander gelegt, split_head in paket.py). Gepackt (BC7) rechnerisch etwa 21 MB, geplant waren 17 MB.
- 32 Gelenke b0 bis b31, höchstens 3 je Punkt. Höhe 1,85 m.
- Teammaske im Alpha der Farbe, höchstens 0,94. Die Farben sind in paket.py (game_light) auf die Formeln von Stand 7 (materials.js) abgestimmt. Ändern sich dort Teamfarbe oder Metall, dort nachstellen: CLOTH = Helligkeit des Tuchs, STEEL_LIFT = Helligkeit des Stahls.
- crowd.js, startCast für W: siehe modelle/bewegungen/yrsa/LIESMICH.md.

## Neu bauen
1. runx.sh ZIEL MALORDNER: Form, Bemalung, Texturen (TRIS=330000 SIZE=4096 QH=.36 QL=.25, etwa 7 Minuten).
2. levels.sh ZIEL 4096, dann bau.sh ZIEL: Stufen, Kopf, Bewegungen, Spieldatei (unter einer Minute). Neues Haar oder neue Bewegungen brauchen nur bau.sh.
3. yrsa-im-spiel.mjs (nach tools/ des Quellstands): Bilder im echten Spiel.

## Gepunktete Linie am Umriss
Jeden Effekt einzeln abgeschaltet, gleiches Standbild: Die dunkle Linie ist der Umriss-Effekt der Arena (U.kontur), die weißen Punkte sind das dünne Randlicht in materials.js. Das Nachschärfen verstärkt beides nur. Die Figur selbst ist sauber. Lösung: spiel-patch/held-lesbar.patch.

## Dritte Runde: letzter Malgang im Texturraum (skripte/finish.py)
finish.py weiß für jeden Bildpunkt der Textur, wo er auf der Figur liegt, und malt Wolle, Schmutz, Kratzer und Webkante ohne neuen Export (30 Sekunden). Die Farben stehen dort schon in den Formeln des Spiels, paket.py nimmt dann T_Yrsa_*_spiel2048/4096.png und überspringt game_light. Stellen: G0 = Helligkeit der Wolle, .74 = Teammaske des Umhangs, 1.75 = Brustplatte, .56 = Federn.
Umhangspangen ohne Strahlen (Vorgabe: keine Räder). yunfold.py: Umhang wird in kleinen Stücken abgewickelt; vorher hatte ein Zehntel der Fläche fast keine Bildpunkte und sah verschmiert aus.
held-lesbar.patch enthält jetzt auch: weiches Licht nur für Helden (FW_HERO_FILL), glatterer Stahl nur für Helden, Randlicht ohne Aufhellung dunkler Stoffe. Er passt auf Stand 7 und 8-zwischen.

## Vierte Runde
- Umhang neu geformt: 20 ungleiche Falten zwischen wandernden Tälern (cloak() in yrsa.py), breiter und weiter hinten am Saum.
- blattpose.py stellt die Spieldatei in Haltung, Maßstab und Licht des Modellblatts neben das Blatt, mess.py misst beide Farben an gleichen Stellen. Damit finish.py nachstellen, nicht nur im Spiel.
- finish.py: G0 .038 und Maske .82 (Umhang), Vordertuch .054, Kragen .050, Brust 1,08, Rock 1,85, Schultern .50, Leder dunkler, Klinge 1,5.
- stufen_yrsa.mjs (von bau.sh aufgerufen): Zwischenstufen, fehlerMm, Klinge 1,2- bis 1,9-mal so breit, damit sie von weitem nicht flimmert.
- paket.py: Kiefergelenk behält ein Zehntel, der Rest hängt am Kopf (Nase und Oberlippe bleiben ruhig).
- Neue Schwerthaltung aus modelle/bewegungen/yrsa ist drin.

## Geprüft und offen
Zweite Runde: neuer Umhang (wenige große, ungleiche Falten, dicker, tiefer zerrissen), neuer Kopf mit Haar. Sieben Bewegungen mit der fertigen Datei angesehen (bilder/yrsa-runde2-bewegungen.jpg, Umhang dort weiß, weil die Teamfarbe erst im Spiel dazukommt). Locken bleiben an Kragen und Federn sauber. Bekannt: im großen Schlag (ult, Mitte) schaut von hinten kurz das ausgestreckte Bein durch den Umhang.
Geprüft in Stand 7 ohne Grafikkarte: Laden, drei Stufen, Farben, Kampf. In der Testseite dev/crowd.html stürzte Stand 7 bei den Kasernen ab (BAU[name] fehlt); für die Bilder in meiner Kopie abgefangen.
Offen: Bildzeit und Packen auf Paulos Grafikkarte, Kiefer in Bewegung, andere Teamfarben, Helm (nicht gebaut).

## Fünfte Runde
- Taille schmaler: taille() in yexport.py, am Gürtel 15 % (tonbild.py, Ton vorne und Seite).
- Kopf 6 (kopf6/, vom Gesichter-Thread) statt Kopf 5: skripte/kopf/bau6.py. Untere Gesichtshälfte dort zusätzlich bis 12 % schmaler (q=.12). Gemessen mit lm1.py gegen yrsa-koepfe-b.png: Kieferbreite im Verhältnis zur Gesichtshöhe 4 % schmaler als gemalt, im Verhältnis zum Augenabstand 5 % breiter.
- Haar aus rund 180 getrennten Locken über dunklem Grund: haar.py, farbe6.py. Neues Haar vom Gesichter-Thread kommt nach haar6/.
- FEHLER BEHOBEN: Die Normalen-Textur war bis Runde 4 mit Grün nach unten verpackt, das feine Relief also verkehrt herum beleuchtet. Alte Dateien (Spiel 0.7) deshalb ersetzen.
- Federn mit Mittelrippe, Lederfalten als schmale Grate (folds()), wärmerer Stahl, Kratzer (finish.py).
- Die Skripte in skripte/kopf/ erwarten ihren Ordner unter /home/claude/y/k5.
- Angesehen: sechs Bewegungen (bilder/runde5-bewegungen.jpg). Offen: Bildzeit auf der Grafikkarte mit 279.253 Dreiecken in der nächsten Stufe.

## Sechste Runde
- Haar aus haar6/ (Gesichter-Thread) mit kopf6b, eigener Zopf: BAU=bau7 bash alles.sh (bau7.py, farbe7.py). HF und HR in farbe7.py = Farbe und Rauheit des Haars im Spiellicht.
- bau.sh und stufen_yrsa.mjs: Zwischenstufen verringern nur noch den Körper; Kopf und Haar bleiben die eigens gebauten Stufen, sonst werden Locken zu Splittern.
- Bilder: runde6-gesicht.jpg, runde6-figur.jpg, runde6-bewegungen.jpg.

## Siebte Runde
- haar6/ Fassung 2: Mittelscheitel, lose Welle an der Schläfe, Sommersprossen, deutlichere Narbe, ruhigere Augen. bau7.py liest eine Kopie von haar6/ in k5/h6. Alles neu bauen: neu7.sh. Bilder: runde7-*.jpg.


## Achte Runde: im Gewühl gut zu sehen (2026-12-24)

- Haar Version 3 (haar6), Haarfaktor .46/.41/.34 (wärmer), Umhang und Tuchbahn etwas heller (finish.py).
- Dreiecke der Spieldatei: 300.745 / 94.938 / 61.286 / 29.911 / 17.405; volles Modell 510.625.
- HE_Captain.json hat `"groesse": 1.1`. Das Spiel liest den Wert erst mit dem Patch.
- `spiel-patch/held-im-gewuehl.patch` für quellstand-16-zwischen (`patch -p1`, Dateien game/js/render/materials.js und crowd.js). Gilt für alle Helden: Stahl an Schulter und Brust wird mit der Entfernung heller, dunkler Teamstoff kräftiger, das Aufblitzen bei Treffern schwächer, und blau gemalter Stoff nimmt in den Teams Rot, Grün und Gelb deren Farbe an (vorher fast schwarz).
- Ursache des Graus: Der Zweig FLAECHE in materials.js hatte die ältere Stahlaufhellung für Helden nicht übernommen.
- Geprüft als Standbild (bilder/runde8-kampf.jpg; links dieselbe Figur ohne Patch). Skripte: skripte/yrsa-kampf.mjs, yrsa-farben.mjs (nach tools/ des Quellstands legen), kampfvgl.py. Nicht gemessen: Bildzeit auf dem PC.


## Neunte Runde: Umhang und Zopf wehen wie im Gemälde (2026-12-24)

- Figur, Gesicht, Taille und Texturen sind unverändert (gleiche Netze wie Runde 8). Neu sind nur die Bewegungen von sieben Gelenken: capeA, capeB, capeC, capeL, capeR, braid, braid2. Alle anderen Gelenke haben dieselben Werte wie vorher.
- Im Lauf, bei Schlägen und Fähigkeiten wächst der Umhang auf bis zu 1,45-fache Länge und am Saum 1,95-fache Breite, der Zopf auf rund doppelte Länge, und beide wehen nach hinten. Im Stand reicht der Umhang bis knapp über den Boden, der Zopf liegt vorn wie im Modellblatt. Beim Sterben und Treiben im Wasser wächst nichts.
- Die Clips haben deshalb bei diesen sieben Gelenken auch eine Größenspur (scale). `bewegungen/yrsa/skripte/write.mjs` kennt sie nicht: neue Dateien nur mit `skripte/umhang/einbau.mjs` und `skripte/umhang/neu/yrsa.json` bauen, sonst ist der alte Umhang wieder da.
- Neu rechnen: `python skripte/umhang/yrsa.py`, dann `python skripte/umhang/weit.py` (setzt nur die sieben Gelenke in die alte Bank alt/ ein). Stellwerte in ymotion.py: LONG, WIDE, FLY, BRAID, flight(). Zusammenbau: skripte/bau9.sh.
- Geprüft als Standbilder in quellstand-20 (Lauf, Zweikampf mit Gorrak, Gedränge): bilder/runde9-umhang.jpg, Skript yrsa-umhang.mjs. tools/schlank.mjs erhält die Größenspur. Nicht geprüft: Bewegung am laufenden Bild und Bildzeit auf dem PC.
