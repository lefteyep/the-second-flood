#!/bin/bash
# einbau.sh MODEL.glb GAME : 26 movements into the model, packed, then into a private copy of the game (never the live one)
B=/mnt/project-files/footmen/modelle/bewegungen; T=$(dirname $(realpath $1)); G=$(realpath $2)
BANK=${ORCBANK:-/root/w/bank/orc.json} node $B/fusssoldat/skripte/einbau.mjs $G $(realpath $1) $T/OR_Warrior.glb && cp $T/OR_Warrior.glb $T/OR_Warrior.json $G/game/assets/units/
