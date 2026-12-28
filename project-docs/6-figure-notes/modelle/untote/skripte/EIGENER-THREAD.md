# Eine Nightsworn-Figur im eigenen Thread bauen (Selka = Mourner, Rippenschütze = RibArcher)
Einrichten (etwa 2 Minuten):
```
mkdir -p ~/un/{cache,out,spiel,malen,blatt}; cp /mnt/project-files/footmen/modelle/untote/skripte/*.{py,md,npz} ~/un/skripte/   # vorher mkdir ~/un/skripte
cp /mnt/project-files/footmen/modelle/untote/skripte/blatt/* ~/un/blatt/; cp /mnt/project-files/footmen/modelle/untote/skripte/malen/auftrag.py ~/un/malen/
cd ~/un; python3 -m venv v; . v/bin/activate; pip install bpy==5.3.1 scipy scikit-image imageio pillow fast-simplification
```
In jedem neuen Befehl wieder `. v/bin/activate`. Zuerst NEUBAU.md und SPIEL.md lesen, dann stil/ und STAND.md, dazu modelle/methode/PAULO-TIPPS-3D.md und FIGUR-WIE-DAS-BLATT.md.
Gute Vorbilder im selben Ordner: fig_Gaoler.py, fig_CryptColossus.py, fig_CoffinThrower.py, fig_GraveKing.py (Knochenarme, Tuch), fig_GraveGuard.py (Schädel: _oben, _zahn, _unterkiefer, mit offener Augenhöhle von der Seite).
Ablauf: Skulptur (pruef.py) -> Vergleich mit dem Blatt, auch von der Seite und als Ton -> `DETAIL=1.8 python skripte/blaetter.py <Name> ~/un/malen/<Name>` -> Eintrag in malen/auftrag.py, Malauftrag über den Koordinator -> `DETAIL=1.8 DREIECKE=96000 (Held 150000) python skripte/spiel.py <Name> liste ohnebild` -> `python skripte/bemalen.py <Name> <Ordner mit *-gemalt.png und *-kameras.json>` -> .fig, .txt, T_* nach modelle/untote/spiel/ und Skript nach modelle/untote/skripte/ -> Nachricht an den Untoten-Thread und den Bewegungs-Thread.
## Selka (Mourner), Heldin, Blatt blatt/Mourner.png
Schwebt. Halbes Gesicht Schädel, der Unterschied muss aus der Spielkamera klar sein. Keine Handzeichen, keine Räder oder Strahlenscheiben, keine Motten. Paulo zur alten Fassung: "this doesnt looks undead". 150.000 Dreiecke. Rock und Schleppe an skirtF/skirtB, Umhang capeA/capeB.
## Rippenschütze (RibArcher), Soldat, Blatt blatt/RibArcher.png
Kein Tuch über dem Kopf (Paulo: "no clock over the head, only body"). Kiefer auf einer Seite gebrochen, mit Leinenstreifen gehalten, Haltung leicht gebeugt. 96.000 Dreiecke.
## Fallen
15 GB Speicher: nie zwei schwere Läufe zugleich, ein Lauf stirbt sonst ohne Meldung. Zeichen mit fünf Spitzen (Krone) lesen sich aus der Spielkamera als Hand: lieber Sarg oder glatte Fläche. Wachs als breite Platte mit kurzen, ungleichen Tropfen, keine langen Finger.
