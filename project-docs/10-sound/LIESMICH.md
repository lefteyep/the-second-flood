# Neu (24.12., 09:00 UTC): Karte „The Walking Mountain“, auf quellstand-20-zwischen
**Zu quellstand-20-zwischen kommen nur `volkston-20-dateien.tar.gz` und `volkston-20.patch`.** volkston-19 (Falkenmark) steckt mit drin. Wer volkston-19 schon eingebaut hat, nimmt dieselbe tar-Datei und statt des Patches `volkston-20-nach-19.patch`. Im Wurzelordner entpacken, dann `patch -p1 < ...`, dann `node tools/dist.mjs`. Sind andere Klänge dazugekommen: vorher `python3 tools/audio/verzeichnis.py`. Ohne die Karte bleibt alles still.
`audio.js` hört auf `{type:'ochse', state}` und liest `sim.ochse`; die Karte muss nichts aufrufen.
| Moment | Klang | Hinweis |
|---|---|---|
| warn | ochse_warn | 10 s: der Ochse stolpert, das Deck schwankt, die Planken knarren immer stärker |
| kippt | ochse_kippt | 10 s: das Deck kracht zur Seite, Fässer rollen, am Ende richtet es sich auf |
| steht | ochse_steht | Aufsetzen; schweigt, wenn die Flut der Grund ist |
| immer auf dieser Karte | loop_ochse | 20 s: Schritte, Atem, knarrende Planken; der Schluchtwind schweigt, der normale Wind tritt zurück |
| Anflug | auftakt_ochse | 3,4 s länger statt 2,4 wie bei den anderen Karten; der Blitz ins Horn kommt nach 1,1 s |
Alle Klänge gelten dem ganzen Feld, `ecke` wird nicht ausgewertet.
Geprüft: alle sieben Karten zusammen auf Stand 19 mit diesen Tondateien, kopflos von der Warnung bis zum Aufsetzen und der Anflug: alles klingt zur richtigen Zeit, keine Fehler. Auf Stand 20: Patch passt, dist baut. Nicht geprüft: die Karte auf Stand 20, die Flut während des Kippens. Nicht mit Ohren geprüft.
Beobachtet auf Stand 20: `einbau_bild.py` von Hirsch, Glocke, Kiefer, Falke und Ochse findet dort jeweils eine Stelle nicht und schreibt nichts. Auf Stand 19 gehen alle.

---
# Neu (24.12., 08:30 UTC): Karte „The Wings of Falkenmark“, auf quellstand-19-zwischen
**(steckt schon in volkston-20)** **Zu quellstand-19-zwischen kommen nur `volkston-19-dateien.tar.gz` und `volkston-19.patch`** (alles Frühere steckt dort schon drin). Im Wurzelordner entpacken, dann `patch -p1 < volkston-19.patch`, dann `node tools/dist.mjs`. Sind andere Klänge dazugekommen: vorher `python3 tools/audio/verzeichnis.py`. Ohne die Karte bleibt alles still.
`audio.js` hört auf `{type:'schwinge', state}` und `schwingeWurf` und liest `sim.schwinge`; die Karte muss nichts aufrufen.
| Moment | Klang | Hinweis |
|---|---|---|
| ruf | schwinge_ruf | zwei Schreie, dazu klirren die Federn |
| 1,4 s vor auf | schwinge_auf | aus `sim.schwinge.auf` abgelesen; das Ausbreiten dauert 1,35 s, der schwere Schlag fällt auf 'auf' |
| rasseln | schwinge_rasseln | 7 s, wird bis zum Ende stärker, endet mit dem Hochschlagen |
| schlag | schwinge_schlag | |
| schwingeWurf | schwinge_wurf_1..3 und ein Schmerzruf des Volks | die eigene Heldin, der eigene Held lauter |
| immer auf dieser Karte | loop_hoehe | Höhenwind, leises Metall; der normale Wind tritt zurück, der Schluchtwind bleibt |
| Federn offen, Bild nahe x 28 oder -28 | loop_schwinge | Rückenwind |
| Anflug | auftakt_falke | 2,4 s länger, wie die anderen Karten |
Der Schrei ist eine echte Möwe (CC0), viel tiefer gespielt; der Klangerkenner hört einen Vogel.
Geprüft: Stand 19 mit allen sechs Karten, kopflos vom Ruf bis zum Hochschlagen samt Abwurf, dazu der Anflug: alles klingt zur richtigen Zeit, keine Fehler. Nicht geprüft: Flut während die Schwingen offen sind, die Ochsen-Karte. Nicht mit Ohren geprüft.

