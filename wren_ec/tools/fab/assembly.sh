#!/bin/bash
# JLCPCB BOM + CPL for both PCBs into production/assembly/. Run from wren_ec/.
set -e
K=${K:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}; PY=${PY:-python3}
OUT=production/assembly; mkdir -p "$OUT"; T=$(mktemp -d)
F='Reference,Value,Footprint,LCSC,${DNP},${EXCLUDE_FROM_BOM}'; L='Ref,Value,Footprint,LCSC,DNP,ExclBOM'
while read name sch pcb; do
  $K sch export bom --fields "$F" --labels "$L" --group-by '' -o $T/bom.csv "$sch" >/dev/null
  $K pcb export pos --format csv --units mm --side both -o $T/pos.csv "$pcb" >/dev/null
  $PY tools/fab/jlc.py $T/bom.csv $T/pos.csv "$OUT/$name"
done <<LIST
wren_ec_left wren_ec.kicad_sch wren_ec.kicad_pcb
wren_ec_right right/wren_ec_right.kicad_sch right/wren_ec_right.kicad_pcb
LIST
rm -rf $T
