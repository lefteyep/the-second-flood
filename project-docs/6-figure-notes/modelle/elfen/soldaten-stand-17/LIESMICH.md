# Silentwing: fünf fertige Soldaten und der Weidenwidder für Stand 17
Aussehen: Paulos Wahl "Bright silver, pale hair". Geprüft in quellstand-16-zwischen.
- EL_BarkGuard, EL_AntlerBow, EL_BladeRunner, EL_ThornWeaver, EL_StagRider (.glb + .json): nach game/assets/units/ kopieren, ersetzt die alten Figuren gleichen Namens
- Stufen mit modelle/methode/stufen.mjs gebaut, fehlerMm in jeder Stufe, keine fremden Texturstücke: nah 79.510 bis 117.174, dann rund 46.000 / 20.000 / 8.000 Dreiecke und 3.000 nur für Schatten
- ruck-vierbeiner.patch (patch -p1 im Wurzelordner): schaltet den Trefferruck für Vierbeiner und Reiter ab, weil er sonst den ganzen Rumpf dreht. Neue Größe uRuck in materials.js, Namensliste in crowd.js
- Regeln: Der Regel-Thread bleibt bei einem Kreis je Einheit (24.12., 06:26 UTC)
- EL_RootRam (Belagerungstier, neuer Weidenwidder): 90.110 / 45.999 / 19.997 / 7.948 Dreiecke, 2.996 für Schatten; ersetzt ebenfalls die alte Datei. Partie mit bis zu 5 Widdern ohne Fehlermeldung, Bild weidenwidder-partie.jpg. Einzelheiten: ../weidenwidder/LIESMICH.md
- 'Elf' steht in game/js/main.js noch nicht in PLAYABLE; für die Prüfung nur in einer Kopie eingetragen
## Geprüft
Bilder alle-nah.jpg, alle-weit.jpg, treffer-hirsch.jpg. Zwei ganze Partien Computer gegen Computer (Elf, Human, Orc, Elf) bis zum Sieg ohne Fehlermeldung: Startzahl 7 (498 Spielsekunden, vor dem Patch) und Startzahl 11 (619 Spielsekunden, mit Patch). Bildrate auf einer Grafikkarte nicht gemessen.
