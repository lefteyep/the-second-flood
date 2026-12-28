# Wo der alte Name steht (geprüft an quellstand-7, 24.12.2026)
Neuer Name: **The Second Flood** (Paulo, 24.12.2026). Auch im deutschen Text bleibt er englisch und unübersetzt. "Der stehende Tag / The Standing Day" bleibt der Name der Welt.
"Footmen" als Wort für die Art des Spiels (Footmen Wars) und als Einheit `HU_Footman` / Fußsoldat bleibt.

## Im Spiel sichtbar: ändern
| Datei | Jetzt | Neu |
| --- | --- | --- |
| game/index.html, `<title>` | Footmen: Die Schlacht um die Drehbrücke | The Second Flood |
| game/index.html, `claude:search` | "Footmen ist ein Strategiespiel ..." | "The Second Flood ist ein Strategiespiel ..." (Rest bleibt) |
| game/index.html, `rel="icon"` | assets/ui/icons/up_Hero.webp | assets/ui2/marke/icon-32.png, dazu icon-192.png als `sizes="192x192"` |
| game/js/ui/texts.js, `GAME` | name 'Footmen', sub 'Die Schlacht um die Drehbrücke' | name 'The Second Flood', sub 'Acht Stunden. Eine Flut.' (Vorschlag, darf auch leer sein) |
| game/js/ui2/bilder.js, titleScreen | teile/schriftzug.webp, alt 'Footmen' | marke/logo-gross.webp, alt 'The Second Flood' |
| game/js/ui2/bilder.js, loadingScreen | kein Name zu sehen | marke/logo-laden.webp über "Die Heere sammeln sich" |
| Seite (private link removed) , Titel | Footmen: Die Schlacht um die Drehbrücke | The Second Flood |
| game/assets/ui2/bilder/titel.jpg | altes Startbild (alter Orc, leuchtendes Schwert) | namen/logo/titel.jpg (= titelbild-v4) |

Nach dem Umbau fällt teile/schriftzug.webp weg. Die Dateien liegen fertig in namen/logo/, Einbau siehe LIESMICH.md dort. Sie brauchen einen Eintrag in der Veröffentlichungsliste.

## Seiten, die Paulo sieht: beim nächsten Update mit ändern
| Seite | Titel jetzt |
| --- | --- |
| (private link removed) (Quelle seiten/bildwelt/index.html, `<title>`) | Footmen: Bildwelt und Konzept |
| (private link removed) | Footmen-Spielkonzept: Menschen gegen Orcs |
| (private link removed) | Footmen Oberfläche |
| (private link removed) | Footmen Arena, Probestück |
| (private link removed) | Footmen sound check |
| (private link removed) | The Standing Day: Titel bleibt, der Spielname darf einmal im Text stehen |

Bleiben, wie sie sind: "Footmen game overview" (verworfener Entwurf) und "Research dossier: footmen games then and now" (handelt von den alten Spielen).

## Nur für uns, ändern ist nicht nötig
- Kommentar in game/css/ui2.css Zeile 1, docs/CONTRACT.md, docs/ROUND2.md, game/data/kernregeln.md, oberflaeche/LIESMICH.md, oberflaeche/browser/index.html.
- Ordner /mnt/project-files/footmen/ und auf dem PC FootmenGame, das Unreal-Projekt FootmenCore: **nicht umbenennen**, alle Wege hängen daran. In Unreal zählt der sichtbare Name erst, wenn die Arbeit dort weitergeht.
