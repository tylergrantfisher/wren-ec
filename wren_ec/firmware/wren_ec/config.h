// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#pragma once

/* Split matrix: rows 0-2 left half, 3-5 right half */
#define MATRIX_ROWS 6
#define MATRIX_COLS 8

/* ---- EC matrix (per half: 3 rows x 8 columns, one 74HC4051) ----
 * Pins checked against the schematic netlist (see tools/firmware/pincheck.py). */
#define EC_ROWS 3
#define EC_COLS 8
#define EC_ROW_PINS { A8, A9, B0 }          /* ROW0..2, each through 100R; same as EC60 */
#define EC_AMUX_EN_PIN B7                    /* 74HC4051 /E (APLEX_EN_PIN_0) */
#define EC_AMUX_SEL_PINS { B6, B5, B4 }      /* S0, S1, S2 */
#define EC_COL_CHANNELS { 0, 3, 1, 2, 5, 7, 6, 4 } /* COLn -> mux channel; same as EC60 mux 0 */
#define EC_DISCHARGE_PIN A6                  /* sense node, open drain */
#define EC_ANALOG_PIN A3                     /* op-amp output -> ADC1_IN3 */
/* Matrix positions with no key (row, col), same on both halves */
#define EC_UNUSED_POSITIONS { {0, 0}, {0, 1}, {0, 6}, {0, 7}, {1, 6}, {1, 7}, {2, 0} }

/* ---- EC thresholds (Cipulot ec_60 defaults) ----
 * Actuation/release levels are 0..1023 between each key's noise floor and its
 * calibrated bottom-out reading. */
#define EC_ACTUATION_LEVEL 550
#define EC_RELEASE_LEVEL 500
#define EC_DEFAULT_BOTTOMING_READING 1023
#define EC_BOTTOMING_CALIBRATION_THRESHOLD 100 /* a key counts as pressed in calibration above floor + this */
#define EC_NOISE_FLOOR_THRESHOLD 50            /* floor follows readings that drop this far below it */
#define EC_NOISE_FLOOR_SAMPLES 30
#define EC_DISCHARGE_TIME_US 10
#define EC_CALIBRATION_TIMEOUT_MS 120000       /* calibration ends on its own after 2 minutes */
#define EC_RAW_PRINT_INTERVAL 500              /* scans between raw-value prints (EC_RAW) */

/* Per-half EEPROM: magic (2 bytes) + bottom-out readings 3 x 8 x 2 bytes */
#define EECONFIG_KB_DATA_SIZE 50

/* ---- Split: half-duplex USART2 on A2 (TRRS tip), 4.7k pull-up on the board ---- */
#define SERIAL_USART_DRIVER SD2
#define SERIAL_USART_TX_PAL_MODE 7
#define EE_HANDS
#define SPLIT_TRANSACTION_IDS_KB RPC_ID_EC_CALIBRATE
