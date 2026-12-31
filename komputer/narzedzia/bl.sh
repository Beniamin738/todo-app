#!/bin/bash
# Uruchamia skrypt Blendera (moduł bpy) w kolejce na trzy miejsca. BPY: python z zainstalowanym bpy
BPY=${BPY:-/tmp/claude-0/s/523254927386/scratchpad/bpy/v/bin/python}; cd "$(dirname "$0")/../blender" || exit 1
while :; do for i in 1 2 3; do exec 9>/tmp/dz-bl-$i.lock; if flock -n 9; then nice -n 5 "$BPY" "$@" 2>&1 | grep -v "^Fra:\|^Saved:\|^$\|INFO\|Draco is not\|MeshOptimizer is not\|^Time:"; exit "${PIPESTATUS[0]}"; fi; done; sleep 1; done
