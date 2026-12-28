# Texte des Spiels, eine Datei je Sprache (24.12.2026)
- `de.js`: alle deutschen Texte, nach Fundstelle sortiert (ui/hud, ui/screens, data/units ...). Links der Schlüssel (nie ändern), rechts der sichtbare Text.
- `en.js`: englische Texte, alle Schlüssel aus de.js, dazu 21 Texte, die in de.js fehlen (13 kurze Bausteine wie " bis ", "nah", "fern" und 8 Meldungen der Flut aus flut/flut.patch).
- `{0}`, `{1}` sind eingesetzte Werte und müssen vorkommen, die Reihenfolge im Satz ist frei. `{a}` Wert, `{r}` Radius, `{w}` Reichweite.
- Leerzeichen am Anfang und Ende eines Schlüssels ("Team ", " Gold") bleiben auch in der Übersetzung stehen, dort wird etwas angehängt.
- Zahlen in englischen Sätzen mit Punkt (0.8), kurze Wörter für Knöpfe, Prozent ohne Leerzeichen (20%). Namen nach welt/namen.md.
- Was unter data/units, heroes, abilities und upgrades für Elfen und Untote steht, ist noch nicht im Spiel, bitte trotzdem übersetzen.
- Fehlt ein Eintrag, zeigt das Spiel den deutschen Satz.
Die Sprache folgt dem Browser und lässt sich in den Einstellungen umstellen. Fertige en.js bitte hier ablegen und mir Bescheid geben.
- Fürs Englische im Code nötig: Zahlen in ui/dom.js (`num`, `dec`) mit 'en-US' statt 'de-DE'; in ui/texts.js das Einsetzen des Leerzeichens vor % (`'$1 %'`) weglassen, ebenso ' %' in den Tabellen.
- Einheitlich: Barracks Level (nicht Tier), Troops, Center, slain. Fähigkeiten passen zu den gesprochenen Sätzen ("Falcon storm!" = Falcon Storm).
- Volksnamen (24.12.2026): Steelcrown, Greentusk, Silentwing, Nightsworn, in beiden Sprachen gleich, Ein- und Mehrzahl gleich, im Satz mit Artikel ("die Greentusk", "the Greentusk"). Die Schlüssel links ("Menschen", "Orcs" ...) bleiben. Deshalb muss auch Deutsch über de.js nachschlagen, sonst zeigt das Spiel den alten Schlüssel. "Menschen" usw. nicht blind im Code ersetzen: ui2/texte.js baut daraus Bildnamen (WAPPEN_Menschen.webp).
- Keine Motten- und Eulennamen: Maelis Abendlicht / Evenlight, Dämmermal / Dusk Mark, Dämmersturm / Dusk Storm, Rindenschlaf / Bark Slumber, Mondblende / Moonblind. de() macht aus "Maelis" den Schlüssel "Mälis"; ohne Nachschlagen steht der Name auch im Deutschen falsch da.
- "voll" ist Text (Laden, englisch "max") und zugleich ein Bildname: svg('voll') für den Vollbildknopf. Den Bildnamen nicht übersetzen, sonst bleibt der Knopf leer.
- Karte Amboss (karten/amboss): 7 Texte am Ende. "Sterneisen" / "Star Iron" ist der Name der Wirkung; im Code fehlt dafür noch der Eintrag sterneisen in BUFFS (ui/texts.js).
- Maelis ist Priesterin (Magie und Heilung) / Priestess (Magic and Healing), W heißt Silberband / Silver Ribbon (Wunsch von Paulo, regeln/browser-patch/maelis-10.patch). Für quellstand-10: namen-quellstand-10.patch, nach maelis-10.patch einspielen.