---
# Neu (24.12., 07:35 UTC): Karte „The Howling Jaw“, auf quellstand-18-zwischen
**(steckt schon in quellstand-19)** Zu quellstand-18-zwischen kommen nur `volkston-18-dateien.tar.gz` und `volkston-18.patch` (volkston-16 steckt dort schon drin). Im Wurzelordner entpacken, dann `patch -p1 < volkston-18.patch`, dann `node tools/dist.mjs`. Sind andere Klänge dazugekommen: vorher `python3 tools/audio/verzeichnis.py`. Ohne die Karte bleibt alles still.
`audio.js` hört auf `{type:'kiefer', state}` und liest `sim.kiefer`; die Karte muss nichts aufrufen.
| Moment | Klang | Hinweis |
|---|---|---|
| heulen | kiefer_heulen | 8 s, endet genau mit dem Biss; das Zittern im Boden wird immer stärker |
| zu | kiefer_zu | 22 Zähne in 0,35 s, dann Geröll und Sand |
| auf | kiefer_auf | nicht während der Flut; bricht die Flut die Warnung ab, verklingt das Heulen |
| auf mit team ab 0 | kiefer_jagd | 1,1 s später, für das eigene Team lauter |
| immer auf dieser Karte | loop_dune | Wüstenwind; der Schluchtwind schweigt, der normale Wind tritt zurück |
| nahe am Schädel | loop_sand | Sand aus den Nüstern |
| Anflug | auftakt_kiefer | 2,4 s länger, wie Hirsch und Glocke |
Geprüft: Stand 18 mit allen fünf Karten, kopflos durch Heulen, Biss und Jagd, dazu der Anflug: alles klingt zur richtigen Zeit, keine Fehler. Der Abbruch durch die Flut ist nicht durchgespielt. Nicht mit Ohren geprüft.

---
# Neu (24.12., 06:30 UTC): Klänge für 0.8, auf quellstand-16-zwischen
**(steckt schon in quellstand-18)** Zu quellstand-15-zwischen oder -16-zwischen kommen nur `volkston-16-dateien.tar.gz` und `volkston-16.patch`. volkston-11 steckt in beiden Ständen schon drin.
1. Im Wurzelordner: `tar xzf volkston-16-dateien.tar.gz`, dann `patch -p1 < volkston-16.patch`.
2. Sind inzwischen andere Klänge dazugekommen: `python3 tools/audio/verzeichnis.py` ausführen, das Paket bringt das Verzeichnis (manifest.json) vom Stand 16 mit.
3. `node tools/dist.mjs`. Reihenfolge zu regelpaket-14 und den Karten egal; ohne die Karten bleiben deren Klänge still.

