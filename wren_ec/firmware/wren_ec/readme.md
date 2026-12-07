# Wren EC

34-key split EC (Topre-style) keyboard: STM32F401, one 74HC4051 per half, EC front end after Cipulot's EC60.

* Hardware: `wren_ec/` KiCad projects (left and right halves)
* MCU: STM32F401 with 8 MHz resonator, `GENERIC_STM32_F401XC`, STM32 DFU bootloader

Build (copy this folder to `qmk_firmware/keyboards/wren_ec`):

    qmk compile -kb wren_ec -km default

Flash each half once with its handedness (stored in EEPROM, `EE_HANDS`), with USB plugged into that half:

    qmk flash -kb wren_ec -km default -bl dfu-split-left
    qmk flash -kb wren_ec -km default -bl dfu-split-right

Bootloader: hold the BOOT0 jumper (SW1) shorted and press reset (SW2), or press `QK_BOOT` on the FN layer (both layer thumbs held, outer home key).

## Calibration

Each half measures every key's resting level (noise floor) at power-on, so keep keys up while plugging in.
The bottom-out reading of each key is stored per half. On the first boot, and after `EC_CAL`, the half
reports no keys until every key has been pressed fully once and released (or 2 minutes pass).
`EC_RAW` prints raw readings and actuation thresholds to the QMK console of the half with USB.
