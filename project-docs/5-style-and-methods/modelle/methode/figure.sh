#!/bin/bash
# Tools/figure.sh fig_x high [face]   the sculpt in seconds (out/<Name>_high.png, _face.png): use this while working on the shape
# Tools/figure.sh fig_x fast          whole way with small textures      Tools/figure.sh fig_x   final quality
# Slot 1 is kept for bakes. A newer waiting bake of the same figure replaces the older one.
# Files and pictures go to Tools/art/out. At most three run at once (memory and graphics card), first come first served.
cd "$(dirname "$0")/art" || exit 1; N=$1; shift; mkdir -p out/queue; SLOT=
case " $* " in *" high "*) S="3 2"; K=high;; *) S="1 2"; K=bake;; esac
T=out/queue/$K-$(date +%s%N)-$$; echo "$N $*" > "$T"
trap 'rm -f "$T"; [ -n "$SLOT" ] && [ "$(cat out/slot$SLOT.pid 2>/dev/null)" = $$ ] && { rm -f out/slot$SLOT.pid; rmdir out/slot$SLOT 2>/dev/null; }' EXIT; trap 'exit 130' INT TERM
first() { for f in out/queue/$K-*; do kill -0 "${f##*-}" 2>/dev/null && { [ "$f" = "$T" ]; return; }; rm -f "$f"; done; return 1; }
newer() { for f in out/queue/$K-*; do [ "$f" \> "$T" ] && [ "$(cut -d" " -f1 "$f" 2>/dev/null)" = "$N" ] && kill -0 "${f##*-}" 2>/dev/null && return 0; done; return 1; }
for i in $(seq 1 7200); do
	[ $K = bake ] && [ $((i % 10)) = 0 ] && newer && { echo "Replaced by a newer bake of $N that is already waiting"; exit 0; }
	if first; then for s in $S; do
		{ [ -f out/slot$s.pid ] && ! kill -0 "$(cat out/slot$s.pid)" 2>/dev/null; } || { [ ! -f out/slot$s.pid ] && [ -n "$(find out/slot$s -maxdepth 0 -mmin +25 2>/dev/null)" ]; } && { rm -f out/slot$s.pid; rmdir out/slot$s 2>/dev/null; }
		mkdir out/slot$s 2>/dev/null && { SLOT=$s; echo $$ > out/slot$s.pid; break 2; }
	done; fi; sleep 1
done
rm -f "$T"; [ -z "$SLOT" ] && { echo "Queue is busy, try again"; exit 75; }
nice -n 19 "${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup --python "$N.py" -- "$@" > "out/$N.log" 2>&1
grep -E "^\[|Error|error:|line [0-9]+, in|Traceback" "out/$N.log" | grep -v -i cuew | tail -30
