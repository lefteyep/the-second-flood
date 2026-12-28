# Patch 15: Tongerät vor dem Startbild anlegen

`ton-vor-dem-klick.patch`, Grundlage Messstand 084 (1829), mit oder ohne Patch 14. Ändert main.js und audio/audio.js.

## Ursache
Beim allerersten Klick legt das Spiel das Tongerät an (new AudioContext). Die Seite steht, bis das Betriebssystem antwortet: am PC 86 ms (AudioOutputDevice::GetOutputDeviceInfo), in anderen Läufen vermutlich bis 1,7 s.

## Was er tut
Das Gerät entsteht hinter dem ersten Ladebild, noch vor dem Startbild. Es bleibt still, der erste Klick schaltet es nur ein. Die Wartezeit verschwindet nicht, sie liegt dann im Start der Seite.

## Geprüft in der Cloud (Chrome)
| | beim Klick | vor dem Startbild |
|---|---|---|
| vorher | 54 ms Warten auf das Gerät | nichts |
| nachher | kein Warten | 37 ms |

Nach dem Klick läuft der Ton in beiden Fällen, 359 Klänge geladen, keine Aufgabe über 50 ms beim Entpacken der Klänge im Menü.
Nicht geprüft: Safari, Firefox, die Spielseite auf claude.ai.

## Am PC offen
Klick im Menü mit gpuspur: Ist GetOutputDeviceInfo beim Klick weg? Wie viel länger dauert es bis zum Startbild?
