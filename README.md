# Wren EC

![Wren EC](./docs/img/wren_ec.png)
![Wren EC without keycaps](./docs/img/wren_ec_nocaps.png)

Wren EC is a column-stagger split keyboard with electrostatic capacitive (EC) switches: 34 keys on [Sephirette](https://github.com/smores56/sephirette)'s layout, an STM32F401 in each half, and the EC sensing circuit from [EC60](https://github.com/4pplet/EC60) (Cipulot's EC front end).

> **Status: not built yet.** The PCBs pass DRC and the firmware compiles, but no board has been made or tested. The renders above are path-traced with Mitsuba 3 from the KiCad boards and plates (`wren_ec/tools/render/render.sh`); the keycaps are blank HHKB-style Topre caps (off-white alphas, light grey thumbs), and they, the housings and the sliders are simple stand-in models. The plate-to-PCB gap in them is an estimate (4.8 mm), because no DynaCap housing has been measured yet.

## Bill Of Materials (BOM)

### Production Files

| Part | Files | Notes |
|---|---|---|
| Left PCB | `wren_ec/wren_ec.kicad_pcb` | 4-layer, 1.6 mm. Parts on the back. |
| Right PCB | `wren_ec/right/wren_ec_right.kicad_pcb` | Its own project. Mirrored, except the controller block is moved rather than mirrored. |
| Top plates | `wren_ec/plate/`, `wren_ec/right/plate/` | **1.6 mm**, DynaCap cutouts. Order as FR4 (the `.kicad_pcb`), or cut aluminium/steel from the `.dxf`. |
| Bottom plates | `wren_ec/bottom/`, `wren_ec/right/bottom/` | 1.6 mm. A window under the SWD/BOOT0 headers and a hole to press reset. |
| Gerbers | `wren_ec/production/gerbers/*.zip` | One zip per board, ready to upload to JLCPCB. |
| Assembly | `wren_ec/production/assembly/` | JLC BOM + CPL per PCB (bottom side), and pin-1 maps to check JLC's placement preview against. |

Use the 1.6 mm DynaCap plate as drawn. It is **not** an OEM 1.2 mm plate, so DynaCap's housing gaskets are not needed.

### MCU

The STM32F401CBU6 is on the PCB, one per half, so no controller board is needed. Each half has its own USB-C port. The halves talk over a TRRS cable (half-duplex serial).

### Components

Per keyboard, so both halves together. Every part with an LCSC number can be assembled by JLCPCB.

| Component | Package | Amount | Details |
|---|---|---|---|
| 4.7µF capacitor | 0402 | 2 | [LCSC](https://www.lcsc.com/product-detail/C23733.html) |
| 1µF capacitor | 0402 | 6 | [LCSC](https://www.lcsc.com/product-detail/C52923.html) |
| 100nF capacitor | 0402 | 16 | [LCSC](https://www.lcsc.com/product-detail/C307331.html) |
| 220pF capacitor | 0402 | 2 | [LCSC](https://www.lcsc.com/product-detail/C1530.html) |
| PRTR5V0U2X (USB ESD) | SOT-143 | 2 | [LCSC](https://www.lcsc.com/product-detail/C2827688.html) |
| 500mA fuse | 1206 | 2 | [LCSC](https://www.lcsc.com/product-detail/C70076.html) |
| PJ-320D TRRS jack | SMD | 2 | Extended part at JLCPCB. [LCSC](https://www.lcsc.com/product-detail/C521460.html) |
| 5.1k&#8486; resistor | 0402 | 4 | [LCSC](https://www.lcsc.com/product-detail/C25905.html) |
| 100&#8486; resistor | 0402 | 6 | [LCSC](https://www.lcsc.com/product-detail/C25076.html) |
| 100k&#8486; resistor | 0402 | 20 | [LCSC](https://www.lcsc.com/product-detail/C25741.html) |
| 1k&#8486; resistor | 0402 | 2 | [LCSC](https://www.lcsc.com/product-detail/C11702.html) |
| 10k&#8486; resistor | 0402 | 6 | [LCSC](https://www.lcsc.com/product-detail/C25744.html) |
| 4.7k&#8486; resistor | 0402 | 2 | [LCSC](https://www.lcsc.com/product-detail/C25900.html) |
| BOOT0 header | 2.54 mm header | 2 | Optional. Hand-solder, or short the pads to enter the bootloader. |
| Reset switch (TL3342) | SMD | 2 | [LCSC](https://www.lcsc.com/product-detail/C2886898.html) |
| STM32F401CBU6 | QFN-48 | 2 | [LCSC](https://www.lcsc.com/product-detail/C118825.html) |
| 74HC4051 | TSSOP-16 | 2 | [LCSC](https://www.lcsc.com/product-detail/C5645.html) |
| OPA350 | SOIC-8 | 2 | [LCSC](https://www.lcsc.com/product-detail/C13388.html) |
| XC6206P332MR (3.3 V LDO) | SOT-23 | 2 | [LCSC](https://www.lcsc.com/product-detail/C5446.html) |
| USB-C receptacle | SMD | 2 | [LCSC](https://www.lcsc.com/product-detail/C2909601.html) |
| 8 MHz resonator | 3-pin SMD | 2 | [LCSC](https://www.lcsc.com/product-detail/C907975.html) |
| SWD header (1×5, 1.27 mm) | | 2 | Optional, not assembled (DNP). Only for debugging; flashing uses USB DFU. |

### Mounting

The housings set the gap between plate and PCB. Screws go up through the PCB into the plate, which is tapped M2 (Ø1.6 holes) at all 18 points per half.

| Part | Amount | Details |
|---|---|---|
| M2 × 7.6 mm low-profile screws | 26 | PCB to plate at H6–H18, 13 per half. [DynaCap hardware kit](https://omnitype.com/products/dynacap-hardware-kit), or M2 × 8. |
| M2 male-female standoffs, 6 mm body | 10 | H1–H5, 5 per half. The male thread goes up through the PCB into the plate. Choose its length (about 1.6 + gap + 1.5 mm) once the gap is measured. Max OD 3.4 mm. |
| M2 × 4 mm screws | 10 | Bottom plate onto the standoffs. |
| TRRS cable | 1 | Don't plug or unplug it while USB is connected. |

### EC Parts

[Omnitype DynaCap](https://omnitype.com/pages/dynacap):

| Part | Amount |
|---|---|
| 1u housings | 34 |
| 1u sliders (MX stem) | 34 |
| Domes | 34 |
| Conical springs | 34 |
| Silencing rings, 0.5 mm | 34 |

- The domes come in strips of 6 on a row grid. On this column-stagger layout, cut them into singles.
- **Only MX-stem sliders work**, because the housings are turned 90° (the same orientation as [Tako](https://github.com/ssbb/tako/blob/main/docs/housing_orientation.md)). DynaCap sliders are MX-stem.

## Build Notes

The design notes, the checks behind every step, and what each check doesn't cover are in [`wren_ec/README.md`](./wren_ec/README.md). Before ordering:

1. Measure a DynaCap housing: the plate-to-PCB gap sets the screw and standoff lengths.
2. Look over both boards in KiCad's 3D view.
3. Tap the plate holes M2. FR4 is fine for finger-tight screws; for something sturdier, have the fab tap an aluminium plate.

## Firmware

QMK, in [`wren_ec/firmware/wren_ec`](./wren_ec/firmware/wren_ec). It compiles for both halves with no warnings. Copy it into `qmk_firmware/keyboards/`, then flash each half once with its handedness:

```bash
qmk flash -kb wren_ec -km default -bl dfu-split-left
```

```bash
qmk flash -kb wren_ec -km default -bl dfu-split-right
```

After flashing, press `EC_CAL` (FN layer) and bottom out every key to calibrate. `EC_RAW` prints the raw readings.

## Thanks

- [Cipulot](https://github.com/Cipulot/) for EC60 (MIT), whose EC front end, firmware approach and DynaCap plate cutouts this follows.
- [ssbb](https://github.com/ssbb/tako) for Tako, the column-stagger EC split this README and the housing orientation follow.
- [smores56](https://github.com/smores56/sephirette) for the Sephirette layout.
