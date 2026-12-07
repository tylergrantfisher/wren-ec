// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H
#include "wren_ec.h"

enum layers { _BASE, _NAV, _SYM, _FN };

#define NAV_TAB LT(_NAV, KC_TAB)
#define SYM_ENT LT(_SYM, KC_ENT)
#define HM_A LGUI_T(KC_A)
#define HM_S LALT_T(KC_S)
#define HM_D LCTL_T(KC_D)
#define HM_F LSFT_T(KC_F)
#define HM_J RSFT_T(KC_J)
#define HM_K RCTL_T(KC_K)
#define HM_L LALT_T(KC_L)
#define HM_SC RGUI_T(KC_SCLN)

/* Layout order (see keyboard.json):
 *   top:    L ring..inner (4)              R inner..ring (4)
 *   home:   L outer pinky..inner (6)       R inner..outer pinky (6)
 *   bottom: L pinky..inner (5)             R inner..pinky (5)
 *   thumbs: L outer, L inner               R inner, R outer
 * The pinky's top-row key sits on the outer home position (Q and P here). */
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [_BASE] = LAYOUT_split_3x5_2_wren(
                 KC_W,    KC_E,    KC_R,    KC_T,         KC_Y,    KC_U,    KC_I,    KC_O,
        KC_Q,    HM_A,    HM_S,    HM_D,    HM_F,    KC_G,         KC_H,    HM_J,    HM_K,    HM_L,    HM_SC,   KC_P,
                 KC_Z,    KC_X,    KC_C,    KC_V,    KC_B,         KC_N,    KC_M,    KC_COMM, KC_DOT,  KC_SLSH,
                                            NAV_TAB, KC_SPC,       KC_BSPC, SYM_ENT
    ),
    [_NAV] = LAYOUT_split_3x5_2_wren(
                 _______, _______, _______, _______,      KC_HOME, KC_PGDN, KC_PGUP, KC_END,
        KC_ESC,  KC_LGUI, KC_LALT, KC_LCTL, KC_LSFT, _______,      KC_LEFT, KC_DOWN, KC_UP,   KC_RGHT, KC_DEL,  _______,
                 C(KC_Z), C(KC_X), C(KC_C), C(KC_V), _______,      _______, _______, _______, _______, _______,
                                            _______, _______,      _______, _______
    ),
    [_SYM] = LAYOUT_split_3x5_2_wren(
                 KC_EXLM, KC_AT,   KC_HASH, KC_DLR,       KC_CIRC, KC_AMPR, KC_ASTR, KC_PERC,
        KC_GRV,  KC_1,    KC_2,    KC_3,    KC_4,    KC_5,         KC_6,    KC_7,    KC_8,    KC_9,    KC_0,    KC_QUOT,
                 KC_PIPE, KC_LBRC, KC_LCBR, KC_LPRN, KC_MINS,      KC_EQL,  KC_RPRN, KC_RCBR, KC_RBRC, KC_BSLS,
                                            _______, _______,      _______, _______
    ),
    [_FN] = LAYOUT_split_3x5_2_wren(
                 KC_F1,   KC_F2,   KC_F3,   KC_F4,        KC_MPRV, KC_MPLY, KC_MNXT, KC_MUTE,
        QK_BOOT, KC_F5,   KC_F6,   KC_F7,   KC_F8,   EC_RAW,       KC_VOLD, KC_VOLU, KC_BRID, KC_BRIU, KC_PSCR, QK_BOOT,
                 KC_F9,   KC_F10,  KC_F11,  KC_F12,  EC_CAL,       EC_CAL,  _______, _______, _______, _______,
                                            _______, _______,      _______, _______
    ),
};

/* Holding both layer thumbs gives the function layer. */
layer_state_t layer_state_set_user(layer_state_t state) {
    return update_tri_layer_state(state, _NAV, _SYM, _FN);
}