## Karte „The First King“ (karten/glocke/)
`audio.js` hört auf `{type:'glocke', state}` und liest `sim.glocke` (phase, schlag). Die Karte muss nichts aufrufen.
| Moment | Klang | Hinweis |
|---|---|---|
| phase 'laeuten' | glocke_schlag, zwölfmal | aus `sim.glocke.schlag` gezählt, Schlag n in Sekunde n, jeder etwas lauter; schweigt, sobald die Phase endet, also auch bei der Flut |
| blick | glocke_blick, auferstehung_1..3 | zwölfter Schlag, Deckel, Atem des Königs; bis zu vier Auferstandene versetzt an ihrem Ort (aus `ids`) |
| phase 'wach' | loop_wach | Schleife 14 s |
| zu | glocke_zu | niemand führt, der König schläft weiter |
| ende | glocke_ende | nicht während der Flut |
| Anflug | auftakt_glocke | der Flug ist hier 2,4 s länger, die Musik des Volks beginnt entsprechend später |
`rise` (Untote stehen wieder auf) nutzt leise dieselbe auferstehung.
## Hirsch und Amboss
Hirsch: alle Ereignisse hatten Klang, es fehlte nur der längere Anflug (auftakt_nacht). Amboss: beim Schlag magma_bruch, danach loop_magma, voll bis etwa 22 s und still ab 46 s nach dem Schlag, passend zum Bild; hörbar nur nahe der Mitte.
## Zauber der neuen Völker
Die geliehenen Klänge (Tabelle GELIEHEN) sind weg. Eigene Dateien `HE_<Held>_<Taste>_cast/_hit` für Iva, Anchor, Tarek, Nara, Rauk, Hekka; dazu `HE_Rauk_R_ende` und `HE_Hekka_R_ende` für die Landung. Welche `effect`-Meldung einer Reihe welchen Klang auslöst, steht in `FOLGE` in sounds.js: ändert sich die Zahl der Schläge, dort anpassen.
| Ereignis | Klang |
|---|---|
| tide (flood true / false) | gezeit_flut / gezeit_ebbe |
| shieldwall | schildwall |
| stampede | ochsensturm |
| campPitch / campPack | lager_auf / lager_ab |
| prey | beute (Hyänenrudel) |
| Schuss und Treffer TS_Harpooner, TS_HarpoonCrab, DF_TuskThrower | harpune, harpune_gross, zahn (Tabelle GESCHOSS) |
## Noch ohne Klang, mit Absicht
dodge, buff, spawn, hammerTreffer, burn: kleine oder sehr häufige Meldungen, die schon von anderen Klängen begleitet werden. pillar, pillarGone: nicht im Spiel. Wer dort etwas braucht, meldet sich.
## Was an Stimmen fehlt
- **Dritte Helden** Haldor Deepcall (Tideshell), Batur (Bronzehorn), Varga (Dunefang): keine Stimme, weil Paulo sie noch nicht gesehen hat. Nötig je Held: start, move, attack, q, w, r, kill, die, englisch und deutsch; dazu ein Eintrag in `ROLLE` und Zauberklänge.
- Der erste König spricht nicht, er atmet nur. Ein Satz beim Öffnen der Augen wäre möglich, ist aber nicht geplant.
## Geprüft
Kopflos auf quellstand-15 mit regelpaket-14 und allen vier Karten: Glocke, Amboss und Hirsch bis durch das Ereignis, alle 18 Zauber mit nachgestellten Meldungen, eine Partie mit Bronzehorn, Tideshell, Dunefang und Untoten. Klänge kommen, keine Fehler. Bei echtem Tempo klingen alle zwölf Schläge, einer je Sekunde, dann Blick, vier Auferstandene und die Schleife; im Zeitraffer fallen einzelne Schläge aus. Patch und Dateien auf quellstand-16-zwischen eingespielt, dist baut. **Nicht mit Ohren geprüft**, nur gemessen und mit einem Klangerkenner beurteilt. Eine echte Partie mit quellstand-16 steht aus.
**Für den Einbau von voelker-zauber-15.patch:** Mit den Karten zusammen lehnt `game/js/render/vfx.js` einen Abschnitt ab. Von Hand: nach `m2.marke.begin();` ein `nat.begin();`, und vor `proj.update(...)` das Laden von herde.webp und `nat.update(a, dt, FX, PALETTES);`.

---
# Neu (24.12., 04:10 UTC): alles auf quellstand-10, dazu die Hirschkarte, Maelis und der Ankerträger
**(steckt schon in quellstand-15 und -16)** Es zählten `volkston-11-dateien.tar.gz` und `volkston-11.patch`.** Sie ersetzen volkston-10, volkston-9 und alles davor und enthalten alles daraus. Die Klänge der Flut samt Schleifenpunkten aus quellstand-10 bleiben erhalten.
1. Im Wurzelordner von quellstand-10: `tar xzf volkston-11-dateien.tar.gz`, dann `patch -p1 < volkston-11.patch`. Verträgt sich mit `regeln/browser-patch/voelker-10.patch` (danach eingespielt, geprüft).
2. `node tools/dist.mjs`. **Neue Dateien in die Veröffentlichungsliste:** 15 Musikstücke (`<volk>_1..3`, `_intro`, `_sieg`), `stimmen_<volk>.bin`, `stimmen_HE_<Rolle>.bin`, `stimmen_de_*.bin`.

