# Wren EC

![Wren EC](./docs/img/wren_ec.png)
![Wren EC without keycaps](./docs/img/wren_ec_nocaps.png)

Wren EC is a 34-key split keyboard with electrostatic capacitive (EC) switches. The key layout is [Sephirette](https://github.com/smores56/sephirette). Each half has its own STM32F401 and USB-C port. The sensing circuit is taken from [EC60](https://github.com/4pplet/EC60), and the switches use DynaCap housings.

## Status

The design is complete but has not been built.

- Both PCBs pass DRC with no errors and match the schematic.
- The firmware compiles for both halves.
- Gerbers, the assembly BOM and the placement files for JLCPCB are generated.
- No board has been ordered or tested.

The renders come from the KiCad files (`wren_ec/tools/render/render.sh`). The keycaps, housings and sliders in them are simplified models. The 4.8 mm gap between plate and PCB is an estimate until a DynaCap housing is measured.

## Cost

Prices were checked on 7 December 2026 and are in USD. Shipping is not included.

| Item | Cost | Source |
|---|---|---|
| Electronic parts, both halves | $31.65 | LCSC, see [Components](#components) |
| DynaCap switch parts, 34 keys | $63.00 | dynacap.io, see [Switch parts](#switch-parts) |
| Screws, standoffs, TRRS cable | not priced | see [Mounting](#mounting) |
| JLCPCB order: PCBs, assembly and plates | about $235 | estimate, see [JLCPCB order](#jlcpcb-order); includes the electronic parts |

The LCSC total is what the parts cost if bought separately. A JLCPCB assembly order buys the parts itself, so the two figures are alternatives, not additions.

### JLCPCB order

This is an estimate from JLCPCB's quote form and published fee table, checked on 7 December 2026. JLCPCB gives an exact assembly quote only after the Gerbers are uploaded, which has not been done.

The order assumed here is, for each half, 5 PCBs with 2 of them assembled. Two is JLCPCB's minimum for assembly, so this order yields parts for two keyboards. The four plates (top and bottom, each half) are ordered as plain 2-layer PCBs, 5 of each.

The boards qualify for Economic PCBA: parts on one side only, 4 layers, 1.6 mm, nothing smaller than 0402, and 0.5 mm pin pitch at the finest.

Per half:

| Item | Cost | Notes |
|---|---|---|
| 4-layer PCB, 135 × 86.46 mm, 5 boards | $32.30 | $25 engineering fee plus $7.30 for the boards |
| Parts at JLCPCB prices | $27.59 | Includes JLCPCB's attrition spares and per-part minimums |
| Setup and stencil | $9.71 | $8.18 setup, $1.53 stencil |
| Solder joints | $0.61 | 191 joints per board at $0.0016 |
| Extended part fees | $24.56 | 8 Extended parts at $3.07 each |
| X-ray inspection | $3.28 | For the STM32's QFN package. May not be charged. |
| Through-hole pre-reflow | $0.13 | USB-C shell legs. May not be charged. |
| **Per half** | **$98.18** | |

Whole order:

| Item | Cost |
|---|---|
| Left and right halves | $196.36 |
| Four plates, 2-layer, 5 each at $9.70 | $38.80 |
| **Total** | **$235.16** |

Without the X-ray and pre-reflow fees, the total is $228.34. Shipping is extra; the quote form estimated about $25 by UPS for a single board order, and the full order weighs more. Coupons are not applied.

Part availability at JLCPCB:

- All 20 assembled parts were in stock. 12 are Basic parts with no extra fee.
- The 8 Extended parts are the PRTR5V0U2X, fuse, PJ-320D, STM32F401CBU6, 74HC4051, OPA350, 8 MHz resonator and USB-C receptacle.
- Stock is lowest for the STM32F401CBU6 (841) and the PJ-320D (1,709). Check both again before ordering.

The largest costs are the STM32s and the Extended-part fees, which are paid once for the left order and again for the right. Putting both halves on one 135 × 173 mm panel, inside JLCPCB's 250 × 250 mm assembly limit, would pay the setup, Extended and engineering fees once, saving about $59 before any change in board price. That needs a panelized Gerber and a combined BOM and placement file, which have not been made.

## Bill of Materials

### Production Files

| Part | Files | Notes |
|---|---|---|
| Left PCB | `wren_ec/wren_ec.kicad_pcb` | 4 layers, 1.6 mm. All parts are on the back. |
| Right PCB | `wren_ec/right/wren_ec_right.kicad_pcb` | Separate project. Mirror of the left, except the controller area, which is moved without mirroring. |
| Top plates | `wren_ec/plate/`, `wren_ec/right/plate/` | 1.6 mm FR4 with DynaCap cutouts. Order the `.kicad_pcb` as a PCB, or laser-cut aluminium or steel from the `.dxf`. |
| Bottom plates | `wren_ec/bottom/`, `wren_ec/right/bottom/` | 1.6 mm. Has a window under the SWD and BOOT0 headers and a hole for the reset button. |
| Gerbers | `wren_ec/production/gerbers/*.zip` | One zip per board, for upload to JLCPCB. |
| Assembly | `wren_ec/production/assembly/` | JLCPCB BOM and placement file for each PCB, plus pin-1 maps for checking JLCPCB's placement preview. |

The plate is 1.6 mm, so the DynaCap gaskets for 1.2 mm OEM plates are not needed.

### Components

Quantities are for one keyboard (both halves). Prices are LCSC unit prices at the quantity bought, which is the LCSC minimum order where that is larger than what we need. JLCPCB assembles every part listed with an LCSC number.

| Component | LCSC | Needed | Bought | Unit price | Cost |
|---|---|---|---|---|---|
| 4.7 µF capacitor, 0402 | [C23733](https://www.lcsc.com/product-detail/C23733.html) | 2 | 50 | $0.0095 | $0.47 |
| 1 µF capacitor, 0402 | [C52923](https://www.lcsc.com/product-detail/C52923.html) | 6 | 100 | $0.0057 | $0.57 |
| 100 nF capacitor, 0402 | [C307331](https://www.lcsc.com/product-detail/C307331.html) | 16 | 100 | $0.0087 | $0.87 |
| 220 pF capacitor, 0402 | [C1530](https://www.lcsc.com/product-detail/C1530.html) | 2 | 100 | $0.0024 | $0.24 |
| PRTR5V0U2X USB ESD protection, SOT-143 | [C2827688](https://www.lcsc.com/product-detail/C2827688.html) | 2 | 10 | $0.0633 | $0.63 |
| 500 mA fuse, 1206 | [C70076](https://www.lcsc.com/product-detail/C70076.html) | 2 | 10 | $0.059 | $0.59 |
| PJ-320D TRRS jack | [C521460](https://www.lcsc.com/product-detail/C521460.html) | 2 | 5 | $0.1086 | $0.54 |
| 5.1 kΩ resistor, 0402 | [C25905](https://www.lcsc.com/product-detail/C25905.html) | 4 | 100 | $0.0008 | $0.08 |
| 100 Ω resistor, 0402 | [C25076](https://www.lcsc.com/product-detail/C25076.html) | 6 | 100 | $0.0011 | $0.11 |
| 100 kΩ resistor, 0402 | [C25741](https://www.lcsc.com/product-detail/C25741.html) | 20 | 100 | $0.001 | $0.10 |
| 1 kΩ resistor, 0402 | [C11702](https://www.lcsc.com/product-detail/C11702.html) | 2 | 100 | $0.001 | $0.10 |
| 10 kΩ resistor, 0402 | [C25744](https://www.lcsc.com/product-detail/C25744.html) | 6 | 100 | $0.001 | $0.10 |
| 4.7 kΩ resistor, 0402 | [C25900](https://www.lcsc.com/product-detail/C25900.html) | 2 | 100 | $0.0012 | $0.12 |
| XKB TS-1187A-B-A-B reset switch, 5.1 mm | [C318884](https://www.lcsc.com/product-detail/C318884.html) | 2 | 20 | $0.0198 | $0.40 |
| STM32F401CBU6 microcontroller, QFN-48 | [C118825](https://www.lcsc.com/product-detail/C118825.html) | 2 | 2 | $8.67 | $17.33 |
| 74HC4051 multiplexer, TSSOP-16 | [C5645](https://www.lcsc.com/product-detail/C5645.html) | 2 | 5 | $0.268 | $1.34 |
| OPA350 op-amp, SOIC-8 | [C13388](https://www.lcsc.com/product-detail/C13388.html) | 2 | 2 | $2.50 | $5.00 |
| XC6206 3.3 V regulator, SOT-23 | [C5446](https://www.lcsc.com/product-detail/C5446.html) | 2 | 5 | $0.131 | $0.66 |
| SHOU HAN TYPE-C 16PIN 2MD(073) USB-C receptacle | [C2765186](https://www.lcsc.com/product-detail/C2765186.html) | 2 | 20 | $0.076 | $1.52 |
| 8 MHz resonator | [C907975](https://www.lcsc.com/product-detail/C907975.html) | 2 | 5 | $0.175 | $0.88 |
| **Total** | | | | | **$31.65** |

Not assembled:

| Component | Needed | Notes |
|---|---|---|
| BOOT0 header, 2.54 mm | 2 | Optional. Solder by hand, or short the pads to enter the bootloader. A standard header's pins stick out about 1 mm below the bottom plate and need trimming. |
| SWD header, 1×5, 1.27 mm | 2 | Optional, for debugging only. Flashing uses USB. |

Supply risk as of 7 December 2026:

- The original USB-C receptacle (Xunpu TYPEC-312DSS-ACP16, C2909601) and reset switch (E-Switch TL3342F160QG, C2886898) went out of stock at LCSC and JLCPCB. They were replaced with the parts above, which LCSC had in stock in large quantities (about 1.09 million and 132,000). The switch fits the existing pads. The USB-C footprint changed: two surface-mount shell pads became through-hole slots. Details are in [`wren_ec/README.md`](./wren_ec/README.md#parts).
- The STM32F401CBU6 is the main cost: $17.33 of the $31.65.
- JLCPCB charges its own part prices plus setup and Extended-part fees. See [JLCPCB order](#jlcpcb-order).

### Mounting

The DynaCap housings set the gap between plate and PCB. Screws go up through the PCB into the plate, which is tapped M2 (Ø1.6 holes) at all 18 points per half.

| Part | Needed | Notes |
|---|---|---|
| M2 × 7.6 mm low-profile screws | 26 | PCB to plate at H6–H18, 13 per half. The [DynaCap hardware kit](https://dynacap.io/products/dynacap-hardware-kit) in M2 (50 per pack, $6.00) is sold out; only the M2.5 version is in stock, and it does not fit. Generic M2 × 8 mm low-profile screws also work. |
| M2 male-female standoffs, 6 mm body | 10 | H1–H5, 5 per half. The male thread goes through the PCB into the plate. Its length (about 1.6 mm + gap + 1.5 mm) is set once the gap is measured. Maximum outside diameter 3.4 mm. |
| M2 × 4 mm screws | 10 | Bottom plate to the standoffs. |
| TRRS cable | 1 | Do not plug or unplug it while USB is connected. |

### Switch parts

From [DynaCap](https://dynacap.io/pages/dynacap). Every key is 1u, so no 2u parts or stabilizers are needed.

| Part | Variant | Needed | Pack size | Packs | Price per pack | Cost |
|---|---|---|---|---|---|---|
| [1u housings](https://dynacap.io/products/dynacap-1u-housings) | Bone (unlubed) | 34 | 18 | 2 | $2.50 (sale, normally $5.00) | $5.00 |
| [1u sliders](https://dynacap.io/products/dynacap-1u-slider), MX stem | DynaRed or Black | 34 | 18 | 2 | $5.00 | $10.00 |
| [Domes](https://dynacap.io/products/dynacap-doems) | Light 35 g or Heavy 55 g | 34 | 18 | 2 | $9.00 | $18.00 |
| [Conical springs](https://dynacap.io/products/dynacap-conical-springs) | Nickel | 34 | 108 | 1 | $24.00 | $24.00 |
| [Slider rings](https://dynacap.io/products/dynacap-slider-rings) | Silicone or Poron, 0.5 or 0.3 mm | 34 | 140 | 1 | $6.00 | $6.00 |
| **Total** | | | | | | **$63.00** |

- Black or Abyss housings cost $5.50 per pack and Pine costs $5.00, which raises the total to as much as $69.00.
- Medium 45 g and Heavy-ish 52 g domes are sold out. Crazy Heavy 82 g domes only come in packs of 72 ($36.00).
- Surf and Ember sliders are sold out.
- Springs and rings only come in large packs, so one pack covers several keyboards.
- DynaCap ships free only on domestic orders over $200.
- The domes come in strips of 6 laid out for row-staggered boards. On this column-staggered layout they are cut into single domes.
- Only MX-stem sliders fit, because the housings are rotated 90°, the same as [Tako](https://github.com/ssbb/tako/blob/main/docs/housing_orientation.md). DynaCap sliders are MX-stem.

## Build Notes

Design notes and the checks behind each step are in [`wren_ec/README.md`](./wren_ec/README.md). Before ordering:

1. Confirm stock for the LCSC parts, in particular the STM32F401CBU6, OPA350 and PJ-320D.
2. Upload the gerbers and assembly files to JLCPCB, and check part rotations in the placement preview against the pin-1 maps.
3. Decide how the plate holes get M2 threads. FR4 can be tapped by hand. An aluminium plate can be tapped by the fab.
4. Measure a DynaCap housing. The plate-to-PCB gap sets the screw and standoff lengths.

## Firmware

The QMK keyboard is in [`wren_ec/firmware/wren_ec`](./wren_ec/firmware/wren_ec) and compiles for both halves with no warnings. Copy it into `qmk_firmware/keyboards/`, then flash each half once to set which side it is:

```bash
qmk flash -kb wren_ec -km default -bl dfu-split-left
```

```bash
qmk flash -kb wren_ec -km default -bl dfu-split-right
```

After flashing, press `EC_CAL` on the FN layer and press every key all the way down to calibrate. `EC_RAW` prints the raw readings.

## Thanks

- [Cipulot](https://github.com/Cipulot/) for EC60 (MIT). The EC sensing circuit, firmware approach and DynaCap plate cutouts come from it.
- [ssbb](https://github.com/ssbb/tako) for Tako, the column-staggered EC split that this README and the housing orientation follow.
- [smores56](https://github.com/smores56/sephirette) for the Sephirette layout.
