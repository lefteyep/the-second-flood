# Necromancer und Hadrek (GraveKing) nach Paulos Listen, für 0.8.2

**Necromancer: Paulo findet die frühere Fassung besser (24.12.2026).** Gültig am gewohnten Ort ist wieder die frühere, die überarbeitete liegt nur noch in `archiv-necromancer-ueberarbeitet/`. Was unten zum neuen Necromancer, zu GEIST und `geist.patch` steht, gilt nur für das Archiv; diese beiden Figuren brauchen den Patch in 0.8.2 nicht. Der Sargwerfer (Thread der Untoten-Figuren) übernimmt das Verfahren für seine Flammen und liefert den Patch dann mit. Hadrek bleibt überarbeitet.

Neue Dateien liegen am gewohnten Ort: `modelle/untote/spiel/` (.fig, Bilder), `spiel/browser/` (.glb, .json), `spiel/browser/voll/` (Szenenmodelle), `skripte/fig_Necromancer.py`, `fig_GraveKing.py`. Die Fassungen davor: `alt/`.

**Einbau:** 1. `UN_Necromancer` und `HE_GraveKing` (.glb und .json) nach `game/assets/units/`, `voll/HE_GraveKing.glb` nach `units/voll/`. Kampfdatei und Szenenmodell gehören zusammen (kampfDreiecke 135718). 2. `patch -p1 < spiel-patch/geist.patch` im Ordner, der `game/` enthält (materials.js, crowd.js; gegen Stand 28, passt vor und nach `figuren-licht.patch`, Ergebnis gleich). Ohne den Patch behandelt das Spiel die Geister am Stab falsch.

**Hadrek, Fassung 2 (24.12., nach der Gemini-Kritik):** Brustkorb weiter offen, Knochen und Haare dunkler. Fassung 1 liegt in `hadrek-fassung-1/`. kampfDreiecke jetzt 135861. Beim Bemalen zusätzlich `rippen,panzersplitter` in OHNE, sonst liegen alte violette Schalflecken auf den Rippen. Ändert man LOCH in fig_GraveKing.py, muss man `pruef.py GraveKing leer brustpanzer,brustlagen,panzersplitter,rippen,unterkleid` aufrufen, weil der Zwischenspeicher nur geänderte Teile sieht.

**Durchscheinende Teile (Netz GEIST):** Im Bild `T_..._O` heißt Rauheit 0 durchscheinend, der Metallkanal ist die Dichte. `stufen_geist.mjs` nimmt diese Dreiecke aus allen Stufen und legt sie einmal als Netz GEIST ab. Das Spiel zeichnet es nach der Arena, ohne Schatten, ein zusätzlicher Zeichenaufruf je Figurenart. Beim Tod verschwindet es. Einzelbilder über `crowd.solo` (Porträt) zeigen es nicht.

**Neu rechnen** (Pfade ~/un, ~/s28): `SLOTS=1 DETAIL=1.8 DREIECKE=96000|150000 spiel.py`, `bemalen_alt.py` (gemalte Blätter liegen auf der alten Form, `altlage_*.py` rechnet um), `kerzenschein.py <Name> --neu`, `web_neu.sh`, `voll_neu.sh`. Größe: `WEBPQ=89,83,76`, `STUFEN=58000,38000,23500,13800,7900` (Necromancer) und `84000,57000,35000,19700,10900` (Hadrek); WEBPQ braucht das `glb.py` von hier.
`OHNE` beim Bemalen: Necromancer `umhang,bart,seele,halsdornen`; Hadrek `haar,gruftmauer,brustkerze,brustflamme,kapuzenring,schultertuch,schlaefenwachs`.

**Geprüft** im Spiel (Stand 28, mit und ohne figuren-licht, ohne Grafikkarte): Stand, Angriff, Laufen, Tod, nah und normal, vier Teamfarben, Hadreks Auftritt mit dem Szenenmodell. Offen: gepackte Fassung, Bildrate am PC.
