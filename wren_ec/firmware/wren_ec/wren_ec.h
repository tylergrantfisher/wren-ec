// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#pragma once

#include "quantum.h"

enum wren_ec_keycodes {
    EC_CAL = QK_KB_0, /* recalibrate bottom-out readings on both halves */
    EC_RAW,           /* toggle printing raw readings to the QMK console */
};
