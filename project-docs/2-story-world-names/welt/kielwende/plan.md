# Tideshell: Plan für Einheiten, Kaserne, Ecke und 3D (24.12.2026, Fassung 4)
**Status: Entwurf. Der Name Tideshell ist von Paulo gewählt (früher Keelborne, Kielwende). Gebaut wird erst nach Paulos Ja.** Bei Widerspruch gilt ../../STAND.md. Welche Blätter gelten: ../../bilder/v4/keel/ZUSTAND.md.

**Nirgends:** Räder, Zahnräder, Winden, Seiltrommeln, Kräne, Rohre, Dampf, Uhrwerk, Handabdrücke, Schneckenhüte, Boote auf dem Rücken.

## Erkennungsform
**Männer:** nach Paulos Rückmeldung (24.12.) schwer und rau. Breite Schultern, eine flache Brustplatte aus Riesenmuschel, geschlossener Helm, matte angeschlagene Schale auf dunklem Eisen, Kettenzeug und Leder. Schild: Turmschild aus Krabbenpanzer, kein Fächer.
**Heldin, Priesterin, Bauten:** weißes Perlmutt mit goldenen Nähten und Muschelfächern bleibt, wie auf Paulos Vorlagen. Bei der Priesterin ist das unsere Annahme.
**Gültige Blätter:** ../../bilder/v4/keel/ZUSTAND.md (Ordner krieger/entwuerfe/, Soldat mit stacheligem Krabbenhelm). Tuch überall im Türkis des Soldaten.

**Teamfarbe:** Umhang, Tuchbahnen, breites Band auf dem Schild, Banner, Satteldecke. Von oben mindestens 15 %* der Figur (der alte Speerträger hatte 7 %).
Abstand zu den Menschen: bleiche raue Schale und Turmschild statt Stahlfedern, Harpunenspeer statt Schwert.

| Stufe | Einheit | Bild | Werte zuerst wie* |
| --- | --- | --- | --- |
| 0 | Schildsoldat | Turmschild aus Krabbenpanzer, Harpunenspeer, geschlossener Helm | HU_Footman |
| 1 | Harpunenschütze | Harpunenwerfer wie eine Armbrust, fünf Harpunen hinter einer länglichen, ungleichen Krabbenschale am Rücken (nie rund, nie mit Zacken ringsum) | HU_Crossbow |
| 2 | Scherenkämpfer | zwei Krabbenscheren an den Unterarmen, rechts riesig, links halb so groß | OR_Berserker |
| 3 | Gezeitenpriesterin | drei hohe, ungleiche Austernplatten am Rücken, Stab mit halb offener Riesenmuschel | EL_ThornWeaver |
| 4 | Scherenkrabbe mit Reiter | schmale dunkle Krabbe mit einer Riesenschere, ein Reiter mit Harpunenlanze | HU_Knight |
| 5 | Große Harpunenkrabbe | lebendes Tier mit Harpunengeschütz, Mast und Banner | HU_Cannon |

**Erste Heldin (von Paulo am 24.12. gewählt):** die Frau aus ../../drownmark-quelle/fruehe-bilder/brandwacht-kiel.png, genau nach dem Gemälde: Muschelkrone mit Zacken, weißer Schalenrock, lange türkise Schärpe, schwere Bronzeharpune mit Tau. Blätter: ../../bilder/v4/keel/heldenbild/. Werte zuerst wie HE_Captain.

**Idee, nicht entschieden:** Die Bronzekanone vom Hummer im Gemälde könnte das Geschütz der großen Krabbe werden. Paulos ausgesuchte Bilder zeigen dort eine Harpune, darum bleibt es vorerst dabei.

*Startwerte, nicht gemessen.

## Kaserne in drei Stufen (Halbmesser 5,5 m, 6 bis 11 m hoch)
Weiße, bauchige Porzellanmauern mit Goldbändern. 1. Runder Torturm mit Muschelrelief. 2. Zweiter Turm, Dach aus Muschelplatten, Tuch in Teamfarbe. 3. Leuchtturm in der Mitte, zwei Riesenmuscheln neben dem Tor, vier Banner.

## Ecke
Seemauer aus Porzellan mit Goldnähten, dahinter Brandung, großer Leuchtturm als Wahrzeichen am Standort aus ../bauvorgaben.md. Boden helle Platten, matt genug, dass weiße Figuren sich abheben: Boden mindestens deutlich dunkler als die Rüstung. Die Heimatkarte (Hafen) plant der Karten-Thread, gültiges Bild: 6-meervolk-hafen-c.png in ../../karten/heimat/.

## Bau in 3D
Werte mit * sind Startwerte, nicht gemessen.

