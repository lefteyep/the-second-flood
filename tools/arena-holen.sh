#!/bin/sh
# holt den neuesten Arena-Baustein samt Daten ins Spiel (figur.json braucht nur die Probeseite)
A=/mnt/project-files/footmen/modelle/probe-arena/browser; cd "$(dirname "$0")/.."
rm -f game/assets/arena/* && cp $A/a/* game/assets/arena/ && rm -f game/assets/arena/figur*.json && cp $A/arena-modul.js game/js/render/arena/ && du -sh game/assets/arena && ls -la --time-style=+%H:%M:%S $A/arena-modul.js && ls -lat --time-style=+%H:%M:%S $A/a | sed -n 2,5p
# Völker hinter den vier Ecken: nur ihre Kasernen laden, keinen Boden und kein Beiwerk
sed -i -e 's/new Set(ecken\.flatMap(v => \[`land_/new Set(ecken.slice(0, 4).flatMap(v => [`land_/' -e "s/new Set(ecken\.map(v => 'land_'/new Set(ecken.slice(0, 4).map(v => 'land_'/" -e 's/^ecken\.forEach(/ecken.slice(0, 4).forEach(/' game/js/render/arena/arena-modul.js
test "$(grep -c 'ecken.slice(0, 4)' game/js/render/arena/arena-modul.js)" = 6 || echo 'ACHTUNG: Arena-Baustein hat sich geändert, Anpassung für Kasernen prüfen'
node tools/arena-anpassen.mjs || echo "ACHTUNG: Anpassung prüfen"
