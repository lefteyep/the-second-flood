# Probefigur Fußsoldat (Menschen), neue Methode

Vorlage: `bilder/voll/12-modellblatt.jpg` (erster Entwurf). Gültig ist seit dem 23.12. der neue Entwurf, siehe `../entwurf-2-stahlfedern/`.

## Dateien
- `Footman.fig`, `Footman.txt`, `T_Footman_C/N/O.png`: Unreal, gleiches Format wie `modelle/methode/`, 40.000 Dreiecke, 4 Stufen, 2048er Texturen, 7 Bewegungen.
- `web/Footman.glb`: leichte Browser-Fassung.
- `vergleich-nah.jpg`, `vergleich-spielgroesse.jpg`, `vergleich-im-browser.jpg`: Artwork, alte Figur, neue Figur.
- `skripte/`: alles zum Nachbauen.

## Methode
1. Jedes Teil bekommt seine Maße in Pixeln direkt vom Modellblatt (vorn, Seite, hinten). `foot.px()` rechnet Pixel in Meter um.
2. Umriss mit `sil.py` gegen das Blatt messen (Stand: vorn 94 %, Seite 86 %, hinten 91 %).
3. `paint.py` überträgt die gemalten Farben je Material aus den drei Ansichten. Direkt gemalt wird rund ein Viertel der Punkte, der Rest kommt aus Nachbarflächen.
4. `game.py` rechnet alles auf das Spielmodell herunter, mit Skelett und Bewegungen der alten Methode.
5. Immer zuerst in Spielgröße neben `02-spielansicht-nah.jpg` prüfen (`vergleich.py`).

## Fallen
- Stahl mit der Helligkeit des Modellblatts wird unter der Spielkamera fast weiß. In `game.py` ist er darum auf 66 % abgedunkelt.
- Das Modellblatt zeigt viel weniger blauen Stoff als die Spielansicht 02. Schal und kurzer Umhang (`cape()` in `foot.py`) sind darum nach 02 ergänzt und stehen nicht auf dem Blatt. Abschalten: `foot.GAME=False`. Die Umrissmessung gilt ohne sie.
- Schwarze und weiße Fehlpunkte im Browser kommen von Normalen, die nach dem Verkleinern gegen ihre Fläche zeigen. Das `fig2glb.py` hier repariert sie.
- Der Bodenschatten im Blatt verfälscht die Umrissmessung unterhalb von Bildzeile 862.
- `game.py` mit `QH=.6` braucht einige Minuten ohne Grafikkarte. Zum Ausprobieren: `QH=.4 python game.py fast`.
- `fig2glb.py`: `WEB` ist ein Unterordner von `FIG_OUT`, kein voller Pfad.
- Die Skripte nutzen feste Pfade unter `/root/w`; vor dem Start anpassen. `ref_b.png` ist der Ausschnitt [280:1190, 0:1310] des Modellblatts.

## Geprüft und nicht geprüft
- Geprüft: `.glb` geladen in der gestellten Probeszene des echten Browser-Spiels mit dem neuen Licht (`skripte/browser/`), Haltung und Angriff.
- Nicht geprüft: Unreal, der normale Spielablauf im Browser (dessen Figurenlader erwartet ein anderes Dateiformat mit anderen Knochennamen) und die Bildrate.
