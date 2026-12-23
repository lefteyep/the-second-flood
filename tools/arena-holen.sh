#!/bin/sh
# holt den neuesten Arena-Baustein samt Daten ins Spiel (figur.json braucht nur die Probeseite)
A=/mnt/project-files/footmen/modelle/probe-arena/browser; cd "$(dirname "$0")/.."
rm -f game/assets/arena/* && cp $A/a/* game/assets/arena/ && rm -f game/assets/arena/figur.json && cp $A/arena-modul.js game/js/render/arena/ && du -sh game/assets/arena && ls -la --time-style=+%H:%M:%S $A/arena-modul.js && ls -lat --time-style=+%H:%M:%S $A/a | sed -n 2,5p
