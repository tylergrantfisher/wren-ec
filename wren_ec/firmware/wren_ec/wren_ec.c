// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#include "wren_ec.h"
#include "ec_matrix.h"
#include "transactions.h"

void eeconfig_init_kb(void) {
    ec_default_calibration();
    eeconfig_init_user();
}

/* Runs on the half without USB when the other half sends EC_CAL. */
static void ec_calibrate_rpc(uint8_t in_len, const void *in_data, uint8_t out_len, void *out_data) {
    (void)in_len; (void)in_data; (void)out_len; (void)out_data;
    ec_request_calibration();
}

void keyboard_post_init_kb(void) {
    ec_load_calibration();
    transaction_register_rpc(RPC_ID_EC_CALIBRATE, ec_calibrate_rpc);
    keyboard_post_init_user();
}

bool process_record_kb(uint16_t keycode, keyrecord_t *record) {
    if (!process_record_user(keycode, record)) return false;
    if (!record->event.pressed) return true;
    switch (keycode) {
        case EC_CAL:
            ec_request_calibration();
            if (is_keyboard_master()) {
                uint8_t go = 1;
                transaction_rpc_send(RPC_ID_EC_CALIBRATE, sizeof(go), &go);
            }
            return false;
        case EC_RAW:
            ec_print_raw = !ec_print_raw;
            return false;
    }
    return true;
}
