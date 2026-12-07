# Wren EC — KiCad projects (left and right halves)

KiCad 10 project for the Wren EC, a 34-key EC (Topre-style) split keyboard.

- EC circuit, footprints and symbols: Cipulot's EC60 (MIT, https://github.com/4pplet/EC60).
- Key layout: smores56's Sephirette (MIT, https://github.com/smores56/clog/tree/main/sephirette).

## What is here

| File | State |
|---|---|
| `wren_ec.kicad_sch` | Root sheet from EC60: STM32F401, USB-C, LDO, ESD and fuse. Trimmed to rows 0–2 (R4/R5 removed, PA7/PB1 marked no-connect); APLEX_EN_PIN_1 removed (PB3 no-connect); PA2 drives SPLIT_DATA. |
| `analog.kicad_sch` | EC front end from EC60, trimmed to one 74HC4051 (U2), the OPA350, 8 column pulldowns (R8–R15) and discharge. |
| `split.kicad_sch` | New. TRRS jack J2 (PJ-320D), 4.7k pull-up R29 on SPLIT_DATA, reset button SW2 on NRST, SWD header J3 (1.27 mm, 5-pin). |
| `matrix.kicad_sch` | New. 17 keys K1–K17 on ROW0–2 × COL0–7, GND on each sense pad. |
| `mounting.kicad_sch` | New. 18 × M2 holes: H1–H5 (bottom-plate standoffs and plate screws), H6–H18 (plate screws between keys). |
| `wren_ec.kicad_pcb` | 4-layer board, synced with the schematic (0 parity issues), placed and fully routed: DRC 0 errors, 0 unconnected. Renders: `wren_ec-front.svg`, `-in1.svg`, `-in2.svg`, `-back.svg` (mirrored). |
| `plate/` | Top switch plate: 1.6 mm FR4 KiCad board, 17 DynaCap housing cutouts, 18 × Ø1.6 M2 tap holes, wren art on the silkscreen. `wren_ec_plate.dxf` (Edge.Cuts, mm) for laser-cut metal; `wren_ec_plate.svg` render. |
| `bottom/` | Bottom plate: 1.6 mm, same outline and holes, a window under the SWD header and BOOT0 jumper, a 3 mm hole to press reset. `wren_ec_bottom.dxf`; `wren_ec_bottom.svg` (seen from below). |
| `tools/screws/` | `candidates.py` (free spots between keys: copper, back parts, housing outlines), `positions.json`, `add_screws.py` (symbols + footprints). |
| `production/` | Fab outputs from `tools/fab/`: `gerbers/*.zip` (one per board: both PCBs, both plates, both bottoms; JLCPCB settings, PTH/NPTH drills separate) and `assembly/` (JLC BOM + CPL per PCB, and `*_pin1.png` maps of the bottom side with pin 1 marked). |
| `tools/fab/` | `gerbers.sh` (Gerbers + drills, zipped), `assembly.sh` → `jlc.py` (BOM grouped by LCSC number; CPL; skips DNP and parts with no LCSC number), `pin1dump.py` + `pin1map.py` (pin-1 maps). |
| `tools/render/` | `render.sh` → `render.py`: README renders of both halves, path-traced with Mitsuba 3 from the GLB boards (`kicad-cli pcb export glb`) plus modelled plates, DynaCap housings, sliders and keycaps. |
| `art/wren.svg` | The wren drawing used on the plate silkscreen. |
| `tools/plates/` | `art.py` (wren SVG → polygon), `gen_plates.py` (builds both plates from `wren_ec.kicad_pcb`), `dumpgeo.py` + `check.py` (the plate checks below). |
| `right/` | Right half: its own KiCad project (`wren_ec_right.*`), with a copy of the schematic (same netlist as the left), the mirrored and fully routed board, renders, and `plate/` + `bottom/` with DXFs. See "Right half" below. |
| `tools/right/` | Scripts that built the right half from the left board, and its checks. Reference only. |
| `firmware/wren_ec/` | QMK keyboard for both halves (copy to `qmk_firmware/keyboards/wren_ec`). See "Firmware" below. |
| `tools/firmware/` | Firmware checks: pin map vs netlist, layout vs PCBs, EC logic unit tests, and the layout generator. |
| `tools/routing/` | Scripts that produced the placement and routing (pcbnew Python, Freerouting 2.6, a small grid router). Reference only; paths inside point at a scratch folder. |
| `lib/` | `cipulot_parts` footprints and symbols, and `burrbrown:OPA350`, taken from EC60. |