**Reihenfolge**
1. Soldat: er ist am häufigsten im Bild und zeigt, ob der Stil im Spiel trägt.
2. Heldin.
3. Große Harpunenkrabbe, danach die kleine Reitkrabbe auf demselben Skelett.
4. Harpunenschütze (Körper und Skelett vom Soldaten), Kaserne, dann Scherenkämpfer und Priesterin, sobald deren Blätter gemalt sind.

**Weg je Figur** (wie Fußsoldat und Yrsa, ../../modelle/yrsa/LIESMICH.md)
1. Teile in Blender nach den Pixelmaßen des Blatts bauen, echte Dicke an jeder Platte. Umriss gegen das Blatt messen, Ziel 88 % oder mehr.
2. Gleichmäßig beleuchtet rendern, fotorealistisch übermalen lassen, Farbe zurücklegen (../../modelle/methode/malerei-zurueck/).
3. Farbe auf das Spiellicht abstimmen. Matte Schale dunkler als Papierweiß, sonst brennt sie im Spiel aus wie früher der Stahl.
4. Detailstufen: voll mindestens 300.000 Dreiecke (Paulos Vorgabe, für Nahansicht), im Spiel Soldat 96.000 bis 8.000 wie der Fußsoldat, Heldin etwa 163.000, 51.000, 15.000 wie Yrsa. Je Stufe ein Netz und ein Material.
5. Früh prüfen: 130 Pixel, 50 Grad, neben Mensch und Orc, in allen Teamfarben, auf dem echten Boden.

**Skelette** (Gelenke 0 bis 23 wie ../../modelle/bewegungen/SKELETT.md, höchstens 3 je Punkt; vor dem Bau mit dem Bewegungs-Thread abstimmen)

| Figur | zusätzliche Gelenke | Hinweis |
| --- | --- | --- |
| Soldat, Harpunenschütze | 24 neck, 25 padL, 26 padR | Schulterplatten starr auf pad, sonst durchstoßen sie beim Speerstoß den Helm. Schild starr auf itemL, Speer auf itemR |
| Heldin | 24 neck, 25 padL, 26 padR, 27 skirtL, 28 skirtR, 29 sash1, 30 sash2, 31 hair | Rockplatten sind starr und in vier Gruppen, sie schieben sich übereinander statt sich zu biegen. Schärpe endet über dem Boden. Harpune mit starrem Seil |
| Krabbe | eigenes Skelett, rund 40*: Körper, 8 Beine je 3, 2 Scheren je 4 (Schulter, Arm, Schere, Finger), Augen, Geschütz, Banner, Besatzung | starre Panzerstücke, je Punkt meist nur ein Gelenk. Geht seitlich versetzt vorwärts, Beine in zwei Vierergruppen |

**Schale ohne teures Material:** Schillern in Farbe und Rauheit gemalt, nur an abgewetzten Stellen. Farbwechsel nach Blickwinkel höchstens für die Heldin, erst nach Messung. Keine durchsichtigen Teile. Seepocken und Dornen an Schulter und Schild als echte Form, kleine nur gemalt, sonst flimmern sie.

**Kaserne:** drei Stufen aus gemeinsamen Teilen (Turm, Dach, Leuchtturm), damit jede Stufe die vorige weiterbenutzt. Licht der Laterne über die Leuchttextur. Dachschalen versetzt, kein Radmuster von oben.

**Kosten:** Soldat und Schütze teilen Körperteile und Skelett. Große Krabben sind breit: Abstoßung im Gedränge wie bei den langen Tieren prüfen (../../modelle/duenenfang/PLAN-3D.md, Abschnitt 3). Gesamtbild bleibt im Figurenbudget von 2,5 Millionen Dreiecken.

**Vor dem Start nötig:** Paulos Ja zu Soldat und Heldin, danach die endgültigen Blätter. Malstil laut STAND.md: realistisch, kein Foto.

## Risiken
- Bleiche Figuren auf hellem Pflaster verschwinden. Früh auf dem echten Boden prüfen.
- Dunkles Eisen und Vollhelm rücken den Soldaten näher an Menschen und Untote. Dagegen helfen bleiche Schale, Turmschild und Harpune. Mit dem Umriss-Test prüfen, auch im blauen Team.
- Soldat rau, Heldin edel: Sie müssen noch wie ein Volk wirken. Gemeinsam bleiben Schale, goldene Risse, Tuchfarbe und Harpune.

## Maße im Heer (vom Regel-Thread, 24.12. 02:55 UTC)
- Große Harpunenkrabbe bleibt so groß (Faktor 1), Radius 2,0 m, Mitte mindestens 1,7 m vom Rand von Schlucht und Brücke.
- Kleine Reitkrabbe: Radius 1,1 m, Körper höchstens etwa 3 m lang und 2,5 m breit.
- Zweiter Held: Vorschlag des Regel-Threads, noch nicht von Paulo gesehen: ein Mann mit schwerem Anker am Tau (Ankerwurf, Sog, Tau halten).
