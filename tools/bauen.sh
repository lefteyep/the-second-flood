#!/bin/sh
# Fertige Spielseite bauen: sh tools/bauen.sh <neuer Ordner>   (legt <Ordner>-roh und <Ordner>-reihe daneben an, alle drei müssen neu sein)
set -e; Z="$1"; [ -n "$Z" ] && [ ! -e "$Z" ] && [ ! -e "$Z-roh" ] && [ ! -e "$Z-reihe" ] || { echo "Neuen Ordner angeben"; exit 1; }
node tools/dist.mjs "$Z-roh"; python3 -I tools/enger.py "$Z-roh" "$Z"
node tools/reihenfolge.mjs "$Z/assets/units" "$Z-reihe"; cp "$Z-reihe"/*.glb "$Z/assets/units/"      # Dreiecke günstiger geordnet, gleiches Bild
find "$Z" -type f -printf '%s\n' | awk '{ s += $1; n++ } END { print n, "Dateien", s, "Bytes", (n > 512 || s > 268435456) ? "PASST NICHT" : "passt" }'