Housings are turned 90° (pads at 90°, the thumb at 102°), as on ssbb/tako's column-stagger EC board. That means MX-style sliders are needed.

Matrix:

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| R0 | | | K1 | K2 | K3 | K4 | | |
| R1 | K5 | K6 | K7 | K8 | K9 | K10 | | |
| R2 | | K11 | K12 | K13 | K14 | K15 | K16 thumb inner | K17 thumb outer |

## Next steps

1. Check stock for the LCSC parts on the day you order (STM32F401CBU6, OPA350 and the PJ-320D TRRS jack are the likeliest to be short).
2. Upload `production/gerbers/wren_ec_left.zip` (4 layers, 1.6 mm), then `production/assembly/wren_ec_left_bom.csv` + `_cpl.csv` for **bottom-side** assembly. In JLC's placement preview, compare every part's pin 1 with `wren_ec_left_pin1.png` and rotate any that differ: the CPL carries KiCad's rotations, and JLC's footprints often disagree for bottom-side parts. Same for the right half.
3. Decide how the M2 screws thread into the FR4 top plate (Ø1.6 holes; JLC does not tap): tap M2 by hand, press in threaded inserts, or cut a metal plate from the DXF and have it tapped.
4. Measure a DynaCap housing to settle the plate-to-PCB gap, and with it screw and H1–H5 standoff lengths (see Plates).

