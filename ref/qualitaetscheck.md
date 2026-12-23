# Qualitätscheck für die Spielgrafik (Stand 23.12.2026)
Die Bilder in voll/ sind der Maßstab (meist 2720 Pixel breit, die Arena 1524). In vorschau/ liegen dieselben Bilder klein, mit etwa 600 Pixeln. Ganz nah betrachtet sind die Spielszenen etwas weich, das ist kein Vorbild für die Texturen. Es ist Konzeptkunst, keine fertigen Spielmodelle.

## Welches Bild wofür
| Datei in voll/ | Maßstab für |
| --- | --- |
| 01-schluesselbild | Stimmung, Licht, Heldenpose, Titelbild |
| 02-spielansicht-nah | WICHTIGSTES BILD: Spielkamera, Lesbarkeit, Bodenhelligkeit |
| 03-armee-menschen, 04-armee-orcs | Umriss, Größe und Material aller 12 Einheiten, Reihenfolge = Stufe 0 bis 5 |
| 05-helden | Yrsa, Orvell, Tamrin, Gorrak, Shezra, Urmok (von links) |
| 06-arena | Aufbau und Farbstimmung der Karte |
| 07-kasernen | Ausbau in drei sichtbaren Schritten (Stufe 0-1, 2-3, 4-5) |
| 08-schlacht-weit | Volle Schlacht aus weiter Kamera |
| 09-drehbruecke | Stellung A (links) und B (rechts), Runen leuchten bei Warnung |
| 10-volkswahl | Hintergrund der Volkswahl |
| 11-zauber | Form und Farbe der Zauber: oben Menschen, unten Orcs |
| 12-modellblatt | Fußsoldat und Krieger von drei Seiten, Vorlage zum Modellieren |
| 13-belagerung | Endphase, Feuer und Zerstörung |
Dazu: oberflaeche-spielansicht.jpg und oberflaeche-volkswahl.jpg (Aufbau der Oberfläche, 1920 x 1080).

## Farben
Menschen: Stahl #AEB7C2, Weißgold #E2BD6B, Königsblau #1F4394. Orcs: Haut #6F8A3A, dunkles Eisen #3A3C40, Knochen #D9CFB0, Blutrot #8A2024.
Teamfarben (auf Umhang, Schild, Banner, Bodenring): Blau #3F7BE0, Rot #D8383D, Grün #3FAE5A, Gelb #E3B53A.
Achtung: In den Bildern sind Menschen immer blau und Orcs immer rot. Im Spiel zeigt die Farbe das TEAM. Ein Orc in Team Blau trägt blauen Stoff. Das Volk erkennt man an Form, Haut und Metall.

## Bekannte Abweichungen in den Bildern (nicht nachbauen)
- Der Schild des Orc-Kriegers trägt in 04 und 12 verschiedene Zeichen. Gültig: zwei gekreuzte Hauer.
- Yrsas Helm hat in 10 einen Vogelkopf, in 05 nicht. Gültig: 05, Flügel ohne Vogelkopf.
- In 08 zeigen die Brückenarme eine freie Ansicht. Gültige Karte: 06 und match.json.

## Prüfliste: jedes Modell muss alle acht Punkte bestehen
Test: Screenshot aus der Spielkamera in 1920 x 1080, daneben das Konzeptbild.
1. Umriss: als schwarze Fläche in Spielgröße sofort erkennbar, auch Fußsoldat gegen Runenwächter und Krieger gegen Berserker.
2. Hell oben, dunkel unten: Kopf und Schultern am hellsten, Stiefel am dunkelsten.
3. Teamfarbe von oben sichtbar, etwa 15 bis 25 Prozent der sichtbaren Fläche.
4. Volk an der Form erkennbar: Menschen gerade und glatt, Orcs schief und zackig. Probe in Graustufen.
5. Boden ruhiger und dunkler als alle Figuren (Sättigung 0,2 bis 0,4).
6. Material: Metall glänzt klar, Stoff, Leder und Haut bleiben matt. Kein feines Rauschen.
7. Größe: Held etwa 1,3-mal so groß wie ein Grundsoldat, Oger 1,6-mal, Kriegsbestie 2,5-mal.
8. Volle Schlacht: mit 200 Soldaten bleiben Held, Zauberflächen und Teams lesbar, bei mindestens 60 Bildern pro Sekunde.
Die Prozent- und Größenwerte in 3 und 7 sind meine Startwerte und dürfen nach dem Test angepasst werden.

## Startwerte für Unreal Engine 5 (aus Paulos Vorgabe)
- Kamera: Neigung -55 bis -60 Grad, Sichtfeld 35 bis 45 Grad, Abstand 1200 bis 1600.
- Figuren-Material: Verlauf hell nach dunkel von oben nach unten, Kantenlicht (Fresnel-Exponent 3 bis 5) nur an oberen Kanten, eine Maskentextur (R Umgebungsschatten, G Rauheit, B Metall, A Kantenlicht).
- Licht: warme Sonne -55 bis -70 Grad, kühles Himmelslicht, Lumen indirekt 1,0 bis 1,5.
- Bild: feste Belichtung, Bloom 0,3 bis 0,5, keine Bewegungsunschärfe auf Effekten.
- Zauber: Vorwarnung 0,15 bis 0,4 s (Spalte Telegraph in abilities.csv), Einschlag, schnelles Ausblenden. Der Rand der Fläche ist immer sichtbar.
- Viele Soldaten: Unreals Animation Sharing berechnet Animationen je Gruppe statt je Figur (Quelle unten). Erst messen, dann entscheiden.

## Quellen
- Valves Leitfaden für Dota-2-Figuren behandelt klare Umrisse, Helligkeitsverläufe, Farbschemata und ruhige Flächen, und prüft Figuren im Spielzusammenhang (Zusammenfassungen: https://www.cgchannel.com/2012/06/valve-releases-useful-character-design-guide und https://gamedeveloper.com/design/take-a-gander-at-how-valve-designs-the-look-and-feel-of-i-dota-2-i-heroes). Das Original konnte ich nicht öffnen.
- https://dev.epicgames.com/documentation/unreal-engine/animation-sharing-plugin-in-unreal-engine