## Karte „The Sleepless Stag“
`audio.js` hört auf `{type:'nacht', state}` und liest `sim.nacht` (phase, kegel). Die Karte muss nichts aufrufen.
| state | Klang | Länge | Hinweis |
|---|---|---|---|
| warn | nacht_warn | 10,05 s | passt auf 10 s Dämmerung, verklingt genau in den Beginn der Nacht |
| nacht | nacht_beginn | 6,8 s | tiefer Ton, der Hirsch atmet |
| (phase 'nacht') | loop_nacht | Schleife 16 s | die Musik tritt so lange um 7 dB zurück |
| (Mondkreise) | loop_mond | Schleife 12 s | lauter, je näher ein Mondkreis an der Bildmitte liegt, links und rechts hörbar |
| ende | nacht_ende | 7,3 s | nur nach einer Nacht; bricht die große Flut ab, verklingt alles und dieser Klang bleibt aus |
Alles selbst erzeugt oder aus VCSL-Instrumenten (CC0). Keine Eule.
## Auf den echten Karten geprüft
quellstand-10 mit Amboss, Hafen und Hirsch (graue Fassungen), kopflos bis ins Ereignis gespielt: alle Klänge von Hammer, Strom und Nacht kommen zur richtigen Zeit, keine Fehler. Der Abbruch der Dämmerung wurde nachgestellt. Nicht mit Ohren geprüft.
## Maelis (HE_MothSeer), Magierin und Heilerin
| Was | Klang | Wann |
|---|---|---|
| Angriff | maelis_schuss (3), maelis_treffer (3) | von selbst über `shoot` und `impact`; Tabelle `GESCHOSS` in sounds.js, dort lassen sich weitere Helden eintragen |
| W Silberband, Ansatz | HE_MothSeer_W_cast | `cast` |
| W Silberband, je Sprung | maelis_band_a bis _e, steigend | `effect` mit `targets`: ein Ton je Verbündetem, Abstand **0,11 s**, am Ort des Verbündeten. Das Band im Bild sollte denselben Abstand haben. Die allgemeinen Heiltöne der Getroffenen schweigen dabei |
Q, E und R unverändert.
## Ankerträger der Tideshell (HE_Anchor)
Eigene Stimme `HE_AnchorBearer`, Englisch aus echten Aufnahmen, Deutsch Computerstimme. In `ROLLE` eingetragen. `SU_Zeltochse` stirbt jetzt mit dem Ochsenlaut statt mit einem Menschenschrei, die Krabben mit dem Tierlaut.
## Geprüft
quellstand-10 mit voelker-10.patch und `neueVoelker: true`, zwei Partien kopflos mit den echten Einheiten: Elf mit Maelis (Englisch) und Tideshell mit HE_Anchor (Deutsch), gegen die anderen neuen Völker. Schuss, Treffer, alle fünf Töne in Folge und die Ankerstimme spielen, keine Fehler, dist baut. Schuss, Treffer und Band wurden dabei mit nachgestellten Ereignissen ausgelöst. Nicht geprüft: mit Ohren.

---
# Neu (24.12., 03:05 UTC): alles auf quellstand-9-zwischen, dazu der Hafen
**(überholt durch volkston-11)** Es zählten `volkston-9-dateien.tar.gz` und `volkston-9.patch`. Sie enthalten alles aus `volkston.*` (neue Völker, Amboss, deutsche Stimmen) und dazu die Klänge des Hafens und eine Fehlerbehebung: Wer den Anflug übersprang, bevor die Musik geladen war, löste einen Fehler in `audio.intro` aus. `volkston.*`, `nachtrag.*`, `eule` und `stimmen-neu` nicht mehr einbauen.
1. Im Wurzelordner: `tar xzf volkston-9-dateien.tar.gz`, dann `patch -p1 < volkston-9.patch`. Wer `volkston.patch` schon drin hat: nur entpacken und die drei Dateien in game/js/audio aus dem Patch angleichen, oder melden.
2. Flut schon eingebaut: `python3 tools/audio/verzeichnis.py`, danach bei `loop_flut` die Schleifenpunkte prüfen.
3. `node tools/dist.mjs`. **Neue Dateien in die Veröffentlichungsliste:** 15 Musikstücke (`<volk>_1..3`, `_intro`, `_sieg`), `stimmen_<volk>.bin`, `stimmen_HE_<Rolle>.bin`, `stimmen_de_*.bin`.

