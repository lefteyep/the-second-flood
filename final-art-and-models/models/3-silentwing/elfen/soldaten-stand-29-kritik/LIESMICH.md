# Silentwing: Klingenläufer, Weberin, Weidenwidder nach der Gemini-Kritik (24.12.2026)
Anlass: ../../../kritik/gemini/ (blade-runner.md, weaver.md, willow-ram.md).
- Einbau: EL_BladeRunner, EL_ThornWeaver, EL_RootRam (.glb und .json) nach game/assets/units/ kopieren. Kein Code nötig. fehlerMm ist eingetragen.
- Zurück zum alten Aussehen: Soldaten aus ../soldaten-stand-20-toene/, Widder aus ../soldaten-stand-17/
- Klingenläufer: Klingen gebogen, Nackenhaar kurz und anliegend, dunklere Fugen zwischen den Schulterplatten
- Weberin: Kleid hinten geschlossen mit Falten, tiefere Rillen im Haar, weichere Schatten im Gesicht
- Beide: Der blasse Streifen neben Hüfte und Ellbogen war die vordere Schuppenbahn, die mit dem Oberschenkel hochstand und im Streiflicht weiß wurde. Sie hängt jetzt tiefer und ist dunkler.
- Widder: kleinere, dichtere, anliegende und dunklere Blätter, grüne Ruten auch an den Halsseiten, Decke reicht weiter nach hinten
- Stufen: 79.354 / 108.738 / 99.986 Dreiecke ganz nah, dann etwa 46.000 / 20.000 / 8.000, Schatten 3.000
- Geprüft im Teststand 29: vorher-nachher.jpg, zwei ganze Computerpartien ohne Meldung, Gehen, Laufen, Angriff und Sturz als Standbilder. Der Widder bekam nach seiner Partie noch etwas längere Blätter am Hals. Bildrate nicht gemessen.
- Bekannt: Haar und Schulterplatten der Weberin sind in voller Sonne weiter sehr hell. Im Angriff kann das Stabende kurz durch das Kleid stechen.
- Falle: Eine Figur hat höchstens 3 Gelenke je Punkt. Wo vier gleich stark ziehen, fällt links und rechts ein anderes weg und die Mittelnaht klafft (g_rock in skripte/weberin.py).
- Skripte dieses Stands: skripte/ (neuer als ../krieger/skripte/); neu.sh <Skript> <Name>
