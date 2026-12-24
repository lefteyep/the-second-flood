#!/bin/bash
# Baut alle Heimatkarten in den aktuellen Ordner ein (Reihenfolge ist wichtig)
K=${1:-/mnt/project-files/footmen/karten}; ok=0
for k in amboss hafen hirsch glocke kiefer falke ochse; do cp -r "$K/$k/neu/." .
  for s in einbau.py einbau_regel.py einbau_bild.py einbau_karte.py; do [ -f "$K/$k/$s" ] || continue
    a=$(python3 "$K/$k/$s" 2>&1 | tail -1); [ "$a" = eingebaut ] || { echo "$k $s: $a"; ok=1; }; done; done; exit $ok
