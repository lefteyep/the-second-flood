# Messauftrag: wohin geht die Zeit beim Start?
`startzeit.js` vor allen anderen Skripten laden, per `addInitScript` oder als erste Zeile im `<head>` einer Kopie: `<script src="startzeit.js"></script>`. Es ändert nichts am Spiel.
Danach das Spiel mit echter Grafikkarte und normalem Chrome starten (Menschen, 3 je Team, hoch, 4K). Sobald die Kamerafahrt läuft, in der Konsole `startzeit()` aufrufen und das JSON unverändert ablegen, hier unter `pc/`.
Bitte drei Läufe, jeweils neue Seite:
1. **kalt**: neues, leeres Browserprofil (keine gespeicherten Shader)
2. **warm**: dasselbe Profil, Browser neu gestartet
3. **ohne Packen**: wie 2, Adresse mit `?roh`
Dazu notieren: lokaler Server oder claude.ai-Seite. Es sollte nichts anderes die Grafikkarte benutzen.
Wichtig sind `start_ms`, `aufwand` (Zeit je Art auf dem Hauptfaden) und `groesste`.
