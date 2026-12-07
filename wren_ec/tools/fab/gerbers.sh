#!/bin/bash
# Gerbers + drill files (JLCPCB settings) for all six boards, zipped per board into production/.
# Run from wren_ec/. Needs kicad-cli (K).
set -e
K=${K:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
OUT=production; rm -rf "$OUT/gerbers"; mkdir -p "$OUT/gerbers"
CU4=F.Cu,In1.Cu,In2.Cu,B.Cu; CU2=F.Cu,B.Cu; REST=F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
while read name pcb cu; do
  d="$OUT/gerbers/$name"; mkdir -p "$d"
  $K pcb export gerbers --layers "$cu,$REST" --subtract-soldermask --no-x2 --no-netlist --check-zones -o "$d/" "$pcb" >/dev/null
  $K pcb export drill --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-oval-format alternate \
     --excellon-separate-th --drill-origin absolute -o "$d/" "$pcb" >/dev/null
  (cd "$d" && zip -qr "../$name.zip" .)
  echo "$name: $(ls "$d" | wc -l | tr -d ' ') files -> $OUT/gerbers/$name.zip"
done <<LIST
wren_ec_left wren_ec.kicad_pcb $CU4
wren_ec_right right/wren_ec_right.kicad_pcb $CU4
plate_left plate/wren_ec_plate.kicad_pcb $CU2
plate_right right/plate/wren_ec_right_plate.kicad_pcb $CU2
bottom_left bottom/wren_ec_bottom.kicad_pcb $CU2
bottom_right right/bottom/wren_ec_right_bottom.kicad_pcb $CU2
LIST