## Karte „The Harbour of the Tide King“
`audio.js` hört auf `{type:'strom', state}` und liest `sim.hafen` (dx, dz, phase).
| state | Klang | Länge | Hinweis |
|---|---|---|---|
| warn | strom_warn | 10,05 s | passt auf 10 s Warnung, verstummt direkt vor dem Bruch; kommt von der Seite des Lecks |
| bruch | strom_bruch | 7,8 s | Bruch am Anfang der Datei |
| (phase 'strom') | loop_strom | Schleife 8 s | läuft, solange die Phase dauert, lauter nah am Strom |
| zu | strom_zu | 7 s | nur nach einem Bruch; bricht die große Flut die Warnung ab, bleibt er still |
Alle Quellen dieser vier Klänge sind auf der Originalseite oder durch eine Lizenzdatei im Paket als CC0 bestätigt. Geprüft mit nachgestellten Ereignissen, nicht auf der echten Hafenkarte und nicht mit Ohren.

## Völker
`sounds.js`, Tabelle `VOLK`: dune, ember, keel führen zu dunefang, bronzehorn, tideshell; beide Schreibweisen gehen. Damit laufen Musik, Rufe, Treffer, Tod, `ruf_<volk>` (bei Stufenaufstieg) und `loop_ecke_<volk>` (Hintergrund an der eigenen Kaserne) von selbst.
Einheiten mit `Ox`, `Musk` oder `Bull` im Namen sterben mit `die_ochse`. Frei benutzbar: `ochse`, `bernstein`, `moewe`.
## Helden
Die Stimmen heißen nach der Rolle, weil die Namen noch Vorschläge sind: HE_HammerWolf, HE_SkullHyena, HE_AxeChief, HE_Outrider, HE_Harpooner. In `sounds.js`, Tabelle `ROLLE`, die echte Kennung aus heroes.csv eintragen (vorbelegt: HE_Rauk, HE_Hekka, HE_Tarek, HE_Nara, HE_Iva). Kein gesprochener Satz nennt einen Heldennamen.
## Sprache der Stimmen
`audio.setVoice('de' | 'en')`, beim Start `settings.voice`. Voreinstellung Englisch. Mit der Textsprache koppeln (sprache/LIESMICH.md). Deutsche Fassungen haben nur die drei neuen Völker (Endung `_de`); fehlt eine, kommt Englisch. Dunefang-Soldaten sprechen nie.
## Karte „The Anvil of Noon“
`audio.js` hört schon auf die Ereignisse der Karte: `{type:'hammer', state}`.
| state | Klang | Länge | Hinweis |
|---|---|---|---|
| warn | hammer_warn | 12,05 s | passt auf 12 s Warnung, verstummt direkt vor dem Schlag. Andere Warnzeit: bitte melden |
| schlag | hammer_schlag | 10,5 s | Schlag sitzt am Anfang der Datei, lauteste Stelle im Spiel |
| glut | hammer_glut | 4,5 s | Sterneisen erscheint |
| sterneisen | hammer_sterneisen | 4,5 s | ein Team holt es |
| kalt | hammer_kalt | 3,5 s | es kühlt ab |
Solange `sim.hammer.phase === 'glut'`, läuft `loop_sterneisen` an der Mitte. Von Hand: `audio.play('hammer_schlag', { x: 0, z: 0 })`.
## Geprüft
Spielkopie auf quellstand-8, kopflos: Musik, Ruf, Ecke, Hammerklänge und Antworten aller drei Völker spielen, Deutsch und Englisch getrennt geladen, dist baut. Die Völker waren dabei auf Menschen-Einheiten umbenannt, weil es ihre Einheiten im Spiel noch nicht gibt. Nicht geprüft: mit Ohren, auf der echten Amboss-Karte, mit echten neuen Einheiten.

---
# Ton: Stimmen, Musik je Volk, neue Treffer
Grundlage: quellstand-7. Der Patch ist an diese Fassung angepasst (Spieler ohne Helden abgefangen). `sim/` bleibt unberührt.

## Einbauen
Nur die Stimmen auffrischen, wenn der Baustein schon drin ist: `tar xzf stimmen-neu.tar.gz` im Wurzelordner (gleiche Dateinamen, Manifest unverändert), danach dist neu bauen.

