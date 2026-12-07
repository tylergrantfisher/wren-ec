// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
// Custom matrix (CUSTOM_MATRIX = lite) for one half: 3 drive rows, 8 columns read through a 74HC4051,
// a peak-hold sense node discharged by A6, and an op-amp into the ADC on A3.
#include <string.h>
#include "quantum.h"
#include "analog.h"
#include "atomic_util.h"
#include "eeconfig.h"
#include "print.h"
#include "ec_matrix.h"

_Static_assert(EC_ROWS * 2 == MATRIX_ROWS, "one half drives EC_ROWS rows; the split matrix has two halves");
_Static_assert(EC_COLS == MATRIX_COLS, "EC_COLS must match the layout's column count");
_Static_assert(EC_COLS <= 8, "3 select lines address 8 mux channels");

static const pin_t   row_pins[EC_ROWS]     = EC_ROW_PINS;
static const pin_t   sel_pins[3]           = EC_AMUX_SEL_PINS;
static const uint8_t col_channels[EC_COLS] = EC_COL_CHANNELS;

ec_state_t ec_state;
uint16_t   ec_raw[EC_ROWS][EC_COLS];
bool       ec_print_raw = false;

static adc_mux           adc_ch;
static volatile bool     cal_requested = false;
static uint32_t          cal_started;

typedef struct {
    uint16_t magic;
    uint16_t bottom[EC_ROWS][EC_COLS];
} ec_eeprom_t;
_Static_assert(sizeof(ec_eeprom_t) == EECONFIG_KB_DATA_SIZE, "EECONFIG_KB_DATA_SIZE must match ec_eeprom_t");
#define EC_EEPROM_MAGIC 0xEC01

/* ---- hardware sequence, as in Cipulot's ec_readkey_raw() ---- */

static void select_channel(uint8_t col) {
    uint8_t ch = col_channels[col];
    gpio_write_pin_high(EC_AMUX_EN_PIN); /* disable the mux while the select lines change */
    for (uint8_t i = 0; i < 3; i++) gpio_write_pin(sel_pins[i], ch & (1 << i));
    gpio_write_pin_low(EC_AMUX_EN_PIN);
}

static uint16_t read_key(uint8_t row, uint8_t col) {
    uint16_t value;
    select_channel(col);
    for (uint8_t r = 0; r < EC_ROWS; r++) gpio_write_pin_low(row_pins[r]); /* other rows low, and this one low before its edge */
    ATOMIC_BLOCK_FORCEON {
        gpio_write_pin_high(EC_DISCHARGE_PIN); /* release the sense node (open drain) */
        gpio_write_pin_high(row_pins[row]);    /* the row edge couples through the key into the column */
        value = adc_read(adc_ch);
    }
    gpio_write_pin_low(EC_DISCHARGE_PIN); /* discharge the peak-hold node */
    wait_us(EC_DISCHARGE_TIME_US);
    return value;
}

static void hw_init(void) {
    palSetLineMode(EC_ANALOG_PIN, PAL_MODE_INPUT_ANALOG);
    adc_ch = pinToMux(EC_ANALOG_PIN);
    adc_read(adc_ch); /* first call starts the ADC driver */

    gpio_write_pin_low(EC_DISCHARGE_PIN);
    gpio_set_pin_output_open_drain(EC_DISCHARGE_PIN);

    for (uint8_t r = 0; r < EC_ROWS; r++) {
        gpio_set_pin_output(row_pins[r]);
        gpio_write_pin_low(row_pins[r]);
    }
    for (uint8_t i = 0; i < 3; i++) gpio_set_pin_output(sel_pins[i]);
    gpio_set_pin_output(EC_AMUX_EN_PIN);
    gpio_write_pin_low(EC_AMUX_EN_PIN);
}

static void sample_noise_floor(void) {
    uint32_t sum[EC_ROWS][EC_COLS] = {0};
    for (uint8_t i = 0; i < EC_NOISE_FLOOR_SAMPLES; i++) {
        for (uint8_t c = 0; c < EC_COLS; c++)
            for (uint8_t r = 0; r < EC_ROWS; r++)
                if (ec_is_used(r, c)) sum[r][c] += read_key(r, c);
        wait_ms(5);
    }
    for (uint8_t r = 0; r < EC_ROWS; r++)
        for (uint8_t c = 0; c < EC_COLS; c++) ec_state.noise_floor[r][c] = sum[r][c] / EC_NOISE_FLOOR_SAMPLES;
}

/* ---- QMK custom matrix ---- */

void matrix_init_custom(void) {
    memset(&ec_state, 0, sizeof(ec_state)); /* bottoms 0 until keyboard_post_init reads EEPROM */
    hw_init();
    sample_noise_floor();                   /* keys must be up while the board powers on */
    ec_recompute_all(&ec_state);
}

bool matrix_scan_custom(matrix_row_t current_matrix[]) {
    bool changed = false;

    if (cal_requested) {
        cal_requested = false;
        ec_calibration_start(&ec_state);
        cal_started = timer_read32();
        uprintf("EC: calibration started, press every key fully once\n");
    }

    for (uint8_t c = 0; c < EC_COLS; c++) {
        for (uint8_t r = 0; r < EC_ROWS; r++) {
            if (!ec_is_used(r, c)) continue;
            uint16_t v   = read_key(r, c);
            ec_raw[r][c] = v;
            bool was     = (current_matrix[r] >> c) & 1;
            bool now     = ec_update(&ec_state, r, c, v, was);
            if (now != was) {
                current_matrix[r] ^= (matrix_row_t)1 << c;
                changed = true;
            }
        }
    }

    if (ec_state.calibrating && (ec_calibration_complete(&ec_state, ec_raw) || timer_elapsed32(cal_started) > EC_CALIBRATION_TIMEOUT_MS)) {
        uint8_t n = ec_calibration_finish(&ec_state);
        ec_save_calibration();
        uprintf("EC: calibration saved for %u keys\n", n);
    }

    if (ec_print_raw) {
        static uint16_t count = 0;
        if (++count >= EC_RAW_PRINT_INTERVAL) {
            count = 0;
            for (uint8_t r = 0; r < EC_ROWS; r++) {
                for (uint8_t c = 0; c < EC_COLS; c++) uprintf("%4u/%4u ", ec_raw[r][c], ec_state.act[r][c]);
                print("\n");
            }
            print("\n");
        }
    }
    return changed;
}

/* ---- calibration storage (each half keeps its own) ---- */

void ec_default_calibration(void) {
    ec_eeprom_t e;
    memset(&e, 0, sizeof(e));
    e.magic = EC_EEPROM_MAGIC;
    eeconfig_update_kb_datablock(&e, 0, sizeof(e));
}

void ec_load_calibration(void) {
    ec_eeprom_t e;
    eeconfig_read_kb_datablock(&e, 0, sizeof(e));
    if (e.magic != EC_EEPROM_MAGIC) memset(&e, 0, sizeof(e));
    memcpy(ec_state.bottom, e.bottom, sizeof(e.bottom));
    ec_recompute_all(&ec_state);
    if (ec_needs_calibration(&ec_state)) cal_requested = true; /* first boot: calibrate before typing */
}

void ec_save_calibration(void) {
    ec_eeprom_t e;
    e.magic = EC_EEPROM_MAGIC;
    memcpy(e.bottom, ec_state.bottom, sizeof(e.bottom));
    eeconfig_update_kb_datablock(&e, 0, sizeof(e));
}

void ec_request_calibration(void) {
    cal_requested = true;
}
