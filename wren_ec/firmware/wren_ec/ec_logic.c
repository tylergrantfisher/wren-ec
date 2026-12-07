// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#include "ec_logic.h"

static const uint8_t unused_positions[][2] = EC_UNUSED_POSITIONS;

bool ec_is_used(uint8_t row, uint8_t col) {
    for (uint8_t i = 0; i < sizeof(unused_positions) / sizeof(unused_positions[0]); i++) {
        if (unused_positions[i][0] == row && unused_positions[i][1] == col) return false;
    }
    return true;
}

/* Cipulot's rescale(level, 0, 1023, floor, bottom), with the span guarded against bottom <= floor. */
uint16_t ec_rescale(uint16_t level, uint16_t floor, uint16_t bottom) {
    if (bottom <= floor) return floor;
    return (uint16_t)(floor + (uint32_t)level * (uint32_t)(bottom - floor) / 1023u);
}

/* Bottom-out reading to use for thresholds: the calibrated one if it is clearly above the floor,
 * else the default (an uncalibrated key, or a floor that has drifted above an old calibration). */
static uint16_t effective_bottom(const ec_state_t *s, uint8_t row, uint8_t col) {
    uint16_t floor = s->noise_floor[row][col];
    uint16_t b     = s->bottom[row][col];
    if (b == 0 || b < floor + EC_BOTTOMING_CALIBRATION_THRESHOLD) b = EC_DEFAULT_BOTTOMING_READING;
    if (b < floor + EC_BOTTOMING_CALIBRATION_THRESHOLD) b = floor + EC_BOTTOMING_CALIBRATION_THRESHOLD;
    return b;
}

void ec_recompute(ec_state_t *s, uint8_t row, uint8_t col) {
    uint16_t floor   = s->noise_floor[row][col];
    uint16_t b       = effective_bottom(s, row, col);
    s->act[row][col] = ec_rescale(EC_ACTUATION_LEVEL, floor, b);
    s->rel[row][col] = ec_rescale(EC_RELEASE_LEVEL, floor, b);
}

void ec_recompute_all(ec_state_t *s) {
    for (uint8_t r = 0; r < EC_ROWS; r++)
        for (uint8_t c = 0; c < EC_COLS; c++) ec_recompute(s, r, c);
}

bool ec_update(ec_state_t *s, uint8_t row, uint8_t col, uint16_t value, bool pressed) {
    /* Real-time noise floor: follow readings that drop well below the floor (as Cipulot does). */
    if (!pressed && (uint32_t)value + EC_NOISE_FLOOR_THRESHOLD < s->noise_floor[row][col]) {
        s->noise_floor[row][col] = value;
        ec_recompute(s, row, col);
    }
    if (s->calibrating) {
        if (value > s->cal_max[row][col]) s->cal_max[row][col] = value;
        return false; /* no key reports while calibrating, as on Cipulot's boards */
    }
    if (pressed) return value >= s->rel[row][col];
    return value > s->act[row][col];
}

void ec_calibration_start(ec_state_t *s) {
    for (uint8_t r = 0; r < EC_ROWS; r++)
        for (uint8_t c = 0; c < EC_COLS; c++) s->cal_max[r][c] = 0;
    s->calibrating = true;
}

bool ec_calibration_complete(const ec_state_t *s, uint16_t current[EC_ROWS][EC_COLS]) {
    for (uint8_t r = 0; r < EC_ROWS; r++) {
        for (uint8_t c = 0; c < EC_COLS; c++) {
            if (!ec_is_used(r, c)) continue;
            uint16_t floor = s->noise_floor[r][c];
            if (s->cal_max[r][c] <= floor + EC_BOTTOMING_CALIBRATION_THRESHOLD) return false;    /* not pressed yet */
            if (current[r][c] > floor + EC_BOTTOMING_CALIBRATION_THRESHOLD / 2) return false;    /* still held */
        }
    }
    return true;
}

uint8_t ec_calibration_finish(ec_state_t *s) {
    uint8_t n = 0;
    for (uint8_t r = 0; r < EC_ROWS; r++) {
        for (uint8_t c = 0; c < EC_COLS; c++) {
            if (!ec_is_used(r, c)) continue;
            if (s->cal_max[r][c] > s->noise_floor[r][c] + EC_BOTTOMING_CALIBRATION_THRESHOLD) {
                s->bottom[r][c] = s->cal_max[r][c];
                n++;
            } /* keys never pressed keep their previous reading */
        }
    }
    s->calibrating = false;
    ec_recompute_all(s);
    return n;
}

bool ec_needs_calibration(const ec_state_t *s) {
    for (uint8_t r = 0; r < EC_ROWS; r++)
        for (uint8_t c = 0; c < EC_COLS; c++)
            if (ec_is_used(r, c) && s->bottom[r][c] == 0) return true;
    return false;
}
