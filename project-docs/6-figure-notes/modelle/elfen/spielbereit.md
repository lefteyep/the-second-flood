# Silentwing: aktueller Stand (24.12.2026, 07:00 UTC)
Paulos Wahl: Richtung "Evening Court", helles Silber, helles Haar. Alle Truppen sind in 3D gebaut und im Testspiel geprüft:
- fünf Soldaten und Weidenwidder: soldaten-stand-17/ (Spieldateien, Patch, Hinweise); volle Modelle in krieger/, hirschreiter/, weidenwidder/ und den Ordnern der übrigen Soldaten
- Helden Thessar und Sunnive, Königin Maelis und die Halle liegen bei eigenen Threads, Spielstand 16 enthält sie schon
- Offen: 'Elf' in PLAYABLE (game/js/main.js) eintragen, Bildrate auf dem PC messen

Alles darunter beschreibt die ALTE Übergangsfassung und gilt nur noch für Technik und Skripte.

---
# Elfen: was fertig ist und was fehlt
Stand 24.12.2026, 02:00 UTC. Paulo hat den gemalten Entwurf mit Blattrüstung und Bernstein abgelehnt (zu unruhig, zu bunt, zu typisch); diese Figuren haben dieselbe Machart. Die Elfen werden als blasses, ernstes Eulenvolk neu entworfen. Dieses Paket ist die Übergangsfassung ohne Motten: Technik, Texte und Regeln sind geprüft und bleiben, die Formen werden ersetzt. Freigeschaltet wird erst, wenn Paulo die neuen Elfen gesehen hat.

## Einbauen
Passt auf `browser/quellstand-8-zwischen.tar.gz` (0.6.1), dort geprüft. Im Wurzelordner:
1. `patch -p1 < spielbereit/elfen.patch` (Texte, Namen, Fahnen, Einbauwerkzeug)
2. `tar xzf spielbereit/elfen-dateien.tar.gz` (56 Dateien: Figuren, Kasernen, Symbole, Porträts, Fahnen)
3. Zum Freischalten in `game/js/main.js`, Zeile 13: `'Elf'` in `PLAYABLE` ergänzen. Absichtlich nicht im Patch.

## Geprüft
- Vier ganze Partien, Computer gegen Computer, je drei Völker, bis zum Sieg, keine Fehlermeldung (drei auf Stand 7, eine auf 0.6.1). Dabei je Partie nur zwei Helden der Elfen im Einsatz, hauptsächlich Thessar. Die 18 Regeltests laufen durch.
- Bilder: `spielbereit/bilder/` (9, 13, 20 und 44 m, Teamfarben, Helden, Kasernen).
- Ohne Grafikkarte geprüft. Bildrate auf dem PC nicht gemessen.

## Erledigt
| Mangel | Lösung |
| --- | --- |
| Helden viel zu groß | Heldengröße wurde doppelt gerechnet, behoben |
| Truppen glitten im Gehschritt | eigene Laufbewegung, Tempo passt zu den Füßen |
| standen locker statt kampfbereit | Kampfhaltung und zweiter Schlag eingebaut |
| Gesichter zu dunkel, Kupfer zu grell | beim Einbau angeglichen |
| Teamfarbe schwach | grünes Tuch wird Teamtuch |
| Motten auf Schilden, Helmen, Umhängen, Dächern, Fahnen, Symbolen, Porträt, Namen | entfernt; vorläufiges Zeichen: Geweih und Eichenblatt |
| Texte, Symbole, Porträts fehlten in der normalen Oberfläche | ergänzt |
Räder und Handabdrücke: keine.
Neue Namen: Maelis Abendlicht, Dämmersturm, Dämmermal, Rindenschlaf, Mondblende.

## Offen, bei anderen
- **Zauber:** `zauber/` zeigt bei Dämmermal eine große Motte, bei Herbstschlaf kleine Motten. Beides muss vor dem Einbau raus. Elfen haben ohne dieses Paket nur allgemeine Effekte.
- **Ton:** `ton/` ist noch nicht im Spielstand, bis dahin sprechen Elfen mit Menschenstimmen. Sunnives Satz "The moth has found you!" ersetzen; Maelis' "Flutter on." und "My silk will keep you safe." mit dem neuen Entwurf klären.
- **Malerei:** Volksbild (1053 x 1080), drei Heldenbilder ohne Hintergrund (480 x 672), Porträts zum neuen Entwurf. Bis dahin zeigt das Spiel Wappen und Porträt.
- **Regeln:** In allen vier Partien gewann die Ecke, die ich selbst auf mittlere Spielstärke gestellt hatte. Über die Stärke der Elfen sagt das nichts.

## Bekannt, wird nicht mehr behoben
Gelb ist die schwächste Teamfarbe. Der Reiterumhang bauscht sich im Stand. Die Figuren wirken neben den Menschen kleinteilig und braun. Alles erledigt sich mit den neuen Formen.

## Weiterverwenden
`spielbereit/skripte/`: Laufbewegung ohne Blender (`lauf.py`), Umwandlung (`fig2glb.py`), Kasernen in den Arena-Baustein (`kasernen.py`), Testpartie (`partie.mjs`), Aufstellungen (`reihe.mjs`), Symbole (`symbole_elf.py`).

Nachtrag 02:20 UTC: Die Eule ist nicht mehr das Hauptmotiv, die Namen sind angepasst. Die Symbole `HE_Huntress_R` (Eulenkrallen) und `HE_MothSeer_Q` (Federn) zeigen noch die alte Idee und werden erst ersetzt, wenn das neue Aussehen gewählt ist.