Pre-order checks done (December 2026):
- Pinouts of U1 (STM32F401, UFQFPN48), U2 (74HC4051), U3 (OPA350), U5 (XC6206) and D1 (PRTR5V0U2X) checked pin by pin against the datasheets: power, ground, USB D−/D+ on PA11/PA12, HSE on PH0/PH1, mux address/enable/common, op-amp inputs and output.
- Gerber drill files match the boards exactly: left 121 plated (112 vias + 9 pads) and 22 unplated holes, right 118 + 22; plates 18 × Ø1.6; bottoms 5 × Ø2.2; plate silkscreen 16 regions (the wren).
- USB-C: the receptacle front sits 0.16 mm past the top edge on both halves.
- TRRS jack (J2): moved 0.45 mm towards the side edge on both halves so a plug seats fully. Its front is now 0.22 mm inside the edge (fab outline); before it was 0.67 mm. That puts its GND pad 0.32 mm from the edge, so `wren_ec.kicad_dru` / `right/wren_ec_right.kicad_dru` allow 0.3 mm edge clearance for J2 only (JLC's minimum); everything else keeps 0.5 mm. Checked by tightening the rule to 0.4 mm: DRC then flags J2. The move put J2's Ø1.5 plastic-peg hole 0.05 mm from an In1 trace (AMUX_SEL_2 left, ADC right), so that trace now jogs 0.3 mm around it (0.35 / 0.31 mm hole clearance). DRC with parity afterwards: 0 errors, 0 unconnected, 0 parity issues on both halves.
- SW1 (BOOT0 header) is not assembled. If you fit a standard header, its pins reach 8.6 mm below the PCB, about 1 mm past the bottom plate: trim them or use short feet.

## Parts and build choices

Build: FR4 top plate and FR4 bottom plate, sandwich with standoffs, no case yet.

LCSC fixes (both halves, schematic and PCB). R29, J2, J3 and SW2 had all carried C25744, which is the 10k resistor:

| Ref | Part | LCSC | Note |
|---|---|---|---|
| R29 | 4.7k 0402, UNI-ROYAL 0402WGF4701TCE | C25900 | |
| J2 | USAKRO PJ-320D, 4-pole SMD | C521460 | The datasheet drawing shows 4 contacts with 1.2 × 2.5 pads at 3.0/4.0 pitch, a 4.0 mm gap between rows, and two posts 7.0 mm apart. That matches the KiCad footprint, except pad S is 0.3 mm off, which still overlaps the pad. JLC lists it as Extended. |
| SW2 | E-Switch TL3342F160QG | C2886898 | The same part the footprint is named after. |
| J3 | SWD header | none, DNP | Not assembled. Solder it by hand if you need SWD; DFU over USB doesn't need it. |

SW1 (BOOT0) and JP1 have no LCSC number, so JLC skips them. See the plate notes about SW1's height.

Housings: Omnitype DynaCap 1u housings, sliders (MX stem), domes, conical springs and 0.5 mm silencing rings. The plate uses DynaCap's own cut, so no housing gaskets are needed (those are only for 1.2 mm OEM plates). DynaCap domes come in strips of 6 on a row grid, so on this column-stagger layout they have to be cut into singles.

## Placement (back side, x 183–204.5, y 42.5–101)

Top to bottom:
1. USB-C at the top edge, then CC resistors, fuse, ESD diode and LDO.
2. Row resistors R6/R7 and the PA10 pull-up R22, in pin order above the STM32.
3. The STM32, turned 90° so its USB/PA8–PA10 side faces the USB connector (D−/D+ run straight up to the ESD diode). Decoupling caps sit at the corners next to their supply pins, as on EC60, so the middle of each side is free for escapes. VCAP (C1), BOOT1 (R28) and PB0's row resistor (R3) are on the left; the BOOT0 pull-down (R27) on the right; the resonator Y1 and the VDDA cap C6 underneath.
4. The SWD header and BOOT0 jumper on the left edge, the reset button and TRRS jack below.
5. The mux, op-amp, sense cap and Ext_Res jumper, then the column pulldowns.

J1, EC60's optional JST USB daughterboard connector, was removed because Wren EC uses the onboard USB-C. H3 moved from (187, 100) to (199.8, 100.3) to open the channel the column bus uses to reach the mux.

Check part heights against the PCB-to-bottom-plate standoff. The TRRS jack (~5 mm) and the USB-C are the tallest.

## Routing

- Key matrix, EC60 style: one 0.8 mm via in each sense pad, rows on In1, columns on In2 (0.5 mm), each column on a lane 3 mm beside its pads. No other net passes within 7.2 mm of a key centre on any layer; EC60 keeps the same rule (1 exception in 74 keys).
- GND: one zone on all four layers (EC60 settings: 0.254 clearance, thermal 0.254/0.508). The key GND bars reach it at the edges of the fill keep-outs. The STM32 GND pins tie into the exposed pad, which has 9 vias.
- Controller strip: Freerouting with the key areas as keep-outs, then a few connections finished by a grid router. Power traces widened where clearance allowed: +5V/VBUS mostly 0.4 mm, VBAT mostly 0.3 mm, with short 0.2 mm necks near the USB and STM32 pins.
- Five GND pads (C7, C8, C11, C13, R8) use a solid zone connection because there was no room for two thermal spokes. The USB-C GND pins tie straight to the shell pads beside them.

## Plates

DynaCap cut, taken from the "Dynacap Style" DXFs in Cipulot's EC TKL plate maker: 14.7 × 14.1 mm with r2.075 corners (true arcs in the DXF), centred on its key and turned with it (so the thumb cutout is at 102°). Plate 1.6 mm: DynaCap is designed for 1.5 mm, and 1.6 is the nearest standard FR4 thickness. It was EC60's OEM cut (14.6 × 14.0, 1 mm chamfers, 1.2 mm plate) before. The M2 holes match the PCB.

Open before ordering:
Screws (the EC convention, from the DynaCap guide and Hector VS's EC guide): the housings set the plate-to-PCB gap, and the PCB is screwed straight to a tapped plate with low-profile M2 × 7.6 mm screws from below, done up finger-tight and evenly. There are no standoffs between plate and PCB.

- 18 screws per half: the original H1–H5 plus H6–H18 between keys (`tools/screws/`). Cipulot's TKL plates use about one per two keys; this is about one per key, and every key has a screw within 13.5 mm (most have two).
- The new holes were placed where nothing had to be rerouted: each is ≥ 0.35 mm from copper on every layer (DRC rule 0.3), ≥ 2.1 mm from its centre to every housing outline, and clear of back-side parts. A few moved off the midpoint to dodge inner-layer tracks; the right half differs from the mirror at H15–H18. Positions are in `tools/screws/positions.json`.
- H15's screw head sits over a back-layer COL0 track (1.4 mm from the hole centre, under solder mask) on both halves; no spot within 3 mm avoids it. Use the low-profile screw and don't overtighten.
- The plate holes are Ø1.6 for an M2 tap. Tapping 1.6 mm FR4 holds for finger-tight screws; for something sturdier, order the plate in aluminium with the holes tapped by the fab.
- Still open: **the gap.** A 7.6 mm screw through a 1.6 mm PCB into a 1.6 mm plate implies about 4.5–5 mm, but nothing published states it. It sets the screw length and the H1–H5 standoffs (below).

Stack-up: plate 1.6 mm → (DynaCap housings set the gap) → PCB, held by M2 × 7.6 screws at H6–H18 → at H1–H5, M2 male-female standoffs whose male thread passes up through the PCB into the tapped plate, 6 mm body below the PCB → 1.6 mm bottom plate, M2 × 4 screws. Choose the standoffs' male thread length (PCB 1.6 + gap + about 1.5 into the plate) once the gap is measured.

- 6 mm under the PCB clears the parts on the back, which are 5 mm at most (the TRRS jack), with one exception. SW1, the BOOT0 jumper, is 8.65 mm tall with a 2.54 mm pin header. It sits over the bottom window, so it can stick through; or leave it unpopulated and short the pads to enter the bootloader. J3 (SWD, 4.07 mm) fits under the bottom plate.
- The bottom plate text is mirrored on B.Silkscreen, so it reads correctly from below.

Order the plate as a 1.6 mm FR4 PCB (the .kicad_pcb), or send the DXF to a laser cutter for aluminium or steel. The DXF has cut lines only; the wren art is silkscreen and does not appear in it.

Rebuilding the plates. The scripts run in KiCad's Python (`/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3` on macOS); `art.py` and `check.py` also need `shapely`:

```bash
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
python3 tools/plates/art.py art/wren.svg /tmp/art.json 21.6
$KICAD_PY tools/plates/gen_plates.py "$PWD/wren_ec.kicad_pcb" /tmp/art.json "$PWD" left
$KICAD_PY tools/plates/gen_plates.py "$PWD/right/wren_ec_right.kicad_pcb" /tmp/art.json "$PWD/right" right
```

Then export each plate's Edge.Cuts to DXF with `kicad-cli pcb export dxf --layers Edge.Cuts --output-units mm`. To check: run `dumpgeo.py` (board, plate, bottom, geo.json), then run `check.py` in the folder that holds `geo.json`.

## Right half

`right/` is a separate KiCad project. Its schematic is a copy of the left one; only the sheet titles differ. Its exported netlist is identical: 68 parts, 60 nets. **Change both schematics if you change one.**

How the board was made from the left one, with the mirror line at x = 137 mm so the board stays in the same place on the page:
- Outline, mounting holes, keys and all matrix copper (sense-pad vias, row chains on In1, column lanes on In2) are mirrored. The EC pad footprint is symmetric, so each key is turned to 180° − its angle rather than flipped. The thumb keys go from 102° to 78°. All parts stay on the back.
- The STM32 and the parts tied to its pins move across as a block, without mirroring: the resonator, decoupling caps, BOOT/VCAP parts and the row resistors R3/R6/R7/R22. That keeps EC60's decoupling layout around the chip.
- Every other part is mirrored in position, then turned whichever way best matches its mirror image. The USB-C stays on the top edge and the TRRS jack opens on the inner (left) edge.
- The controller strip was routed again with the same tools as the left. Freerouting left 6 connections; the grid router finished them (`tools/right/jobs3.json`). R11, R27 and C6 GND use a solid zone connection.

Firmware: one build serves both halves; see "Firmware" below.

Plates: `gen_plates.py … right` makes the right plates from the right board. The plate and bottom outlines are the exact mirror of the left ones. The wren art is not mirrored, so the bird faces the same way on both halves.

## Firmware

`firmware/wren_ec/` is a QMK keyboard (current `qmk_firmware` master). One build runs on both halves.

- **Matrix**: a custom matrix (`CUSTOM_MATRIX = lite`) with 3 rows × 8 columns per half, rows 0–2 left and 3–5 right. The read sequence is Cipulot's (`keyboards/cipulot/common/ec_switch_matrix.c`):
  1. select the mux channel with /E high;
  2. drive every row low;
  3. inside an atomic block, release the discharge pin and raise the row, then read the ADC;
  4. discharge and wait 10 µs.
- **Thresholds**: Cipulot's EC60 defaults. A key presses at level 550 and releases at 500, on a 0–1023 scale running from that key's noise floor to its bottom-out reading. Each half samples the noise floor at power-on, so keep keys up while plugging in. The floor also follows readings that fall more than 50 below it.
- **Calibration**: each half stores its own bottom-out readings in EEPROM. On first boot, and after `EC_CAL` (which also triggers the other half), a half reports no keys until every key has been pressed fully once and released, or 2 minutes pass. Keys not pressed keep their old reading. Without calibration the default bottom-out reading of 1023 is used.
- **Split**: half-duplex USART2 on A2 (the TRRS tip, open drain, R29 pull-up), USB detection, watchdog. Handedness is stored in EEPROM (`EE_HANDS`). Flash each half once with USB plugged into it: `qmk flash -kb wren_ec -km default -bl dfu-split-left`, then `-bl dfu-split-right`.
- **Clock/USB**: `GENERIC_STM32_F401XC` runs the 8 MHz resonator at 84 MHz with 48 MHz USB. VBUS sensing is off, so PA9 is free as ROW1, as on EC60.
- **Bootloader**: short the BOOT0 jumper (SW1) and press reset (SW2), or use `QK_BOOT` on the FN layer (hold both layer thumbs).
- **Default keymap**: QWERTY with home-row mods. The pinky's top key sits on the outer home position (Q, P). Layers: NAV (left outer thumb), SYM/numbers (right outer thumb), FN (both). `EC_RAW` prints raw readings and thresholds to the QMK console (`qmk console`).
- **USB IDs**: 0x5752 / 0x4543, made up for personal use. Change them before sharing builds.

Firmware checks (not a compile; see below):

| Check | Result | Not covered |
|---|---|---|
| `qmk lint` (QMK schema and keyboard rules) | passed | |
| Generated LAYOUT macro and config | 34 keys, empty slots = positions with no key; split on A2 over USART with USB detection; matrix 6 × 8 | |
| Keymap parsed by `qmk c2json` | 4 layers × 34 keys | Key choices are a starting point. |
| Pins vs schematic netlist (`pincheck.py`) | 19/19: rows through R6/R7/R3 to ROW0–2, mux select/enable, discharge on the mux output, ADC on the op-amp output, all 8 column → mux channel mappings, split pin, unused positions | |
| Layout vs both PCBs (`check_layout.py`) | matrix positions match the row/column nets; key spacing within 0.015 mm; thumb tilt ±12° | |
| EC logic unit tests (`test_ec_logic.c`, host compiler) | 30/30: rescale, hysteresis, noise-floor tracking, calibration flow, fallbacks | Real ADC readings: whether 550/500 suit these housings and springs. |
| QMK API use | every call matches a declaration in current QMK; the C files type-check against stubs copied from those declarations with `-Wall -Wextra -Werror` | Doesn't check behaviour on the board. |
| ARM build | `qmk compile -kb wren_ec -km default` with Arm GNU 14.2.rel1 against QMK 261e936c: every file compiles with no warnings, the ELF links (text 33,788 B, bss 64,224 B), and `SD2`, `ADCD1` and `USBD1` are present in it. The binary is saved as `firmware/build/wren_ec_default.bin` (67,400 B). A clean build exits 0, and `dfu-suffix -c` reads the STM32 DFU IDs 0483:DF11 | ADC thresholds still need tuning on real hardware. |

## Pin map (STM32F401, for the QMK config)

| Signal | Pin |
|---|---|
| ROW0 / ROW1 / ROW2 (via 100 Ω) | PA8 / PA9 / PB0 |
| AMUX_SEL_0..2 | PB6, PB5, PB4 |
| AMUX_EN (mux 0) | PB7 |
| ADC (op-amp out) | PA3 |
| DISCHARGE / sense node | PA6 |
| SPLIT_DATA (half-duplex USART2 TX) | PA2 |
| USB D− / D+ | PA11 / PA12 |
| SWDIO / SWCLK | PA13 / PA14 |

TRRS wiring: Tip = SPLIT_DATA, Ring2 = +5V, Sleeve = GND, Ring1 unused. Don't plug or unplug the TRRS cable while USB is connected.

SWD header J3: 1 = 3V3, 2 = SWDIO, 3 = SWCLK, 4 = NRST, 5 = GND.

## Checks

What was checked after routing, and what each check can't tell you:

| Check | Result | Not covered |
|---|---|---|
| DRC with schematic parity (project rules) | 0 errors, 0 unconnected, 0 parity issues. Warnings: 16 silkscreen-over-copper on U2's TSSOP outline (from cipulot's footprint); 13 "HOLE_M2 doesn't match the library" on H6–H18, which is expected because their silkscreen ring was removed (it would sit under the housings) and their clearance set to 0.3 mm; and library-path notices from the kicad-cli environment. The back "Wren EC" label moved to y = 85 to clear H12. | Electrical behaviour; footprint correctness against real parts. |
| Firmware pin map vs. netlist | All 14 signals in the table above match U1's pins. | That QMK is configured the same way. |
| Each sense pad has exactly one via of its own net | 34/34 | Sense-pad geometry itself (cipulot's footprint, unchanged). |
| Foreign copper within 7.2 mm of a key centre | none (EC60: 1 in 74 keys) | Capacitive coupling from the inner-layer matrix lanes under their own keys, which EC60 also has. |
| Analog path (mux out → C10 / op-amp / PA6) | 39 mm, 3 vias; EC60's is 249 mm with two muxes | Noise performance; only a built board can show that. |

Design-rule changes from EC60's project file:
- Minimum clearance 0.2 → 0.15 mm, only so the USB-C footprint's own 0.175 mm pin gaps pass. Every net class still routes at 0.2 mm.
- Copper-to-edge clearance 0 → 0.5 mm, so the GND pour stays off the board edge.

ERC is unchanged from before routing:
- Inherited from EC60: off-grid endpoints, power-flag warnings on VBUS and VCAP1, a PWR_FLAG clash and net-name aliases.
- Library warnings from the kicad-cli environment only.

Right half checks (`tools/right/mcheck.py`, `vcheck.py`, `netcmp.py`, plus project DRC):

| Check | Result | Not covered |
|---|---|---|
| DRC with schematic parity, project rules | 0 errors, 0 unconnected, 0 parity issues. A deliberate mismatch was caught, which shows parity really runs. Warnings: the same 16 on U2's outline, plus 1 where H3's silkscreen ring touches R12's pad (cosmetic, the fab clips it), plus the same 13 expected HOLE_M2 mismatches. | Same as the left. |
| Schematic copy vs left | Identical netlist: 68 parts, 60 nets, 227 pins | |
| Outline, holes, key centres = mirror of left | Exact; outline deviation 0.0000 mm | |
| Key pad shapes = mirror image of the left pads | 17/17, within 0.0007 mm | |
| Each sense pad has exactly one via of its own net | 34/34 | |
| Foreign copper within 7.2 mm of a key centre | none | |
| IC and connector pad nets vs left | 134 pads, 0 differ | |
| Analog path | APLEX_OUT 40.3 mm / ADC 41.7 mm, 2 vias each (left: 39.4 / 37.8, 3 vias) | Noise; only a built board shows it. |
| USB-C / TRRS placement | Courtyards match the mirror of the left within 0.01 mm, so the openings face the board edges | Fit in a case. |
| Right plates | 13/13 plate checks, DRC 0, cut lines = mirror of the left plates | Same as the left. |

Plate checks (`tools/plates/check.py`, plus DRC on both plate boards: 0 violations):

| Check | Result | Not covered |
|---|---|---|
| One DynaCap cutout per key: centred, 14.7 × 14.1, r2.075 corners (area check), long side along the key's axis; the DXF has 17 × 4 true arcs of r2.075 | 17/17 | That a real housing fits; the cut is copied from Cipulot's DynaCap DXFs, not measured. |
| Web between cutouts / cutout to edge | 4.32 mm / 3.13 mm minimum | Plate stiffness. |
| Plate holes = all 18 PCB holes, Ø1.6 tap; bottom holes = H1–H5 only, Ø2.2 | 18/18, 5/5 | |
| Plate left between a tap hole and the nearest cutout | 1.34 mm minimum (left H15), 1.30 (right H18) | Thread strength in FR4. |
| H1–H5 standoff to back-side parts | H3 1.78 mm, H1 2.15 mm; the rest are far away | Standoffs larger than 3.4 mm OD. |
| Bottom window covers J3 and SW1; reset hole over SW2 | Yes; Ø3.0 mm | Whether a finger or tool reaches the button. |
| DXF matches the board | 135.00 × 86.46 mm, outline + 17 cutouts (4 lines + 4 arcs each); plate 18 × Ø1.6, bottom 5 × Ø2.2 + Ø3.0 reset hole | Laser kerf; the cutter compensates for that. |
