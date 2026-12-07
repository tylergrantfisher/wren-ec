// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#pragma once

#include "ec_logic.h"

extern ec_state_t ec_state;
extern uint16_t   ec_raw[EC_ROWS][EC_COLS];
extern bool       ec_print_raw;

void ec_load_calibration(void);     /* keyboard_post_init: read this half's bottom-out readings */
void ec_save_calibration(void);
void ec_default_calibration(void);  /* eeconfig_init_kb: mark every key uncalibrated */
void ec_request_calibration(void);  /* safe from the split RPC thread: starts at the next scan */