Nur der Nachtrag vom 24.12. (auf quellstand-8, enthält auch die Eule): `tar xzf nachtrag.tar.gz` und `patch -p1 < nachtrag.patch` im Wurzelordner. Bringt Sunnives Eule, drei neue Sätze ohne Motten und Hände (Shezra, Maelis) und die Waffen der Dünenfänge. Die manifest.json darin ist vollständig, aber ohne die Klänge der Flut; wer die schon ergänzt hat, trägt nur die neuen Einträge ein oder lässt `python3 tools/audio/verzeichnis.py` laufen.
Waffen: neue Spalte `Weapon` in units.csv / heroes.csv mit `Hammer` oder `ChainMace`. Ohne die Spalte bleibt alles wie bisher.

1. Im Wurzelordner des Spiels: `rm -r game/assets/audio`, dann `tar xzf ton-klaenge.tar.gz` (legt game/assets/audio/ vollständig neu an, mit manifest.json). Das alte Verzeichnis muss weg, 36 alte Dateien werden nicht mehr gebraucht. Wer inzwischen eigene Klänge ergänzt hat: vorher sichern, danach `python3 tools/audio/verzeichnis.py`, das sammelt alle Dateien neu ins Manifest.
2. `patch -p1 < ton.patch`. Ändert `game/js/audio/audio.js`, `game/js/audio/sounds.js`, `game/js/main.js` (eine Funktion `film(on)`, zwei Aufrufe), `tools/dist.mjs`. Neu: `game/js/audio/musik.js`, `game/js/audio/stimmen.js`, Werkzeuge in `tools/audio/`.
3. `node tools/dist.mjs` packt die Stimmen je Volk und je Held (`stimmen_<volk>.bin`, `stimmen_HE_<Held>.bin`). **Die Veröffentlichungsliste braucht diese neuen .bin und die neuen Musikdateien; battle_1..3.mp3 und victory.mp3 fallen weg.**

## Was es macht
- Stimmen: Kampfruf, Befehl, Treffer, Tod für vier Völker; je Held Ankunft, Bewegen, Angriff, Q, W, Ultimate, Tötung, Tod. Es spricht immer nur ein Held, der eigene zuerst.
- Musik: je Volk fünf Abschnitte in wechselnder Reihenfolge mit Pausen, drei Lagen (ruhig, Kampf, Not) nach Kampflage. Eigene Stücke für Anflug und Siegerritt. Niederlage, Ergebnis und Menü sind die alten Stücke.
- Treffer nutzen `e.wucht` (Stoff, Stärke, schwer). Fehlt es, gelten die bisherigen Regeln.
- Alle Soldaten und acht Helden sind echte Aufnahmen. Bei Yrsa, Shezra, Sunnive und Maelis sind Rufe, Lachen und Tod echt, die Sätze Computerstimme, an die Klangfarbe der Schauspielerin angeglichen.
- Sprache Englisch, die Oberfläche ist deutsch.

## Schnittstelle
`audio.intro(true|false)` beim Beginn und Ende des Anflugs, sonst wie bisher.

## Geprüft (kopflos, Software-Darstellung)
- quellstand-6 mit echtem wucht/: echte Partie bis zum Spielende, alle Treffer in den gezeichneten Bildern trugen `e.wucht`, Siegerritt und Niederlage lösen ihre Musik aus, keine Fehler.
- Testschlachten aller vier Völker, Anflug samt Überspringen, dist-Fassung.
- Verständlichkeit mit Spracherkennung; einige sehr kurze Rufe sind schwach („Too slow!“, „I hear them“).
- Ladung je Partie (3 gegen 3): 8,6 bis 9,6 MB statt 6,25 MB, im Hintergrund.
Nicht geprüft: mit menschlichen Ohren, Online-Partie, langsame Leitung.

## Werkzeuge (tools/audio/)
`probe2.mjs <Volk> <Sek.> <Vorlauf Sek.> <wucht 0|1>` nimmt eine Schlacht auf. `stimmen.py`, `waffen.py`, `voelkermusik.py` bauen die Dateien neu (brauchen die Quellaufnahmen, siehe LIZENZEN.md; Ort über OGA und KOK). `verzeichnis.py` schreibt manifest.json. `quellen/*.json`: Herkunft je Datei.
Fallen: starke Verzerrung nimmt Treffern den Schlag. Kokoro lässt unbekannte Wörter still weg, darum jede Zeile mit Spracherkennung prüfen (`hoeren.py`).

Herkunft und Lizenzen: LIZENZEN.md
