"""Nach web.py ausführen: packt a/daten.bin und a/Footman.glb als Base64 in JSON,
weil die Artefakt-Seite .bin und .glb nicht zuverlässig ausliefert.
Aufruf: python3 packen.py <Ordner der Seite>"""
import base64, json, pathlib, sys
a = pathlib.Path(sys.argv[1]) / 'a'
for quelle, ziel in (('daten.bin', 'netze.json'), ('Footman.glb', 'figur.json')):
    if (a / quelle).exists():
        (a / ziel).write_text(json.dumps([base64.b64encode((a / quelle).read_bytes()).decode()]))
        (a / quelle).unlink()
