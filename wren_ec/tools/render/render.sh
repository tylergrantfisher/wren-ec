#!/bin/bash
# Renders docs/img/wren_ec.png (with keycaps) and docs/img/wren_ec_nocaps.png. Run from wren_ec/.
# Needs KiCad 10 (kicad-cli + its Python, KP) and a Python 3 (PY) with mitsuba, manifold3d, trimesh, numpy, pillow.
set -e
KP=${KP:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}
K=${K:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
PY=${PY:-python3}; SPP=${SPP:-512}
T=$(mktemp -d); OUT=${OUT:-../docs/img}; mkdir -p "$OUT"
$KP tools/plates/dumpgeo.py "$PWD/wren_ec.kicad_pcb" plate/wren_ec_plate.kicad_pcb bottom/wren_ec_bottom.kicad_pcb $T/geoL.json
$KP tools/plates/dumpgeo.py "$PWD/right/wren_ec_right.kicad_pcb" right/plate/wren_ec_right_plate.kicad_pcb right/bottom/wren_ec_right_bottom.kicad_pcb $T/geoR.json
G="pcb export glb --subst-models --no-dnp --include-soldermask --include-silkscreen --user-origin 0x0mm -f"
$K $G -o $T/L.glb wren_ec.kicad_pcb >/dev/null
$K $G -o $T/R.glb right/wren_ec_right.kicad_pcb >/dev/null
R="$PY tools/render/render.py $T/geoL.json $T/geoR.json $T/L.glb $T/R.glb"
$R "$OUT/wren_ec.png" --spp $SPP
$R "$OUT/wren_ec_nocaps.png" --spp $SPP --no-keycaps
rm -rf "$T"
