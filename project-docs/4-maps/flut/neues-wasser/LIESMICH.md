# Flut mit gerechnetem Wasser (Arbeitsstand 24.12., 05:15 UTC)
Abgelöst: Für das Spiel gilt `../fuer-0.8/` (passend zu quellstand-21). Paulo hat das Aussehen am 24.12.2026 um 09:17 UTC freigegeben ("good enough for now"); der Schalter bleibt aus, bis der PC gemessen hat.
- `flut-mit-gerechnetem-wasser.patch`: ganzer Bau gegen quellstand-9-zwischen (ersetzt `../flut.patch` und `flut-arbeitsstand.patch`).
- `game/js/render/flut/fluss.js` und `bild.js` sind die gültigen Fassungen (liegen auch hier), weiterentwickelt aus `footmen/wasser/`.
- Seit 04:12: Front in Zungen, Kasernen sind Wände (boden.js), Schaum als feines Netz, Wasser hinter der Welle liegt flach. Stand 7 aus `footmen/wasser/stand-7/` (Schaumsaum und Wirbel an den Kasernen) ist eingebaut, im Film video-2 noch nicht zu sehen.
- `index.js` Ablauf und Licht, `boden.js` Höhenbild (Schmales unter etwa 2,5 m fällt heraus), `strom.js` kleines Abbild der Strömung für den Prozessor, daran treiben Trümmer und Gefallene.
- Bilder: `../bilder/neues-wasser/`. Bei Sekunde 85 ist der Boden frei.
- Ansehen: index.html?roh&flut=60, nur gegen den Computer.
- Messen auf dem PC: `../messstand-flut-6.tar.gz`. Offen: Zeit auf der RX 5700 XT, mittlere und niedrige Stufe.
- Film dieses Stands: `../zweite-flut-video-2.mp4` (05:40 UTC), von Paulo freigegeben 09:17 UTC.
