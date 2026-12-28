# Nach 0.8.4 (Browser-Thread), Stand 21:05 UTC, 24.12.
- schon in neu-sieben: Haldor, Bram, Batur, Varga, Nara, Harpunenkrabbe neu; raender/ruhige-raender.patch (Schalter ?ohnerand), dritte Helden an, Ansicht schau.js
- noch einzuspielen: leistung/rechenzeit/patch-18-schattennetze-in-stuecken/ ; oberflaeche/schilder-und-ringe/schilder-und-ringe.patch (Zeit auf dem PC messen); Patch 16, 17, tuch-am-feuer.patch in neu-084 übernehmen
- erwartet: Rauks Gesicht, wandernder Berg, Magma des Ambosses
- Dunefang-Tiere mit gewebtem Tuch: modelle/duenenfang/tiere/spiel/ (DU_Mastodon=DF_WarMastodon, DU_GoldWolf=DF_GoldWolf, DU_Hyena=DF_JawHyena), ohne Farbkorrektur; Ochsenkarte karten/ochse/neu: ochse.js + ochsenlager.js (nicht ochsenform.js), PC-Messung abwarten
- Kontaktschatten: kontaktschatten/LIESMICH.md, für 084-Zweige kontaktschatten-ohne-overlay.patch + overlay-082b.patch, Schalter ?ohnekontakt; erst Messfassung

## Stand 21:50 UTC
Eingebaut im Zweig neu-sieben und im Messstand 085-a: Patch 16 bis 19, Tuchlicht, Kontaktschatten, Schilder und Ringe, Ochsenkarte, Dunefang-Tiere mit Webtuch, Nahsicht, Auftrittslicht, HDR, Regelpaket 24 Nachtrag, Kameraarbeit der Szenen, Rauks neuer Kopf, Bram neu (21:33). Nur im Quelltext: Amboss-Magma und Ochsenkarte, denn die Heimatkarten passen nicht mit auf die Seite.
Erwartet: Haldor (Gesicht, Hände), Varga, Batur, Steelcrown-Soldaten, The Walking Mountain.

## Stand 22:30 UTC
Neu eingebaut in neu-sieben (nicht in 085-a): Haldor 3, Bram 5, Rauk Stand 8, Varga, Nara mit Ochse, Thessar (Szenenmodell passt noch nicht), Hadrek, Dunefang-Tiere nach der Kritik.
Geliefert, noch NICHT eingebaut:
- Maelis Stand 6: modelle/elfen/maelis/spiel/HE_MothSeer.glb+json, voll/HE_MothSeer-voll.glb
- Iva Fassung 5: modelle/tideshell-heldin/spiel/TS_Harpooner.glb wird HE_Iva.glb, ungepackt, ohne fehlerMm; wartet auf passendes volles Modell
- Bronzehorn BH_Axeman.glb (axttraeger/spiel), BH_HornArcher.glb (bogenschuetze/spiel); vorschlag-gemini/ NICHT nehmen, bis Paulo zustimmt
- Steelcrown-Soldaten: modelle/menschen/{fusssoldat,hellebardier,runenwache,ritter}/spielfertig/HU_*.glb, _full.glb für Szenenmodelle
- Shezra modelle/shezra/{spiel,szene}/HE_BladeDancer.glb, Urmok modelle/urmok/{spiel,szene}/HE_Shaman.glb (neu mit Glutbild)
- kommt noch: Kriegstier und Keilerreiter der Greentusk

## Stand 23:10 UTC
Messstand karten-1 liegt in browser/messstand-karten-1/ (Weg 1, 489 Dateien, 267,1 MB): Heimatkarten mit Auswahl im Menü, Auftrittsmodelle von Silentwing und Nightsworn für die zweite Seite. Erst nach 085-a messen.
Seit 22:30 eingebaut: Maelis, Iva, Batur, Axtträger, Bogenschütze, Ochsenreiter, vier Steelcrown-Soldaten, Urmok, Thessar mit passendem Szenenmodell, drei Silentwing-Soldaten, Kriegsbestie, Eberreiter, Harpunenkrabbe, Harpunier, Gorrak. Alle 19 Szenenmodelle passen zu ihren Kampfdateien.
Offen: Shezra (korrigierte Dateien), kammlinien.patch (passt nicht zur Kachelprüfung in lichtsparen.js), Oger (wartet auf Paulo).
Vor dem Einspielen auf die Spielseite: Lagerdateien zuerst auf die zweite Seite, dann auf der Spielseite das Einbetten anmelden.
Die helle „Hyäne“ auf der zweiten Seite war der goldene Wolf unter falschem Namen; behoben im Quelltext, kommt mit der nächsten Fassung der zweiten Seite.

## Stand 00:10 UTC, 25.12.: Fassung 0.9 (karten-2)
- Prüfling: browser/messstand-karten-2/ (Stand test-karten-2). Lebende Spielseite bleibt 0.8.5 = 1798154094-7654, bis der Koordinator den Befund vom PC meldet und das Einspielen anordnet.
- Zweite Seite ist schon auf dem Stand des Prüflings: 1798156178-7c0d, alle 423 Dateien geprüft, Rückweg 1798151515-f8c1.
- Fertig, aber nicht im Prüfling: messstand-karten-2/game-js-danach/game.js (md5 41811563c6822931f9fe1567964cc8de). Unterschied zum Prüfling nur zwei Stellen: Hinweis "stand-ins" im Völkermenü weg, Spiegelung in den Lachen der Tideshell bei flachem Blick begrenzt (weißer Fleck im Anflug). Auf Windows nicht geprüft.
- Danach, nicht mehr in 0.9: blass.patch mit Schalter ?ohnelichtkraft=blass; HDR am echten Bildschirm; neuer Orc-Krieger für die Siegszene; Lücke von 183 ms auf der Kieferkarte; grauer Kerzenturm hinter dem Auftritt der Nightsworn; Axtwurf startet bei "hit" an itemR; METALL-Liste in wucht.js; online.patch passt nicht mehr; Warnton der Brücke; Knopf "T" in kleinen Fenstern; gerade Wasserkante bei Sekunde 78 der Flut; Quellstand neu ablegen.
- Einspielen von 0.9 auf die Spielseite: 5 Pakete, Liste auf dem Rechner des Browser-Threads (/home/claude/plan09/pak09.json). Die 35 alten Dateien müssen mit dem dritten Paket weg, sonst wird die Grenze von 268.435.456 Bytes überschritten. game.js, css und data kommen im letzten Paket. Am Ende 460 Dateien, 250.527.952 Bytes (mit der neuen game.js 47 Bytes mehr).
- 0.9.1 ist seit 02:16 UTC live, siehe STAND.md.
