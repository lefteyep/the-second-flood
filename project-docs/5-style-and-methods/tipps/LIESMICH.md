# Tipps und Einführung für neue Spieler
Patch gegen quellstand-28-zwischen, für die Version nach 0.8. Einspielen: `git apply tipps.patch` (oder `patch -p1`) im Ordner mit `game/`. Danach `node tools/texte.mjs -v` (0 fehlend in en.js).

## Was es tut
- Einführung in 7 Schritten, einmal für neue Spieler und immer über „Einführung“ auf dem Titelbild. Danach einzelne Tipps, wenn sie helfen (17 Stück, jeder einmal, 14 s Pause). Dringende Tipps unterbrechen ruhige, der ruhige kommt später wieder.
- Ausschalten in der Meldung oder in den Einstellungen („Tipps im Spiel“: An / Aus / Von vorn). Bleibt nach dem Neuladen aus.
- Drei Grundregeln zuerst auf dem Ladebild. Online-Partien zeigen keine Tipps (wie bisher).

## Technik
- game/js/ui/tutorial.js liest nur den Stand der Simulation; js/sim ist unverändert.
- Neue Einstellung `tipps` ersetzt `hints` (die schaltete sich früher nach der Einführung selbst ab). Gesehenes: `fw.tippsGesehen`.
- Kasten `.lehre`: links 1.6rem, Unterkante 35rem über dem Bildrand (die Karte ist jetzt 33.4rem hoch), 28rem breit, 12 bis 21rem hoch. `.zeigtauf` umrandet das Teil, von dem der Tipp spricht (nur outline).
- Gesuchte Klassen: .kopf .bildnis .karteklein .ware (sechs) .taste .stufe .truppenzeile .volkstasten .seitentasten

## Geprüft
Einführung, alle 17 Tipps mindestens einmal ausgelöst (seltene mit gestellter Lage), Englisch und Deutsch, 1920x1080, 4K, 1280x720, 1024x768, 2560x1080, tests/sim 42 von 42. Nicht geprüft: Touch-Texte, alte Oberfläche (?ui=neu), Bildzeit auf dem PC. Testskripte: test/
