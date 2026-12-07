// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
// Hardware-free part of the EC matrix: thresholds, noise floor and calibration.
// Kept free of QMK headers so it can be unit-tested on a host (tools/firmware/test_ec_logic.c).
#pragma once

#include <stdbool.h>
#include <stdint.h>

#ifndef EC_ROWS
#    include "config.h"
#endif

typedef struct {
    uint16_t noise_floor[EC_ROWS][EC_COLS];
    uint16_t bottom[EC_ROWS][EC_COLS];   /* bottom-out reading; 0 = not calibrated */
    uint16_t act[EC_ROWS][EC_COLS];      /* press when reading > act */
    uint16_t rel[EC_ROWS][EC_COLS];      /* release when reading < rel */
    uint16_t cal_max[EC_ROWS][EC_COLS];  /* highest reading seen during calibration */
    bool     calibrating;
} ec_state_t;

bool     ec_is_used(uint8_t row, uint8_t col);
uint16_t ec_rescale(uint16_t level, uint16_t floor, uint16_t bottom);
void     ec_recompute(ec_state_t *s, uint8_t row, uint8_t col);
void     ec_recompute_all(ec_state_t *s);
/* Feed one reading; returns the key's new pressed state. */
bool     ec_update(ec_state_t *s, uint8_t row, uint8_t col, uint16_t value, bool pressed);
void     ec_calibration_start(ec_state_t *s);
/* True once every used key has been pressed past the calibration threshold and all are released again. */
bool     ec_calibration_complete(const ec_state_t *s, uint16_t current[EC_ROWS][EC_COLS]);
/* Store the new bottom-out readings; returns how many keys got one. */
uint8_t  ec_calibration_finish(ec_state_t *s);
bool     ec_needs_calibration(const ec_state_t *s);
